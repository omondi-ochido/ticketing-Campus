# CampusDesk ICT — Campus Helpdesk & Asset Ticketing System

A lightweight, mobile-responsive IT support desk and ticketing web application designed for university campuses. Students and staff can report lab, Wi-Fi, or hardware faults manually or by scanning location/device QR stickers, while ICT administrators monitor live campus infrastructure health and manage ticket workflows.

## Key Features
* **QR Code Location & Asset Tagging:** Admins generate printable QR stickers for specific rooms, routers, or lab PCs. Scanning a sticker opens the ticket form with the exact location and category pre-filled.
* **Admin Live Campus Service Status:** Real-time infrastructure status controls (`Online`, `Degraded`, `Offline`) for Campus Wi-Fi, Student Portal, and Lab Networks.
* **Role-Based Portals:** Dedicated dashboards for **Students/Staff** (submit & track tickets) and **ICT Admins** (KPI overview, status pipeline, filtering, and service toggles).
* **Ticket Discussion Threads:** Built-in comment history on every ticket for follow-ups between requesters and technicians.
* **Mobile-First Responsive UI:** Adapts cleanly across smartphones, tablets, and desktops.

## Tech Stack
* **Backend:** Python 3, Flask, Flask-CORS, Supabase (PostgreSQL)
* **Frontend:** Self-contained HTML5, Tailwind CSS, Vanilla JavaScript, `qrcode.js`

## Local Setup & Running (Two-Terminal Architecture)

### 1. Start the Backend API (Terminal 1)
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cd backend && python3 app.py
```
Runs on `http://127.0.0.1:5000`.

### 2. Start the Frontend Server (Terminal 2)
```bash
cd frontend
python3 -m http.server 8000
```
Open `http://127.0.0.1:8000` in your browser.

## Demo Accounts
* **ICT Admin:** `admin@campus.ac.ke` / `admin123`
* **Student:** `student@campus.ac.ke` / `student123`
