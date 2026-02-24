"""
Supabase Service for Sky Gallery Desktop App
Handles all database and storage operations securely
"""

import os
import hashlib
import logging
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime
from supabase import create_client, Client
from supabase.lib.client_options import ClientOptions

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SupabaseService:
    """Service class for Supabase operations"""
    
    def __init__(self, url: str, key: str):
        """Initialize Supabase client"""
        self.url = url
        self.key = key
        self.client: Optional[Client] = None
        self._connect()
    
    def _connect(self):
        """Create Supabase client connection with timeout"""
        try:
            import httpx
            # Create client with shorter timeout for faster startup
            timeout = httpx.Timeout(5.0, connect=3.0)  # 5s total, 3s connect
            try:
                self.client = create_client(
                    self.url, 
                    self.key,
                    options=ClientOptions(
                        timeout=timeout,
                        auto_refresh_token=False,
                        persist_session=False
                    )
                )
            except TypeError:
                # If ClientOptions doesn't support timeout, use default
                self.client = create_client(self.url, self.key)
            
            # Quick test connection (don't wait long) - but don't fail if it times out
            try:
                self.client.table('photos').select('id').limit(1).execute()
            except Exception as test_error:
                # If test fails, still use the client (might be network issue)
                logger.warning(f"Supabase test query failed: {test_error}, but client created")
        except Exception as e:
            logger.error(f"Supabase connection error: {e}")
            raise
    
    def upload_photo(self, file_path: str, metadata: Dict) -> Optional[str]:
        """
        Upload photo to Supabase Storage and create database record
        
        Args:
            file_path: Local path to photo file
            metadata: Dict with keys: airport, model, airline, reg, photographer
            
        Returns:
            Photo ID if successful, None otherwise
        """
        try:
            filename = os.path.basename(file_path)
            file_ext = Path(filename).suffix
            unique_filename = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
            
            # Upload to storage
            storage_path = f"pending/{unique_filename}"
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Upload to Supabase Storage
            self.client.storage.from_("photos").upload(
                storage_path,
                file_data,
                file_options={"content-type": f"image/{file_ext[1:].lower()}"}
            )
            
            # Get public URL
            public_url = self.client.storage.from_("photos").get_public_url(storage_path)
            
            # Create database record
            photo_data = {
                "filename": unique_filename,
                "original_filename": filename,
                "storage_path": storage_path,
                "url": public_url,
                "status": "pending",
                "airport": metadata.get("airport", ""),
                "aircraft_model": metadata.get("model", ""),
                "airline": metadata.get("airline", ""),
                "registration": metadata.get("reg", ""),
                "photographer": metadata.get("photographer", ""),
                "created_at": datetime.now().isoformat()
            }
            
            result = self.client.table("photos").insert(photo_data).execute()
            
            if result.data:
                return result.data[0]["id"]
            return None
            
        except Exception as e:
            logger.error(f"Upload error: {e}")
            return None
    
    def get_pending_photos(self) -> List[Dict]:
        """Get all pending photos"""
        try:
            result = self.client.table("photos").select("*").eq("status", "pending").order("created_at", desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Get pending error: {e}")
            return []
    
    def get_accepted_photos(self, airport: Optional[str] = None) -> List[Dict]:
        """Get all accepted photos, optionally filtered by airport"""
        try:
            query = self.client.table("photos").select("*").eq("status", "accepted")
            if airport:
                query = query.eq("airport", airport)
            result = query.order("created_at", desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Get accepted error: {e}")
            return []
    
    def accept_photo(self, photo_id: str, airport: Optional[str] = None) -> bool:
        """Accept a photo and move it to accepted status"""
        try:
            # Get photo data
            photo_result = self.client.table("photos").select("*").eq("id", photo_id).execute()
            if not photo_result.data:
                return False
            
            photo = photo_result.data[0]
            old_path = photo["storage_path"]
            
            # Determine airport folder
            final_airport = airport or photo.get("airport") or "GENEL"
            
            # Move file in storage
            new_path = f"accepted/{final_airport}/{os.path.basename(old_path)}"
            
            # Download file data
            file_data = self.client.storage.from_("photos").download(old_path)
            # Ensure it's bytes
            if not isinstance(file_data, bytes):
                file_data = file_data if hasattr(file_data, 'read') else bytes(file_data)
            
            # Upload to new location
            self.client.storage.from_("photos").upload(
                new_path,
                file_data if isinstance(file_data, bytes) else file_data.read(),
                file_options={"content-type": "image/jpeg", "upsert": "true"}
            )
            
            # Delete old file
            self.client.storage.from_("photos").remove([old_path])
            
            # Update database
            update_data = {
                "status": "accepted",
                "airport": final_airport,
                "storage_path": new_path,
                "url": self.client.storage.from_("photos").get_public_url(new_path),
                "accepted_at": datetime.now().isoformat()
            }
            
            self.client.table("photos").update(update_data).eq("id", photo_id).execute()
            
            return True
            
        except Exception as e:
            logger.error(f"Accept error: {e}")
            return False
    
    def reject_photo(self, photo_id: str, reason: str, message: Optional[str] = None) -> bool:
        """Reject a photo with a reason and message"""
        try:
            # Get photo data
            photo_result = self.client.table("photos").select("*").eq("id", photo_id).execute()
            if not photo_result.data:
                return False
            
            photo = photo_result.data[0]
            old_path = photo["storage_path"]
            
            # Move file in storage
            new_path = f"rejected/{os.path.basename(old_path)}"
            
            # Download file data
            file_data = self.client.storage.from_("photos").download(old_path)
            # Ensure it's bytes
            if not isinstance(file_data, bytes):
                file_data = file_data if hasattr(file_data, 'read') else bytes(file_data)
            
            # Upload to new location
            self.client.storage.from_("photos").upload(
                new_path,
                file_data if isinstance(file_data, bytes) else file_data.read(),
                file_options={"content-type": "image/jpeg", "upsert": "true"}
            )
            
            # Delete old file
            self.client.storage.from_("photos").remove([old_path])
            
            # Update database
            update_data = {
                "status": "rejected",
                "storage_path": new_path,
                "url": self.client.storage.from_("photos").get_public_url(new_path),
                "rejection_reason": reason,
                "rejection_message": message or "",
                "rejected_at": datetime.now().isoformat()
            }
            
            self.client.table("photos").update(update_data).eq("id", photo_id).execute()
            
            return True
            
        except Exception as e:
            logger.error(f"Reject error: {e}")
            return False
    
    def get_airports(self) -> List[str]:
        """Get list of unique airports from accepted photos"""
        try:
            result = self.client.table("photos").select("airport").eq("status", "accepted").execute()
            airports = set()
            if result.data:
                for photo in result.data:
                    if photo.get("airport"):
                        airports.add(photo["airport"])
            return sorted(list(airports))
        except Exception as e:
            logger.error(f"Get airports error: {e}")
            return []
    
    def download_photo(self, photo_id: str, save_path: str) -> bool:
        """Download a photo from Supabase Storage to local path"""
        try:
            result = self.client.table("photos").select("storage_path").eq("id", photo_id).execute()
            if not result.data:
                return False
            
            storage_path = result.data[0]["storage_path"]
            file_data = self.client.storage.from_("photos").download(storage_path)
            
            # Ensure it's bytes
            if not isinstance(file_data, bytes):
                file_data = file_data.read() if hasattr(file_data, 'read') else bytes(file_data)
            
            with open(save_path, 'wb') as f:
                f.write(file_data if isinstance(file_data, bytes) else file_data)
            
            return True
        except Exception as e:
            logger.error(f"Download error: {e}")
            return False

    def get_notifications(self, user_id: str, unread_only: bool = False) -> List[Dict]:
        """Get notifications for a user"""
        try:
            query = self.client.table("notifications").select("*").eq("user_id", user_id)
            if unread_only:
                query = query.eq("is_read", False)
            result = query.order("created_at", desc=True).execute()
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Get notifications error: {e}")
            return []
    
    def mark_notification_read(self, notification_id: str) -> bool:
        """Mark a notification as read"""
        try:
            self.client.table("notifications").update({"is_read": True}).eq("id", notification_id).execute()
            return True
        except Exception as e:
            logger.error(f"Mark notification read error: {e}")
            return False
    
    def mark_all_notifications_read(self, user_id: str) -> bool:
        """Mark all notifications as read for a user"""
        try:
            self.client.table("notifications").update({"is_read": True}).eq("user_id", user_id).eq("is_read", False).execute()
            return True
        except Exception as e:
            logger.error(f"Mark all notifications read error: {e}")
            return False
    
    def create_notification(self, user_id: str, notification_type: str, title: str, message: str, photo_id: str = None, rejection_reason: str = None, rejection_message: str = None) -> Optional[str]:
        """Create a notification for a user"""
        try:
            notification_data = {
                "user_id": user_id,
                "type": notification_type,
                "title": title,
                "message": message,
                "is_read": False
            }
            if photo_id:
                notification_data["photo_id"] = photo_id
            if rejection_reason:
                notification_data["rejection_reason"] = rejection_reason
            if rejection_message:
                notification_data["rejection_message"] = rejection_message
            
            result = self.client.table("notifications").insert(notification_data).execute()
            if result.data:
                return result.data[0]["id"]
            return None
        except Exception as e:
            logger.error(f"Create notification error: {e}")
            return None

    # ==============================
    # Global alerts (broadcast)
    # ==============================
    def get_active_global_alerts(self) -> List[Dict]:
        """
        Get active global alerts (broadcast messages).
        The desktop app will poll this and show any new alerts to all users.
        """
        try:
            result = (
                self.client
                .table("global_alerts")
                .select("*")
                .eq("is_active", True)
                .order("created_at", desc=True)
                .execute()
            )
            return result.data if result.data else []
        except Exception as e:
            logger.error(f"Get global alerts error: {e}")
            return []
    
    # ==============================
    # User Management Methods
    # ==============================
    
    def hash_password(self, password: str) -> str:
        """
        Hash password using SHA-256 (for production, consider bcrypt or argon2)
        In production, use bcrypt: bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        """
        return hashlib.sha256(password.encode()).hexdigest()
    
    def verify_password(self, password: str, password_hash: str) -> bool:
        """Verify password against hash"""
        if not password or not password_hash:
            return False
        hashed_input = self.hash_password(password)
        return hashed_input == password_hash
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email address"""
        try:
            result = self.client.table("users").select("*").eq("email", email.lower().strip()).execute()
            if result.data and len(result.data) > 0:
                return result.data[0]
            return None
        except Exception as e:
            logger.error(f"Get user by email error: {e}")
            return None
    
    def create_user(self, user_data: Dict) -> Optional[str]:
        """
        Create a new user with hashed password
        
        Args:
            user_data: Dict with keys: email, password, photographer_name, full_name, etc.
            
        Returns:
            User ID if successful, None otherwise
        """
        try:
            # Hash password
            password = user_data.pop("password", "")
            if password:
                user_data["password_hash"] = self.hash_password(password)
            
            # Ensure email is lowercase
            if "email" in user_data:
                user_data["email"] = user_data["email"].lower().strip()
            
            # Set default values
            user_data.setdefault("username", user_data.get("email", "").split("@")[0])
            user_data.setdefault("is_screener", False)
            user_data.setdefault("is_admin", False)
            user_data.setdefault("is_verified", False)
            user_data.setdefault("created_at", datetime.now().isoformat())
            
            result = self.client.table("users").insert(user_data).execute()
            
            if result.data:
                logger.info(f"User created: {user_data.get('email')}")
                return result.data[0]["id"]
            return None
        except Exception as e:
            logger.error(f"Create user error: {e}")
            return None
    
    def update_user(self, user_id: str, user_data: Dict) -> bool:
        """Update user information"""
        try:
            # If password is being updated, hash it
            if "password" in user_data:
                password = user_data.pop("password")
                user_data["password_hash"] = self.hash_password(password)
            
            # Ensure email is lowercase if being updated
            if "email" in user_data:
                user_data["email"] = user_data["email"].lower().strip()
            
            user_data["updated_at"] = datetime.now().isoformat()
            
            self.client.table("users").update(user_data).eq("id", user_id).execute()
            logger.info(f"User updated: {user_id}")
            return True
        except Exception as e:
            logger.error(f"Update user error: {e}")
            return False
    
    def authenticate_user(self, email: str, password: str) -> Optional[Dict]:
        """
        Authenticate user with email and password
        
        Returns:
            User dict if authentication successful, None otherwise
        """
        try:
            user = self.get_user_by_email(email)
            if not user:
                logger.warning(f"User not found: {email}")
                return None
            
            password_hash = user.get("password_hash")
            if not password_hash:
                logger.warning(f"User has no password hash: {email}")
                return None
            
            if not self.verify_password(password, password_hash):
                logger.warning(f"Invalid password for user: {email}")
                return None
            
            # Update last_login
            try:
                self.client.table("users").update({
                    "last_login": datetime.now().isoformat()
                }).eq("id", user["id"]).execute()
            except:
                pass  # Non-critical
            
            logger.info(f"User authenticated: {email}")
            return user
        except Exception as e:
            logger.error(f"Authenticate user error: {e}")
            return None

    def create_or_refresh_session(
        self,
        user_id: str,
        device_id: str,
        session_token: str,
        expires_at: Optional[str],
        last_ip: Optional[str] = None,
        user_agent: Optional[str] = None,
        remembered: bool = True
    ) -> bool:
        """Create a new remember-me session and revoke previous ones for the device."""
        try:
            # Revoke old sessions for this device
            self.client.table("user_sessions").update({
                "revoked_at": datetime.now().isoformat()
            }).eq("user_id", user_id).eq("device_id", device_id).execute()
            
            session_data = {
                "user_id": user_id,
                "device_id": device_id,
                "session_token": session_token,
                "last_ip": last_ip or "",
                "user_agent": user_agent or "",
                "remembered": remembered,
                "created_at": datetime.now().isoformat(),
                "last_used_at": datetime.now().isoformat(),
                "expires_at": expires_at
            }
            self.client.table("user_sessions").insert(session_data).execute()
            return True
        except Exception as e:
            logger.error(f"Create session error: {e}")
            return False

    def get_user_by_session(self, session_token: str, device_id: str, last_ip: Optional[str] = None) -> Optional[Dict]:
        """Get user by remember-me session token and device ID."""
        try:
            result = (
                self.client.table("user_sessions")
                .select("*")
                .eq("session_token", session_token)
                .eq("device_id", device_id)
                .limit(1)
                .execute()
            )
            if not result.data:
                return None
            
            session = result.data[0]
            if session.get("revoked_at"):
                return None
            
            expires_at = session.get("expires_at")
            if expires_at:
                try:
                    if datetime.fromisoformat(expires_at.replace("Z", "+00:00")) < datetime.now().astimezone():
                        return None
                except Exception:
                    pass
            
            # Update last used + IP
            update_data = {"last_used_at": datetime.now().isoformat()}
            if last_ip:
                update_data["last_ip"] = last_ip
            self.client.table("user_sessions").update(update_data).eq("id", session["id"]).execute()
            
            user_result = self.client.table("users").select("*").eq("id", session["user_id"]).limit(1).execute()
            if user_result.data:
                return user_result.data[0]
            return None
        except Exception as e:
            logger.error(f"Get session user error: {e}")
            return None

    def revoke_session(self, session_token: str, device_id: str) -> bool:
        """Revoke a remember-me session."""
        try:
            self.client.table("user_sessions").update({
                "revoked_at": datetime.now().isoformat()
            }).eq("session_token", session_token).eq("device_id", device_id).execute()
            return True
        except Exception as e:
            logger.error(f"Revoke session error: {e}")
            return False


def create_supabase_service(url: str, key: str) -> Optional[SupabaseService]:
    """Factory function to create Supabase service"""
    try:
        return SupabaseService(url, key)
    except Exception as e:
        logger.error(f"Failed to create Supabase service: {e}")
        return None
