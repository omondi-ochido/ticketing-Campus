import os
from pathlib import Path

from dotenv import load_dotenv
from supabase import Client, create_client
from werkzeug.security import generate_password_hash

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("Missing SUPABASE_URL or SUPABASE_KEY in .env file!")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)


def init_db() -> None:
    users = supabase.table("users").select("id").limit(1).execute().data or []
    if not users:
        supabase.table("users").insert(
            [
                {
                    "full_name": "ICT Admin",
                    "email": "admin@campus.ac.ke",
                    "password_hash": generate_password_hash("admin123"),
                    "role": "admin",
                    "department": "ICT Directorate",
                },
                {
                    "full_name": "Brian Ochieng",
                    "email": "student@campus.ac.ke",
                    "password_hash": generate_password_hash("student123"),
                    "role": "student",
                    "department": "Computer Science",
                },
            ]
        ).execute()

    services = supabase.table("campus_services").select("id").limit(1).execute().data or []
    if not services:
        supabase.table("campus_services").insert(
            [
                {"service_name": name, "status": "Online"}
                for name in (
                    "Campus Wi-Fi (Eduroam)",
                    "Student Portal & ERP",
                    "ICT Computer Labs Network",
                    "Main Library Internet",
                )
            ]
        ).execute()


if __name__ == "__main__":
    init_db()
    print("Seeded default data into Supabase when tables were empty.")
