"""
Simple backend (Supabase) connectivity check for Sky Gallery.

Run:
    python3 backend_check.py
"""

import os
from dotenv import load_dotenv

from supabase_service import create_supabase_service


def check_backend() -> None:
    """Check that Supabase URL/KEY are set and basic queries work."""
    print("=== Sky Gallery Backend Check ===")

    # Load .env if present
    load_dotenv()

    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")

    # 1) Check env vars
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY is missing.")
        print("   Please set them in your environment or in a .env file.")
        return

    print(f"SUPABASE_URL: {supabase_url}")

    # 2) Try to create service (this already does a test query on 'photos')
    service = create_supabase_service(supabase_url, supabase_key)
    if not service:
        print("❌ Could not create SupabaseService. Check your URL/KEY.")
        return

    print("✅ Connection to Supabase succeeded.")

    # 3) Optional: quick sanity checks on important tables
    try:
        photos = service.client.table("photos").select("id").limit(1).execute()
        users = service.client.table("users").select("id").limit(1).execute()
        settings = service.client.table("settings").select("key").limit(1).execute()

        print(f"Photos table OK (rows: {len(photos.data) if photos.data else 0})")
        print(f"Users table OK (rows: {len(users.data) if users.data else 0})")
        print(f"Settings table OK (rows: {len(settings.data) if settings.data else 0})")

        print("🎉 Backend looks healthy.")
    except Exception as e:
        print(f"⚠️ Backend check error: {e}")
        print("   Tables might not be migrated correctly or RLS/policies may block access.")


if __name__ == "__main__":
    check_backend()

