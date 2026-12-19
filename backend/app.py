import random
from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.security import check_password_hash

from models import init_db, supabase

app = Flask(__name__)
CORS(app)


def _flatten_user(row: dict[str, Any]) -> dict[str, Any]:
    user = row.pop("users", None)
    if isinstance(user, list):
        user = user[0] if user else None
    if isinstance(user, dict):
        for field in ("full_name", "role"):
            if field in user:
                row[field] = user[field]
    return row


@app.route("/api/services", methods=["GET"])
def get_services():
    rows = (
        supabase.table("campus_services")
        .select("*")
        .order("id")
        .execute()
        .data
        or []
    )
    return jsonify(rows)


@app.route("/api/services/<int:service_id>", methods=["PUT"])
def update_service(service_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "status" not in data:
        return jsonify({"error": "A service status is required"}), 400

    supabase.table("campus_services").update(
        {
            "status": data["status"],
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
    ).eq("id", service_id).execute()
    return jsonify({"message": "Service updated"})


@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Invalid email or password"}), 401

    email = data.get("email")
    password = data.get("password")
    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Invalid email or password"}), 401

    users = (
        supabase.table("users")
        .select("id, full_name, email, role, password_hash")
        .eq("email", email)
        .limit(1)
        .execute()
        .data
        or []
    )
    user = users[0] if users else None
    if user and check_password_hash(user["password_hash"], password):
        return jsonify(
            {
                "id": user["id"],
                "full_name": user["full_name"],
                "email": user["email"],
                "role": user["role"],
            }
        )
    return jsonify({"error": "Invalid email or password"}), 401


@app.route("/api/tickets", methods=["GET", "POST"])
def tickets():
    if request.method == "POST":
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "A JSON object is required"}), 400

        code = f"CMP-{random.randint(100, 999)}"
        inserted = (
            supabase.table("tickets")
            .insert(
                {
                    "ticket_code": code,
                    "user_id": data["user_id"],
                    "title": data["title"],
                    "description": data["description"],
                    "category": data["category"],
                    "location": data["location"],
                    "priority": data.get("priority", "Medium"),
                }
            )
            .execute()
            .data
            or []
        )
        if not inserted or "id" not in inserted[0]:
            return jsonify({"error": "Ticket creation did not return an ID"}), 500

        return (
            jsonify(
                {
                    "message": f"Ticket {code} created",
                    "ticket_code": code,
                    "id": inserted[0]["id"],
                }
            ),
            201,
        )

    query = supabase.table("tickets")
    if request.args.get("role") == "admin":
        rows = (
            query.select("*, users(full_name)")
            .order("created_at", desc=True)
            .execute()
            .data
            or []
        )
        return jsonify([_flatten_user(dict(row)) for row in rows])

    rows = (
        query.select("*")
        .eq("user_id", request.args.get("user_id"))
        .order("created_at", desc=True)
        .execute()
        .data
        or []
    )
    return jsonify(rows)


@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):
    rows = (
        supabase.table("tickets")
        .select("*, users(full_name)")
        .eq("id", ticket_id)
        .limit(1)
        .execute()
        .data
        or []
    )
    if not rows:
        return jsonify({"error": "Ticket not found"}), 404
    return jsonify(_flatten_user(dict(rows[0])))


@app.route("/api/tickets/<int:ticket_id>/comments", methods=["GET", "POST"])
def ticket_comments(ticket_id):
    tickets_found = (
        supabase.table("tickets")
        .select("id")
        .eq("id", ticket_id)
        .limit(1)
        .execute()
        .data
        or []
    )
    if not tickets_found:
        return jsonify({"error": "Ticket not found"}), 404

    if request.method == "POST":
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return jsonify({"error": "A JSON object is required"}), 400

        message = data.get("message")
        if isinstance(message, str):
            message = message.strip()
        user_id = data.get("user_id")
        if not isinstance(message, str) or not message or len(message) > 3000 or not user_id:
            return jsonify(
                {"error": "A user ID and a comment of 1 to 3000 characters are required"}
            ), 400

        users = (
            supabase.table("users")
            .select("id")
            .eq("id", user_id)
            .limit(1)
            .execute()
            .data
            or []
        )
        if not users:
            return jsonify({"error": "User not found"}), 404

        inserted = (
            supabase.table("comments")
            .insert({"ticket_id": ticket_id, "user_id": user_id, "message": message})
            .execute()
            .data
            or []
        )
        if not inserted or "id" not in inserted[0]:
            return jsonify({"error": "Comment creation did not return an ID"}), 500

        comments = (
            supabase.table("comments")
            .select("*, users(full_name, role)")
            .eq("id", inserted[0]["id"])
            .limit(1)
            .execute()
            .data
            or []
        )
        if not comments:
            return jsonify({"error": "Created comment could not be loaded"}), 500
        return jsonify(_flatten_user(dict(comments[0]))), 201

    rows = (
        supabase.table("comments")
        .select("*, users(full_name, role)")
        .eq("ticket_id", ticket_id)
        .order("created_at")
        .order("id")
        .execute()
        .data
        or []
    )
    return jsonify([_flatten_user(dict(row)) for row in rows])


@app.route("/api/tickets/<int:ticket_id>/status", methods=["PUT"])
def update_ticket_status(ticket_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or "status" not in data:
        return jsonify({"error": "A ticket status is required"}), 400

    updates = {"status": data["status"]}
    if "assigned_to" in data:
        updates["assigned_to"] = data["assigned_to"]
    supabase.table("tickets").update(updates).eq("id", ticket_id).execute()
    return jsonify({"message": "Status updated"})


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)
