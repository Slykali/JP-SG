#!/usr/bin/env python3
"""
Migration script to import existing local photos to Supabase
Run this once to migrate your existing data
"""

import os
import sys
from pathlib import Path
from supabase_service import create_supabase_service
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).parent
ACCEPTED_FOLDER = BASE_DIR / "accepted"
PENDING_FOLDER = BASE_DIR / "pending"
REJECTED_FOLDER = BASE_DIR / "rejected"


def migrate_folder(folder_path: Path, status: str, supabase_service):
    """Migrate photos from a local folder to Supabase"""
    if not folder_path.exists():
        print(f"Folder {folder_path} does not exist, skipping...")
        return 0
    
    count = 0
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(('.jpg', '.jpeg', '.png')):
                file_path = Path(root) / file
                meta_file = file_path.with_suffix(file_path.suffix + '.txt')
                
                # Read metadata
                metadata = {
                    "airport": "GENEL",
                    "model": "",
                    "airline": "",
                    "reg": "",
                    "photographer": ""
                }
                
                if meta_file.exists():
                    try:
                        with open(meta_file, 'r', encoding='utf-8') as f:
                            parts = f.read().strip().split('|')
                            if len(parts) >= 6:
                                metadata = {
                                    "airport": parts[1] if parts[1] else "GENEL",
                                    "model": parts[2] if len(parts) > 2 else "",
                                    "airline": parts[3] if len(parts) > 3 else "",
                                    "reg": parts[4] if len(parts) > 4 else "",
                                    "photographer": parts[5] if len(parts) > 5 else ""
                                }
                    except Exception as e:
                        print(f"Error reading metadata for {file}: {e}")
                
                # Determine airport from folder structure
                rel_path = file_path.relative_to(folder_path)
                if rel_path.parts[0] and rel_path.parts[0] != file:
                    metadata["airport"] = rel_path.parts[0]
                
                # Upload to Supabase
                print(f"Uploading {file_path}...")
                photo_id = supabase_service.upload_photo(str(file_path), metadata)
                
                if photo_id:
                    # If already accepted/rejected, update status
                    if status != "pending":
                        if status == "accepted":
                            supabase_service.accept_photo(photo_id, metadata["airport"])
                        elif status == "rejected":
                            supabase_service.reject_photo(photo_id, "Migrated from local storage")
                    count += 1
                    print(f"  ✓ Uploaded (ID: {photo_id})")
                else:
                    print(f"  ✗ Failed to upload")
    
    return count


def main():
    """Main migration function"""
    # Get Supabase credentials
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("ERROR: SUPABASE_URL and SUPABASE_KEY must be set in .env file")
        print("\nCreate a .env file with:")
        print("SUPABASE_URL=your_project_url")
        print("SUPABASE_KEY=your_service_role_key")
        sys.exit(1)
    
    # Create service
    print("Connecting to Supabase...")
    service = create_supabase_service(supabase_url, supabase_key)
    
    if not service:
        print("Failed to connect to Supabase. Check your credentials.")
        sys.exit(1)
    
    print("Connected! Starting migration...\n")
    
    # Migrate each folder
    total = 0
    
    print("Migrating pending photos...")
    count = migrate_folder(PENDING_FOLDER, "pending", service)
    total += count
    print(f"Migrated {count} pending photos\n")
    
    print("Migrating accepted photos...")
    count = migrate_folder(ACCEPTED_FOLDER, "accepted", service)
    total += count
    print(f"Migrated {count} accepted photos\n")
    
    print("Migrating rejected photos...")
    count = migrate_folder(REJECTED_FOLDER, "rejected", service)
    total += count
    print(f"Migrated {count} rejected photos\n")
    
    print(f"\n✓ Migration complete! Total: {total} photos")


if __name__ == "__main__":
    main()
