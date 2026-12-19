from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import check_password_hash
from models import get_db, init_db
import random

app = Flask(__name__)
CORS(app)  # Allows frontend (port 8000) to call backend (port 5000)

@app.route("/api/services", methods=["GET"])
def get_services():
    conn = get_db()
    rows = conn.execute("SELECT * FROM campus_services").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/services/<int:service_id>", methods=["PUT"])
def update_service(service_id):
    data = request.json
    conn = get_db()
    conn.execute("UPDATE campus_services SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (data["status"], service_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Service updated"})

@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (data.get("email"),)).fetchone()
    conn.close()
    if user and check_password_hash(user["password_hash"], data.get("password")):
        return jsonify({
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "role": user["role"]
        })
    return jsonify({"error": "Invalid email or password"}), 401

@app.route("/api/tickets", methods=["GET", "POST"])
def tickets():
    conn = get_db()
    if request.method == "POST":
        data = request.json
        code = f"CMP-{random.randint(100, 999)}"
        cursor = conn.execute(
            """INSERT INTO tickets (ticket_code, user_id, title, description, category, location, priority)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (code, data["user_id"], data["title"], data["description"], data["category"], data["location"], data.get("priority", "Medium"))
        )
        conn.commit()
        ticket_id = cursor.lastrowid
        conn.close()
        return jsonify({"message": f"Ticket {code} created", "ticket_code": code, "id": ticket_id}), 201

    role = request.args.get("role")
    user_id = request.args.get("user_id")
    if role == "admin":
        rows = conn.execute("SELECT tickets.*, users.full_name FROM tickets JOIN users ON tickets.user_id = users.id ORDER BY created_at DESC").fetchall()
    else:
        rows = conn.execute("SELECT * FROM tickets WHERE user_id = ? ORDER BY created_at DESC", (user_id,)).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    conn = get_db()
    row = conn.execute(
        """SELECT tickets.*, users.full_name
           FROM tickets JOIN users ON tickets.user_id = users.id
           WHERE tickets.id = ?""",
        (ticket_id,)
    ).fetchone()
    conn.close()
    if row is None:
        return jsonify({"error": "Ticket not found"}), 404
    return jsonify(dict(row))

@app.route("/api/tickets/<int:ticket_id>/comments", methods=["GET", "POST"])
def ticket_comments(ticket_id):
    conn = get_db()
    ticket = conn.execute("SELECT id FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    if ticket is None:
        conn.close()
        return jsonify({"error": "Ticket not found"}), 404

    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        if not isinstance(data, dict):
            conn.close()
            return jsonify({"error": "A JSON object is required"}), 400
        message = data.get("message")
        if isinstance(message, str):
            message = message.strip()
        user_id = data.get("user_id")
        if not isinstance(message, str) or not message or len(message) > 3000 or not user_id:
            conn.close()
            return jsonify({"error": "A user ID and a comment of 1 to 3000 characters are required"}), 400
        user = conn.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
        if user is None:
            conn.close()
            return jsonify({"error": "User not found"}), 404
        cursor = conn.execute(
            "INSERT INTO comments (ticket_id, user_id, message) VALUES (?, ?, ?)",
            (ticket_id, user_id, message)
        )
        conn.commit()
        comment_id = cursor.lastrowid
        row = conn.execute(
            """SELECT comments.*, users.full_name, users.role
               FROM comments JOIN users ON comments.user_id = users.id
               WHERE comments.id = ?""",
            (comment_id,)
        ).fetchone()
        conn.close()
        return jsonify(dict(row)), 201

    rows = conn.execute(
        """SELECT comments.*, users.full_name, users.role
           FROM comments JOIN users ON comments.user_id = users.id
           WHERE comments.ticket_id = ?
           ORDER BY comments.created_at ASC, comments.id ASC""",
        (ticket_id,)
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])

@app.route("/api/tickets/<int:ticket_id>/status", methods=["PUT"])
def update_ticket_status(ticket_id):
    data = request.json
    conn = get_db()
    conn.execute("UPDATE tickets SET status = ? WHERE id = ?", (data["status"], ticket_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Status updated"})

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
