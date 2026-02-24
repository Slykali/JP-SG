#!/usr/bin/env python3
"""
Sky Gallery Ultimate Professional Desktop Application
Premium UI with gallery preview, required authentication, and professional features
"""

import sys
import os
import json
import socket
import shutil
import urllib.request
import logging
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QMessageBox, QLineEdit, QFormLayout,
    QDialog, QListWidget, QInputDialog, QScrollArea, QComboBox, QGridLayout,
    QTextEdit, QSplitter, QCheckBox, QFrame, QStackedWidget, QGroupBox,
    QProgressBar, QTabWidget, QGraphicsView, QGraphicsScene, QGraphicsPixmapItem
)
from PyQt6.QtGui import (
    QPixmap, QFont, QIcon, QColor, QPalette, QImage, QPainter, QBrush
)
from PyQt6.QtCore import Qt, QSize, QThread, pyqtSignal, QTimer, QRectF
from PIL import Image
from dotenv import load_dotenv

# Try to import Supabase service
try:
    from supabase_service import create_supabase_service, SupabaseService
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    logger.warning("Supabase not available")

# Try to import ScreenerPanel and GalleryWindow
try:
    from desktop_app_supabase import ScreenerPanel, GalleryWindow
    SCREENER_AVAILABLE = True
    GALLERY_AVAILABLE = True
except ImportError as e:
    SCREENER_AVAILABLE = False
    GALLERY_AVAILABLE = False
    logger.warning(f"desktop_app_supabase not available: {e}")

# Application directories
if getattr(sys, 'frozen', False):
    # For frozen apps (PyInstaller), find the bundle directory
    BASE_DIR = Path(sys.executable).parent
    # For macOS .app bundles, Resources folder is in parent
    if sys.platform == 'darwin':
        RESOURCES_DIR = BASE_DIR.parent / 'Resources'
    else:
        RESOURCES_DIR = BASE_DIR / 'Resources'
else:
    BASE_DIR = Path(__file__).parent
    RESOURCES_DIR = BASE_DIR

# Load environment variables
env_loaded = False
env_paths = [
    RESOURCES_DIR / '.env' if getattr(sys, 'frozen', False) else BASE_DIR / '.env',
    BASE_DIR / '.env',
    Path('.env'),
    Path.home() / '.skygallery' / '.env',
]

for env_path in env_paths:
    try:
        if env_path.exists():
            try:
                load_dotenv(env_path, override=False)
                env_loaded = True
                logger.info(f"Loaded .env from {env_path}")
                break
            except Exception as e:
                logger.warning(f"Could not load .env from {env_path}: {e}")
                continue
    except Exception as e:
        logger.warning(f"Error checking .env path {env_path}: {e}")
        continue

if not env_loaded:
    try:
        load_dotenv(override=False)
    except Exception as e:
        logger.warning(f"Could not load .env from default location: {e}")
    
# If .env still not found and we're frozen, use defaults (already set in code)
if getattr(sys, 'frozen', False) and not env_loaded:
    logger.info("Using default Supabase configuration (no .env file found)")

PENDING_FOLDER = BASE_DIR / "pending"
ACCEPTED_FOLDER = BASE_DIR / "accepted"
REJECTED_FOLDER = BASE_DIR / "rejected"
DATA_FOLDER = BASE_DIR / "data"

for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER, DATA_FOLDER]:
    folder.mkdir(exist_ok=True)

# Local screener password storage
SCREENER_PASSWORD_FILE = BASE_DIR / ".screener_password"
DEFAULT_SCREENER_PASSWORD = "skyscreen+0707"

def get_screener_password() -> str:
    """Load screener password from local file or create default."""
    try:
        if SCREENER_PASSWORD_FILE.exists():
            content = SCREENER_PASSWORD_FILE.read_text(encoding="utf-8").strip()
            if content:
                return content
        SCREENER_PASSWORD_FILE.write_text(DEFAULT_SCREENER_PASSWORD, encoding="utf-8")
    except Exception as e:
        logger.error(f"Failed to read/write screener password: {e}")
    return DEFAULT_SCREENER_PASSWORD

# Remember-me session storage
REMEMBER_FILE = BASE_DIR / ".remember_me.json"
REMEMBER_DAYS = 30

def load_remembered_session() -> Optional[Dict]:
    try:
        if REMEMBER_FILE.exists():
            data = json.loads(REMEMBER_FILE.read_text(encoding="utf-8"))
            expires_at = data.get("expires_at")
            if expires_at:
                try:
                    if datetime.fromisoformat(expires_at.replace("Z", "+00:00")) < datetime.now().astimezone():
                        return None
                except Exception:
                    pass
            return data
    except Exception as e:
        logger.error(f"Failed to load remembered session: {e}")
    return None

def save_remembered_session(data: Dict) -> None:
    try:
        REMEMBER_FILE.write_text(json.dumps(data), encoding="utf-8")
    except Exception as e:
        logger.error(f"Failed to save remembered session: {e}")

def clear_remembered_session() -> None:
    try:
        if REMEMBER_FILE.exists():
            REMEMBER_FILE.unlink()
    except Exception as e:
        logger.error(f"Failed to clear remembered session: {e}")

def get_or_create_device_id() -> str:
    data = load_remembered_session()
    if data and data.get("device_id"):
        return data["device_id"]
    return uuid.uuid4().hex

def install_global_exception_handler():
    def _handle_exception(exctype, value, tb):
        error_msg = f"{exctype.__name__}: {str(value)}"
        logger.critical(f"Unhandled exception: {error_msg}", exc_info=(exctype, value, tb))
        
        # Write to log file for debugging
        try:
            log_file = BASE_DIR / "error.log"
            with open(log_file, "a", encoding="utf-8") as f:
                import traceback
                f.write(f"\n{datetime.now().isoformat()}\n")
                f.write(f"{error_msg}\n")
                traceback.print_exception(exctype, value, tb, file=f)
                f.write("\n" + "="*80 + "\n")
        except Exception:
            pass
        
        try:
            QMessageBox.critical(
                None,
                "Unexpected Error",
                f"Sky Gallery encountered an unexpected error:\n\n{error_msg}\n\n"
                "The app will try to continue. Please check error.log for details."
            )
        except Exception:
            pass
    sys.excepthook = _handle_exception

# Configuration
MAX_WIDTH, MAX_HEIGHT = 1280, 853
MAX_UPLOAD_MB = 5
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

# Supabase configuration
USE_SUPABASE = os.getenv("USE_SUPABASE", "true").lower() == "true"
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://puaoqerutmhupcnqmqzq.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ")

# Load reference data
def load_json_data(filename: str) -> List[Dict]:
    """Load JSON data file"""
    filepath = DATA_FOLDER / filename
    if filepath.exists():
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return []
    return []

AIRCRAFT_MODELS = load_json_data("aircraft_models.json")
AIRLINES = load_json_data("airlines.json")
AIRPORTS = load_json_data("airports.json")

# ============================================
# BACKGROUND WORKERS
# ============================================
class SupabaseConnectWorker(QThread):
    """Background worker to connect to Supabase without blocking UI"""
    connected = pyqtSignal(object)
    failed = pyqtSignal(str)
    
    def __init__(self, url: str, key: str):
        super().__init__()
        self.url = url
        self.key = key
    
    def run(self):
        try:
            # Very short timeout - fail fast if connection is slow
            import threading
            import queue
            
            result_queue = queue.Queue()
            
            def connect_with_timeout():
                try:
                    service = create_supabase_service(self.url, self.key)
                    result_queue.put(('success', service))
                except Exception as e:
                    result_queue.put(('error', str(e)))
            
            # Run connection in a thread with very short timeout
            thread = threading.Thread(target=connect_with_timeout)
            thread.daemon = True
            thread.start()
            thread.join(timeout=3.0)  # Max 3 seconds - fail fast!
            
            if thread.is_alive():
                # Connection is taking too long, fail immediately
                self.failed.emit("Connection timeout")
            else:
                try:
                    result_type, result_data = result_queue.get_nowait()
                    if result_type == 'success':
                        self.connected.emit(result_data)
                    else:
                        self.failed.emit(result_data)
                except queue.Empty:
                    self.failed.emit("Connection failed")
        except Exception as e:
            self.failed.emit(str(e))

# Internet connection check
def check_internet_connection() -> bool:
    """Check if internet connection is available"""
    try:
        # Try to connect to a reliable server with short timeout
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except (OSError, socket.timeout):
        try:
            # Try Google DNS
            socket.create_connection(("1.1.1.1", 53), timeout=2)
            return True
        except (OSError, socket.timeout):
            return False

def get_user_location_from_ip() -> Optional[Dict[str, str]]:
    """
    Get user location from IP address using free geolocation API
    
    Returns:
        Dict with 'city', 'country', 'ip' keys, or None if detection fails
    """
    try:
        # Get public IP
        try:
            ip_response = urllib.request.urlopen("https://api.ipify.org", timeout=3)
            public_ip = ip_response.read().decode().strip()
        except:
            logger.warning("Could not get public IP address")
            return None
        
        if not public_ip:
            return None
        
        # Get location from IP
        try:
            location_url = f"http://ip-api.com/json/{public_ip}?fields=status,message,country,city,query"
            location_response = urllib.request.urlopen(location_url, timeout=5)
            location_data = json.loads(location_response.read().decode())
            
            if location_data.get("status") == "success":
                return {
                    "ip": location_data.get("query", public_ip),
                    "city": location_data.get("city", ""),
                    "country": location_data.get("country", ""),
                    "location": f"{location_data.get('city', '')}, {location_data.get('country', '')}".strip(", ")
                }
        except Exception as e:
            logger.warning(f"IP geolocation error: {e}")
            return None
        
        return None
    except Exception as e:
        logger.error(f"Location detection error: {e}")
        return None

# User session management
class UserSession:
    """User session management with real authentication"""
    def __init__(self):
        self.current_user = None
        self.is_logged_in = False
    
    def login(self, email: str, password: str, supabase_service=None) -> bool:
        """
        Login user with real authentication
        
        Args:
            email: User email address
            password: User password (plain text, will be hashed and verified)
            supabase_service: SupabaseService instance
            
        Returns:
            True if login successful, False otherwise
        """
        if not email or not password:
            logger.warning("Login attempt with empty email or password")
            return False
        
        if not supabase_service:
            logger.error("Cannot login: Supabase service not available")
            return False
        
        try:
            # Authenticate user using real password verification
            user = supabase_service.authenticate_user(email, password)
            
            if not user:
                logger.warning(f"Authentication failed for: {email}")
                return False
            
            # Set current user with all data from database
            self.current_user = user
            self.is_logged_in = True
            
            # Ensure photographer_name exists (fallback to email username)
            if not self.current_user.get("photographer_name"):
                self.current_user["photographer_name"] = email.split("@")[0]
            
            logger.info(f"User logged in successfully: {email}")
            return True
            
        except Exception as e:
            logger.error(f"Login error: {e}")
            return False
    
    def logout(self):
        """Logout user"""
        self.current_user = None
        self.is_logged_in = False
    
    def is_screener(self) -> bool:
        return self.current_user and self.current_user.get("is_screener", False)

SESSION = UserSession()

# ============================================
# INTERNET CHECK DIALOG
# ============================================

class NoInternetDialog(QDialog):
    """Dialog shown when no internet connection"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("No Internet Connection")
        self.setModal(True)
        self.setFixedSize(500, 350)
        
        self.setStyleSheet("""
            QDialog {
                background: #1e293b;
            }
            QLabel {
                color: #f1f5f9;
            }
            QPushButton {
                background: #3b82f6;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 14px 28px;
                font-size: 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #2563eb;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(24)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Icon
        icon = QLabel("⚠️")
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon.setFont(QFont("SF Pro Display", 64))
        layout.addWidget(icon)
        
        # Title
        title = QLabel("No Internet Connection")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Message
        message = QLabel(
            "Sky Gallery requires an active internet connection to function.\n\n"
            "Please check your internet connection and try again."
        )
        message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        message.setWordWrap(True)
        message.setStyleSheet("color: #94a3b8; font-size: 14px;")
        layout.addWidget(message)
        
        # Retry button
        retry_btn = QPushButton("Retry Connection")
        retry_btn.clicked.connect(self.retry_connection)
        layout.addWidget(retry_btn)
        
        # Exit button
        exit_btn = QPushButton("Exit Application")
        exit_btn.setStyleSheet("background: #dc2626;")
        exit_btn.clicked.connect(self.reject)
        layout.addWidget(exit_btn)
        
        self.setLayout(layout)
    
    def retry_connection(self):
        """Retry internet connection"""
        if check_internet_connection():
            self.accept()
        else:
            QMessageBox.warning(self, "Still Offline", "Still no internet connection. Please check your network.")

# ============================================
# PROFESSIONAL SIGNUP DIALOG
# ============================================

class ProfessionalSignupDialog(QDialog):
    """Modern professional signup dialog with beautiful design"""
    def __init__(self, parent=None, supabase_service=None):
        super().__init__(parent)
        self.setWindowTitle("Create Account - Sky Gallery")
        self.setFixedSize(840, 1040)
        self.setModal(True)
        self.supabase_service = supabase_service
        
        # Center window on screen
        if parent:
            parent_geometry = parent.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - 840) // 2
            y = parent_geometry.y() + (parent_geometry.height() - 1040) // 2
            self.move(x, y)
        else:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - 840) // 2
            y = (screen.height() - 1040) // 2
            self.move(x, y)
        
        # Store references to "Other" input fields
        self.other_inputs = {}
        
        # Detect and auto-fill location on startup
        QTimer.singleShot(500, self._auto_fill_location)
        
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0f172a, stop:0.5 #1e293b, stop:1 #0f172a);
            }
            QLabel {
                color: #f1f5f9;
                background: transparent;
            }
            QLineEdit, QComboBox, QTextEdit {
                background: #1e293b;
                border: 2px solid #475569;
                border-radius: 12px;
                padding: 16px 20px;
                font-size: 16px;
                color: #ffffff;
                min-height: 60px;
            }
            QTextEdit {
                min-height: 80px;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 2px solid #3b82f6;
                background: #1e293b;
                outline: none;
            }
            QLineEdit::placeholder, QTextEdit::placeholder {
                color: #64748b;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox QAbstractItemView {
                background: #1e293b;
                border: 2px solid #334155;
                border-radius: 8px;
                selection-background-color: #3b82f6;
                selection-color: #ffffff;
                color: #f1f5f9;
                padding: 8px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 18px 32px;
                font-size: 18px;
                font-weight: 600;
                min-height: 66px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1d4ed8, stop:1 #1e40af);
            }
            QPushButton#secondary {
                background: transparent;
                color: #94a3b8;
                border: 2px solid #475569;
                min-height: 62px;
                font-weight: 500;
            }
            QPushButton#secondary:hover {
                background: rgba(71, 85, 105, 0.2);
                border-color: #64748b;
            }
            QGroupBox {
                border: 2px solid #475569;
                border-radius: 16px;
                margin-top: 16px;
                padding-top: 20px;
                font-size: 16px;
                font-weight: 600;
                color: #e2e8f0;
                background: rgba(30, 41, 59, 0.5);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top left;
                padding: 0 12px;
                color: #e2e8f0;
                font-weight: 600;
                left: 16px;
            }
            QScrollArea {
                border: none;
                background: transparent;
            }
            QScrollBar:vertical {
                background: #1e293b;
                width: 12px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #475569;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #64748b;
            }
        """)
        
        # Main layout
        root_layout = QVBoxLayout()
        root_layout.setSpacing(0)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addStretch()
        
        # Main card
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background: rgba(30, 41, 59, 0.95);
                border-radius: 24px;
                border: 1px solid rgba(71, 85, 105, 0.5);
            }
        """)
        card.setFixedWidth(700)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(24)
        card_layout.setContentsMargins(48, 48, 48, 48)
        
        # Header
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        icon_label = QLabel("✈️")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFont(QFont("SF Pro Display", 48))
        icon_label.setStyleSheet("color: #ffffff; margin: 0px; padding: 0px;")
        header_layout.addWidget(icon_label)
        
        title = QLabel("Join Sky Gallery")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin: 0px; padding: 0px; letter-spacing: -0.5px;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Create your photographer account")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("SF Pro Text", 17))
        subtitle.setStyleSheet("color: #94a3b8; margin: 0px; padding: 0px;")
        header_layout.addWidget(subtitle)
        
        card_layout.addLayout(header_layout)
        card_layout.addSpacing(12)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background: #334155; max-height: 1px; margin: 0px;")
        card_layout.addWidget(divider)
        card_layout.addSpacing(20)
        
        # Scroll area for form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(16)
        form_layout.setContentsMargins(0, 0, 0, 0)
        
        # Helper function to create field
        def create_field(label_text, input_widget, required=False):
            container = QVBoxLayout()
            container.setSpacing(6)
            
            label = QLabel(f"{label_text}{' *' if required else ''}")
            label.setAlignment(Qt.AlignmentFlag.AlignLeft)
            label.setFont(QFont("SF Pro Text", 15, QFont.Weight.Medium))
            label.setStyleSheet("color: #e2e8f0; margin: 0px; padding: 0px;")
            container.addWidget(label)
            
            if hasattr(input_widget, "setAlignment"):
                input_widget.setAlignment(Qt.AlignmentFlag.AlignLeft)
            container.addWidget(input_widget)
            
            return container
        
        # Account Information
        account_group = QGroupBox("Account Information")
        account_layout = QVBoxLayout()
        account_layout.setSpacing(14)
        account_layout.setContentsMargins(16, 24, 16, 16)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("your.email@example.com")
        account_layout.addLayout(create_field("Email", self.email_input, required=True))
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Minimum 8 characters")
        account_layout.addLayout(create_field("Password", self.password_input, required=True))
        
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setPlaceholderText("Confirm your password")
        account_layout.addLayout(create_field("Confirm Password", self.confirm_password_input, required=True))
        
        account_group.setLayout(account_layout)
        form_layout.addWidget(account_group)
        
        # Personal Information
        personal_group = QGroupBox("Personal Information")
        personal_layout = QVBoxLayout()
        personal_layout.setSpacing(14)
        personal_layout.setContentsMargins(16, 24, 16, 16)
        
        self.full_name_input = QLineEdit()
        self.full_name_input.setPlaceholderText("Your full name")
        personal_layout.addLayout(create_field("Full Name", self.full_name_input, required=True))
        
        self.photographer_name_input = QLineEdit()
        self.photographer_name_input.setPlaceholderText("Name displayed on your photos")
        personal_layout.addLayout(create_field("Photographer Name", self.photographer_name_input, required=True))
        
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("City, Country")
        personal_layout.addLayout(create_field("Location", self.location_input))
        
        personal_group.setLayout(personal_layout)
        form_layout.addWidget(personal_group)
        
        # Photography Equipment
        equipment_group = QGroupBox("Photography Equipment")
        equipment_layout = QVBoxLayout()
        equipment_layout.setSpacing(14)
        equipment_layout.setContentsMargins(16, 24, 16, 16)
        
        self.camera_make_input = QComboBox()
        self.camera_make_input.setEditable(False)
        self.camera_make_input.addItems(["Canon", "Nikon", "Sony", "Fujifilm", "Panasonic", "Olympus", "Other"])
        equipment_layout.addLayout(create_field("Camera Make", self.camera_make_input, required=True))
        
        self.camera_make_other_input = QLineEdit()
        self.camera_make_other_input.setPlaceholderText("Please specify camera make")
        self.camera_make_other_input.hide()
        equipment_layout.addWidget(self.camera_make_other_input)
        self.other_inputs["camera_make"] = self.camera_make_other_input
        self.camera_make_input.currentTextChanged.connect(lambda: self._show_other_input("camera_make"))
        
        self.camera_model_input = QLineEdit()
        self.camera_model_input.setPlaceholderText("e.g., EOS R5, D850, A7R IV")
        equipment_layout.addLayout(create_field("Camera Model", self.camera_model_input, required=True))
        
        self.lens_input = QLineEdit()
        self.lens_input.setPlaceholderText("e.g., 70-200mm f/2.8")
        equipment_layout.addLayout(create_field("Lens Information", self.lens_input))
        
        self.experience_input = QComboBox()
        self.experience_input.setEditable(False)
        self.experience_input.addItems(["", "Beginner", "Intermediate", "Advanced", "Professional", "Other"])
        equipment_layout.addLayout(create_field("Experience Level", self.experience_input))
        
        self.experience_other_input = QLineEdit()
        self.experience_other_input.setPlaceholderText("Please specify experience level")
        self.experience_other_input.hide()
        equipment_layout.addWidget(self.experience_other_input)
        self.other_inputs["experience"] = self.experience_other_input
        self.experience_input.currentTextChanged.connect(lambda: self._show_other_input("experience"))
        
        equipment_group.setLayout(equipment_layout)
        form_layout.addWidget(equipment_group)
        
        # Optional Information
        optional_group = QGroupBox("Additional Information (Optional)")
        optional_layout = QVBoxLayout()
        optional_layout.setSpacing(14)
        optional_layout.setContentsMargins(16, 24, 16, 16)
        
        self.website_input = QLineEdit()
        self.website_input.setPlaceholderText("https://yourwebsite.com")
        optional_layout.addLayout(create_field("Website/Portfolio", self.website_input))
        
        self.bio_input = QTextEdit()
        self.bio_input.setPlaceholderText("Tell us about yourself and your photography...")
        optional_layout.addLayout(create_field("Bio", self.bio_input))
        
        optional_group.setLayout(optional_layout)
        form_layout.addWidget(optional_group)
        
        form_layout.addStretch()
        
        scroll.setWidget(form_widget)
        card_layout.addWidget(scroll, 1)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_layout.addWidget(cancel_btn)
        
        signup_btn = QPushButton("Create Account")
        signup_btn.setDefault(True)
        signup_btn.clicked.connect(self.validate_and_accept)
        signup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_layout.addWidget(signup_btn, 2)
        
        card_layout.addLayout(btn_layout)
        
        # Footer
        footer = QLabel("By creating an account, you agree to our Terms of Service and Privacy Policy")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setFont(QFont("SF Pro Text", 11))
        footer.setStyleSheet("color: #64748b; margin: 12px 0px 0px 0px; padding: 0px;")
        footer.setWordWrap(True)
        card_layout.addWidget(footer)
        
        root_layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
        root_layout.addStretch()
        
        self.setLayout(root_layout)
    
    def _show_other_input(self, field_name):
        """Show/hide 'Other' input field based on selection"""
        try:
            if field_name not in self.other_inputs:
                return
            
            other_input = self.other_inputs[field_name]
            if field_name == "camera_make":
                combo = self.camera_make_input
            elif field_name == "experience":
                combo = self.experience_input
            else:
                return
            
            if combo and combo.currentText() == "Other":
                other_input.show()
            else:
                other_input.hide()
                other_input.clear()
        except (AttributeError, KeyError) as e:
            # Input not yet created, ignore
            pass
    
    def validate_and_accept(self):
        """Validate and create account"""
        try:
            # Validate required fields only
            email = self.email_input.text().strip()
            password = self.password_input.text()
            confirm = self.confirm_password_input.text()
            photographer_name = self.photographer_name_input.text().strip()
            full_name = self.full_name_input.text().strip()
            camera_make = self.camera_make_input.currentText().strip()
            camera_model = self.camera_model_input.text().strip()
            
            # Required: Email
            if not email:
                QMessageBox.warning(self, "Validation Error", "Email address is required")
                self.email_input.setFocus()
                return
            
            if "@" not in email or "." not in email.split("@")[-1]:
                QMessageBox.warning(self, "Validation Error", "Please enter a valid email address")
                self.email_input.setFocus()
                return
            
            # Required: Password
            if len(password) < 8:
                QMessageBox.warning(self, "Validation Error", "Password must be at least 8 characters")
                return
            
            if password != confirm:
                QMessageBox.warning(self, "Validation Error", "Passwords do not match")
                return
            
            # Required: Full Name
            if not full_name:
                QMessageBox.warning(self, "Validation Error", "Full name is required")
                return
            
            # Required: Photographer Name
            if not photographer_name:
                QMessageBox.warning(self, "Validation Error", "Photographer name is required")
                return
            
            # Required: Camera Make
            camera_make = camera_make.strip() if camera_make else ""
            if not camera_make:
                QMessageBox.warning(self, "Validation Error", "Camera make is required")
                self.camera_make_input.setFocus()
                return
            
            # If Camera Make is "Other", require other input
            if camera_make == "Other":
                other_value = self.camera_make_other_input.text().strip()
                if not other_value:
                    QMessageBox.warning(self, "Validation Error", "Please specify camera make")
                    self.camera_make_other_input.setFocus()
                    return
            
            # Required: Camera Model
            if not camera_model:
                QMessageBox.warning(self, "Validation Error", "Camera model is required")
                self.camera_model_input.setFocus()
                return
            
            # If Experience is "Other", require other input
            experience = self.experience_input.currentText().strip()
            if experience == "Other":
                experience_other = self.experience_other_input.text().strip()
                if not experience_other:
                    QMessageBox.warning(self, "Validation Error", "Please specify experience level")
                    self.experience_other_input.setFocus()
                    return
            
            # All required validations passed - create user in database
            if not self.supabase_service:
                QMessageBox.critical(self, "Error", "Cannot create account: Database connection not available.")
                return
            
            # Get user data
            user_data = self.get_user_data()
            
            # Check if user already exists
            existing_user = self.supabase_service.get_user_by_email(email)
            if existing_user:
                QMessageBox.warning(self, "Account Exists", "An account with this email already exists. Please sign in instead.")
                return
            
            # Create user in database
            user_id = self.supabase_service.create_user(user_data)
            
            if not user_id:
                QMessageBox.critical(self, "Error", "Failed to create account. Please try again or contact support.")
                return
            
            # Show success message
            msg = QMessageBox(self)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setWindowTitle("Account Created")
            msg.setText("Account Created Successfully")
            msg.setInformativeText(
                f"Your account has been created!\n\n"
                f"Email: {email}\n"
                f"Photographer Name: {photographer_name}\n\n"
                "You can now sign in to start uploading photos."
            )
            msg.setStandardButtons(QMessageBox.StandardButton.Ok)
            msg.exec()
            
            self.accept()
        except Exception as e:
            logger.error(f"Error in signup validation: {e}")
            QMessageBox.critical(self, "Error", f"An error occurred while creating your account: {str(e)}")
    
    def _auto_fill_location(self):
        """Auto-fill location field from IP detection"""
        if not self.location_input.text().strip():
            location_data = get_user_location_from_ip()
            if location_data and location_data.get("location"):
                self.location_input.setText(location_data["location"])
    
    def get_user_data(self):
        """Get all user data from form - no empty strings, only filled values"""
        # Handle "Other" selections
        camera_make = self.camera_make_input.currentText()
        if camera_make:
            camera_make = camera_make.strip()
        else:
            camera_make = ""
        
        if camera_make == "Other":
            camera_make = self.camera_make_other_input.text().strip()
        
        experience = self.experience_input.currentText()
        if experience:
            experience = experience.strip()
        else:
            experience = ""
        
        if experience == "Other":
            experience = self.experience_other_input.text().strip()
        
        # Get all values and filter out empty strings
        data = {
            "email": self.email_input.text().strip(),
            "password": self.password_input.text(),
            "full_name": self.full_name_input.text().strip(),
            "photographer_name": self.photographer_name_input.text().strip(),
            "camera_make": camera_make,
            "camera_model": self.camera_model_input.text().strip(),
        }
        
        # Optional fields - only include if not empty
        location = self.location_input.text().strip()
        if location:
            data["location"] = location
        
        lens_info = self.lens_input.text().strip()
        if lens_info:
            data["lens_info"] = lens_info
        
        if experience:
            data["photography_experience"] = experience
        
        website = self.website_input.text().strip()
        if website:
            data["website"] = website
        
        bio = self.bio_input.toPlainText().strip()
        if bio:
            data["bio"] = bio
        
        return data


# ============================================
# PROFESSIONAL LOGIN DIALOG
# ============================================

class ProfessionalLoginDialog(QDialog):
    """Modern professional login dialog with beautiful design"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Sign In - Sky Gallery")
        self.setFixedSize(760, 860)
        self.setModal(True)
        
        # Center window on screen
        if parent:
            parent_geometry = parent.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - 760) // 2
            y = parent_geometry.y() + (parent_geometry.height() - 860) // 2
            self.move(x, y)
        else:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - 760) // 2
            y = (screen.height() - 860) // 2
            self.move(x, y)
        
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #0f172a, stop:0.5 #1e293b, stop:1 #0f172a);
            }
            QLabel {
                color: #f1f5f9;
                background: transparent;
            }
            QLineEdit {
                background: #1e293b;
                border: 2px solid #475569;
                border-radius: 12px;
                padding: 18px 22px;
                font-size: 18px;
                color: #ffffff;
                min-height: 64px;
                max-height: 64px;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
                background: #1e293b;
                outline: none;
            }
            QLineEdit::placeholder {
                color: #64748b;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 18px 32px;
                font-size: 19px;
                font-weight: 600;
                min-height: 66px;
                max-height: 66px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1d4ed8, stop:1 #1e40af);
            }
            QPushButton#secondary {
                background: transparent;
                color: #60a5fa;
                border: 2px solid #3b82f6;
                min-height: 62px;
                max-height: 62px;
                font-weight: 500;
            }
            QPushButton#secondary:hover {
                background: rgba(59, 130, 246, 0.1);
                border-color: #60a5fa;
            }
            QCheckBox {
                color: #cbd5e1;
                font-size: 16px;
                background: transparent;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 24px;
                height: 24px;
                border-radius: 4px;
                border: 2px solid #475569;
                background: #1e293b;
            }
            QCheckBox::indicator:checked {
                background: #3b82f6;
                border-color: #3b82f6;
            }
            QFrame#loginCard {
                background: rgba(30, 41, 59, 0.95);
                border-radius: 24px;
                border: 1px solid rgba(71, 85, 105, 0.5);
            }
        """)
        
        # Main layout with gradient background effect
        root_layout = QVBoxLayout()
        root_layout.setSpacing(0)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Add stretch for vertical centering
        root_layout.addStretch()
        
        # Main card container
        card = QFrame()
        card.setObjectName("loginCard")
        card.setFixedWidth(600)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(30)
        card_layout.setContentsMargins(60, 60, 60, 60)
        
        # Logo/Title section with more spacing
        header_layout = QVBoxLayout()
        header_layout.setSpacing(8)
        header_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Large icon/emoji
        icon_label = QLabel("✈️")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setFont(QFont("SF Pro Display", 60))
        icon_label.setStyleSheet("color: #ffffff; margin: 0px; padding: 0px;")
        header_layout.addWidget(icon_label)
        
        title = QLabel("Sky Gallery")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 38, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin: 0px; padding: 0px; letter-spacing: -0.5px;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Professional Aircraft Photography Platform")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("SF Pro Text", 17))
        subtitle.setStyleSheet("color: #94a3b8; margin: 0px; padding: 0px;")
        header_layout.addWidget(subtitle)
        
        card_layout.addLayout(header_layout)
        card_layout.addSpacing(8)
        
        # Divider line
        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("background: #334155; max-height: 1px; margin: 0px;")
        card_layout.addWidget(divider)
        card_layout.addSpacing(24)
        
        # Form section
        form_layout = QFormLayout()
        form_layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapAllRows)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setFormAlignment(Qt.AlignmentFlag.AlignLeft)
        form_layout.setVerticalSpacing(16)
        form_layout.setContentsMargins(0, 0, 0, 0)
        
        # Email field
        email_label = QLabel("Email Address")
        email_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        email_label.setFont(QFont("SF Pro Text", 16, QFont.Weight.Medium))
        email_label.setStyleSheet("color: #e2e8f0; margin: 0px; padding: 0px;")
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Enter your email address")
        self.email_input.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        form_layout.addRow(email_label, self.email_input)
        
        # Password field
        password_label = QLabel("Password")
        password_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        password_label.setFont(QFont("SF Pro Text", 16, QFont.Weight.Medium))
        password_label.setStyleSheet("color: #e2e8f0; margin: 0px; padding: 0px;")
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setAlignment(Qt.AlignmentFlag.AlignLeft)
        
        form_layout.addRow(password_label, self.password_input)
        card_layout.addLayout(form_layout)
        
        # Remember me row
        remember_row = QHBoxLayout()
        remember_row.setContentsMargins(0, 6, 0, 0)
        
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setStyleSheet("color: #cbd5e1;")
        remember_row.addWidget(self.remember_check)
        remember_row.addStretch()
        
        remembered = load_remembered_session()
        if remembered and remembered.get("remember"):
            email = remembered.get("email", "")
            if email:
                self.email_input.setText(email)
            self.remember_check.setChecked(True)
        
        card_layout.addLayout(remember_row)
        
        card_layout.addSpacing(8)
        
        # Buttons section
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(12)
        btn_layout.setContentsMargins(0, 0, 0, 0)
        
        # Primary sign in button
        login_btn = QPushButton("Sign In")
        login_btn.clicked.connect(self.validate_and_accept)
        login_btn.setDefault(True)
        login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_layout.addWidget(login_btn)
        
        # Divider with "or" text
        or_layout = QHBoxLayout()
        or_layout.setContentsMargins(0, 8, 0, 8)
        
        line1 = QFrame()
        line1.setFrameShape(QFrame.Shape.HLine)
        line1.setStyleSheet("background: #334155; max-height: 1px;")
        or_layout.addWidget(line1)
        
        or_label = QLabel("or")
        or_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        or_label.setFont(QFont("SF Pro Text", 12))
        or_label.setStyleSheet("color: #64748b; padding: 0px 12px;")
        or_layout.addWidget(or_label)
        
        line2 = QFrame()
        line2.setFrameShape(QFrame.Shape.HLine)
        line2.setStyleSheet("background: #334155; max-height: 1px;")
        or_layout.addWidget(line2)
        
        btn_layout.addLayout(or_layout)
        
        # Secondary sign up button
        signup_btn = QPushButton("Create New Account")
        signup_btn.setObjectName("secondary")
        signup_btn.clicked.connect(self.show_signup)
        signup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_layout.addWidget(signup_btn)

        card_layout.addLayout(btn_layout)
        
        # Footer text
        footer = QLabel("By signing in, you agree to our Terms of Service and Privacy Policy")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setFont(QFont("SF Pro Text", 11))
        footer.setStyleSheet("color: #64748b; margin: 16px 0px 0px 0px; padding: 0px;")
        footer.setWordWrap(True)
        card_layout.addWidget(footer)
        
        # Add card to root layout
        root_layout.addWidget(card, 0, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignVCenter)
        root_layout.addStretch()
        
        self.setLayout(root_layout)
        self.signup_dialog = None
    
    def validate_and_accept(self):
        """Validate login credentials before accepting"""
        try:
            email = self.email_input.text().strip()
            password = self.password_input.text()
            
            if not email:
                QMessageBox.warning(self, "Validation Error", "Please enter your email address")
                self.email_input.setFocus()
                return
            
            if "@" not in email or "." not in email.split("@")[-1]:
                QMessageBox.warning(self, "Validation Error", "Please enter a valid email address")
                self.email_input.setFocus()
                return
            
            if not password:
                QMessageBox.warning(self, "Validation Error", "Please enter your password")
                self.password_input.setFocus()
                return
            
            # All validations passed
            self.accept()
        except Exception as e:
            logger.error(f"Error in login validation: {e}")
            QMessageBox.critical(self, "Error", f"An error occurred: {str(e)}")
    
    def show_signup(self):
        """Show signup dialog"""
        try:
            # Get supabase service from parent if available
            supabase_service = None
            if self.parent() and hasattr(self.parent(), 'supabase_service'):
                supabase_service = self.parent().supabase_service
            
            if not self.signup_dialog:
                self.signup_dialog = ProfessionalSignupDialog(self, supabase_service=supabase_service)
            
            if self.signup_dialog.exec():
                # Auto-login after signup
                try:
                    if hasattr(self.signup_dialog, 'email_input') and self.signup_dialog.email_input:
                        self.email_input.setText(self.signup_dialog.email_input.text())
                    self.accept()
                except Exception as e:
                    logger.error(f"Error after signup: {e}")
                    # Still accept the dialog even if we can't set the email
                    self.accept()
        except Exception as e:
            logger.error(f"Error showing signup dialog: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open signup dialog: {str(e)}")
    
    def get_credentials(self):
        """Get login credentials"""
        return self.email_input.text(), self.password_input.text()

    def get_remember_me(self) -> bool:
        return self.remember_check.isChecked()


# ============================================
# ACCOUNT MANAGEMENT DIALOGS
# ============================================

class AccountSettingsDialog(QDialog):
    """Account settings dialog for editing profile"""
    def __init__(self, supabase_service=None, parent=None):
        super().__init__(parent)
        self.supabase_service = supabase_service
        self.setWindowTitle("Account Settings - Sky Gallery")
        self.setFixedSize(700, 800)
        self.setModal(True)
        
        # Center window
        if parent:
            parent_geometry = parent.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - 700) // 2
            y = parent_geometry.y() + (parent_geometry.height() - 800) // 2
            self.move(x, y)
        else:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - 700) // 2
            y = (screen.height() - 800) // 2
            self.move(x, y)
        
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e293b, stop:1 #0f172a);
            }
            QLabel {
                color: #e5e7eb;
                font-size: 12px;
                font-weight: 500;
                text-align: center;
                background: transparent;
            }
            QLineEdit, QTextEdit, QComboBox {
                background: #020617;
                border: 2px solid #334155;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 13px;
                color: #f9fafb;
                min-height: 38px;
                text-align: center;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
            }
            QComboBox::drop-down {
                border: none;
                background: transparent;
            }
            QComboBox QAbstractItemView {
                background: #020617;
                border: 2px solid #334155;
                color: #f9fafb;
                selection-background-color: #3b82f6;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 600;
                min-height: 40px;
                text-align: center;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
            QPushButton#secondary {
                background: transparent;
                color: #94a3b8;
                border: 2px solid #334155;
            }
            QPushButton#secondary:hover {
                background: #1e293b;
                border-color: #475569;
            }
            QGroupBox {
                border: 2px solid #334155;
                border-radius: 8px;
                margin-top: 12px;
                padding-top: 12px;
                font-size: 13px;
                font-weight: 600;
                color: #e2e8f0;
                background: transparent;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                subcontrol-position: top center;
                padding: 0 8px;
                color: #e2e8f0;
                font-weight: 600;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Account Settings")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(title)
        
        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        form_layout.setSpacing(12)
        form_layout.setContentsMargins(20, 20, 20, 20)
        
        # Load current user data
        user = SESSION.current_user if SESSION.current_user else {}
        
        # Personal Information
        personal_group = QGroupBox("👤 Personal Information")
        personal_layout = QVBoxLayout()
        personal_layout.setSpacing(10)
        personal_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        full_name_label = QLabel("Full Name:")
        full_name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(full_name_label)
        self.full_name_input = QLineEdit()
        self.full_name_input.setText(user.get('full_name', ''))
        self.full_name_input.setPlaceholderText("Your full name")
        self.full_name_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(self.full_name_input)
        
        photographer_label = QLabel("Photographer Name:")
        photographer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(photographer_label)
        self.photographer_name_input = QLineEdit()
        self.photographer_name_input.setText(user.get('photographer_name', ''))
        self.photographer_name_input.setPlaceholderText("Name displayed on photos")
        self.photographer_name_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(self.photographer_name_input)
        
        location_label = QLabel("Location:")
        location_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(location_label)
        self.location_input = QLineEdit()
        self.location_input.setText(user.get('location', ''))
        self.location_input.setPlaceholderText("City, Country")
        self.location_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        personal_layout.addWidget(self.location_input)
        
        personal_group.setLayout(personal_layout)
        form_layout.addWidget(personal_group)
        
        # Equipment Information
        equipment_group = QGroupBox("📷 Photography Equipment")
        equipment_layout = QVBoxLayout()
        equipment_layout.setSpacing(10)
        equipment_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        camera_make_label = QLabel("Camera Make:")
        camera_make_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(camera_make_label)
        self.camera_make_input = QComboBox()
        self.camera_make_input.setEditable(True)
        self.camera_make_input.addItems(["Canon", "Nikon", "Sony", "Fujifilm", "Panasonic", "Olympus", "Other"])
        if user.get('camera_make'):
            index = self.camera_make_input.findText(user.get('camera_make'))
            if index >= 0:
                self.camera_make_input.setCurrentIndex(index)
            else:
                self.camera_make_input.setEditText(user.get('camera_make'))
        equipment_layout.addWidget(self.camera_make_input)
        
        camera_model_label = QLabel("Camera Model:")
        camera_model_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(camera_model_label)
        self.camera_model_input = QLineEdit()
        self.camera_model_input.setText(user.get('camera_model', ''))
        self.camera_model_input.setPlaceholderText("e.g., EOS R5, D850")
        self.camera_model_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(self.camera_model_input)
        
        lens_label = QLabel("Lens Information:")
        lens_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(lens_label)
        self.lens_input = QLineEdit()
        self.lens_input.setText(user.get('lens_info', ''))
        self.lens_input.setPlaceholderText("e.g., 70-200mm f/2.8")
        self.lens_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(self.lens_input)
        
        experience_label = QLabel("Experience Level:")
        experience_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        equipment_layout.addWidget(experience_label)
        self.experience_input = QComboBox()
        self.experience_input.setEditable(True)
        self.experience_input.addItems(["", "Beginner", "Intermediate", "Advanced", "Professional", "Other"])
        if user.get('photography_experience'):
            index = self.experience_input.findText(user.get('photography_experience'))
            if index >= 0:
                self.experience_input.setCurrentIndex(index)
            else:
                self.experience_input.setEditText(user.get('photography_experience'))
        equipment_layout.addWidget(self.experience_input)
        
        equipment_group.setLayout(equipment_layout)
        form_layout.addWidget(equipment_group)
        
        # Additional Information
        additional_group = QGroupBox("ℹ️ Additional Information")
        additional_layout = QVBoxLayout()
        additional_layout.setSpacing(10)
        additional_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        website_label = QLabel("Website/Portfolio:")
        website_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        additional_layout.addWidget(website_label)
        self.website_input = QLineEdit()
        self.website_input.setText(user.get('website', ''))
        self.website_input.setPlaceholderText("https://yourwebsite.com")
        self.website_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        additional_layout.addWidget(self.website_input)
        
        bio_label = QLabel("Bio:")
        bio_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        additional_layout.addWidget(bio_label)
        self.bio_input = QTextEdit()
        self.bio_input.setText(user.get('bio', ''))
        self.bio_input.setPlaceholderText("Tell us about yourself...")
        self.bio_input.setMaximumHeight(80)
        additional_layout.addWidget(self.bio_input)
        
        additional_group.setLayout(additional_layout)
        form_layout.addWidget(additional_group)
        
        # Account Statistics
        stats_group = QGroupBox("📊 Account Statistics")
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(8)
        stats_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        stats_text = f"""
        Photos Uploaded: {user.get('photos_uploaded', 0)}
        Photos Accepted: {user.get('photos_accepted', 0)}
        Total Views: {user.get('total_views', 0)}
        Account Created: {user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A'}
        Last Login: {user.get('last_login', 'N/A')[:19] if user.get('last_login') else 'N/A'}
        """
        stats_label = QLabel(stats_text.strip())
        stats_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        stats_label.setStyleSheet("color: #94a3b8; font-size: 13px;")
        stats_layout.addWidget(stats_label)
        
        stats_group.setLayout(stats_layout)
        form_layout.addWidget(stats_group)
        
        form_layout.addStretch()
        scroll.setWidget(form_widget)
        layout.addWidget(scroll)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        change_password_btn = QPushButton("Change Password")
        change_password_btn.setObjectName("secondary")
        change_password_btn.clicked.connect(self.show_change_password)
        btn_layout.addWidget(change_password_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        save_btn = QPushButton("Save Changes")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self.save_changes)
        btn_layout.addWidget(save_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def show_change_password(self):
        """Show password change dialog"""
        dialog = PasswordChangeDialog(self.supabase_service, self)
        dialog.exec()
    
    def save_changes(self):
        """Save account changes to database"""
        if not self.supabase_service or not SESSION.current_user:
            QMessageBox.critical(self, "Error", "Cannot save: Database connection not available.")
            return
        
        if not SESSION.current_user:
            QMessageBox.critical(self, "Error", "Cannot save: User session invalid.")
            return
        
        user_id = SESSION.current_user.get('id')
        if not user_id:
            QMessageBox.critical(self, "Error", "Cannot save: User session invalid.")
            return
        
        # Collect updated data
        update_data = {
            'full_name': self.full_name_input.text().strip() or None,
            'photographer_name': self.photographer_name_input.text().strip(),
            'location': self.location_input.text().strip() or None,
            'camera_make': self.camera_make_input.currentText().strip() or None,
            'camera_model': self.camera_model_input.text().strip() or None,
            'lens_info': self.lens_input.text().strip() or None,
            'photography_experience': self.experience_input.currentText().strip() or None,
            'website': self.website_input.text().strip() or None,
            'bio': self.bio_input.toPlainText().strip() or None,
        }
        
        # Validate photographer name (required)
        if not update_data['photographer_name']:
            QMessageBox.warning(self, "Validation Error", "Photographer name is required.")
            self.photographer_name_input.setFocus()
            return
        
        # Update in database
        success = self.supabase_service.update_user(user_id, update_data)
        
        if success:
            # Refresh session data
            if SESSION.current_user:
                updated_user = self.supabase_service.get_user_by_email(SESSION.current_user.get('email'))
                if updated_user:
                    SESSION.current_user = updated_user
            
            QMessageBox.information(self, "Success", "Account settings saved successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to save changes. Please try again.")


class PasswordChangeDialog(QDialog):
    """Password change dialog"""
    def __init__(self, supabase_service=None, parent=None):
        super().__init__(parent)
        self.supabase_service = supabase_service
        self.setWindowTitle("Change Password - Sky Gallery")
        self.setFixedSize(500, 450)
        self.setModal(True)
        
        # Center window
        if parent:
            parent_geometry = parent.geometry()
            x = parent_geometry.x() + (parent_geometry.width() - 500) // 2
            y = parent_geometry.y() + (parent_geometry.height() - 450) // 2
            self.move(x, y)
        else:
            from PyQt6.QtWidgets import QApplication
            screen = QApplication.primaryScreen().geometry()
            x = (screen.width() - 500) // 2
            y = (screen.height() - 450) // 2
            self.move(x, y)
        
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e293b, stop:1 #0f172a);
            }
            QLabel {
                color: #e5e7eb;
                font-size: 12px;
                font-weight: 500;
                text-align: center;
                background: transparent;
            }
            QLineEdit {
                background: #020617;
                border: 2px solid #334155;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 13px;
                color: #f9fafb;
                min-height: 38px;
                text-align: center;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: 600;
                min-height: 40px;
                text-align: center;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
            QPushButton#secondary {
                background: transparent;
                color: #94a3b8;
                border: 2px solid #334155;
            }
            QPushButton#secondary:hover {
                background: #1e293b;
                border-color: #475569;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Title
        title = QLabel("Change Password")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(title)
        
        subtitle = QLabel("Update your account password")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("SF Pro Text", 12))
        subtitle.setStyleSheet("color: #94a3b8; margin-bottom: 24px;")
        layout.addWidget(subtitle)
        
        # Form
        form_layout = QVBoxLayout()
        form_layout.setSpacing(14)
        form_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Current password
        current_label = QLabel("Current Password:")
        current_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(current_label)
        self.current_password_input = QLineEdit()
        self.current_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.current_password_input.setPlaceholderText("Enter current password")
        self.current_password_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(self.current_password_input)
        
        # New password
        new_label = QLabel("New Password:")
        new_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(new_label)
        self.new_password_input = QLineEdit()
        self.new_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_password_input.setPlaceholderText("Minimum 8 characters")
        self.new_password_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(self.new_password_input)
        
        # Confirm password
        confirm_label = QLabel("Confirm New Password:")
        confirm_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(confirm_label)
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_input.setPlaceholderText("Confirm new password")
        self.confirm_password_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        form_layout.addWidget(self.confirm_password_input)
        
        layout.addLayout(form_layout)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        change_btn = QPushButton("Change Password")
        change_btn.setDefault(True)
        change_btn.clicked.connect(self.change_password)
        btn_layout.addWidget(change_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def change_password(self):
        """Change user password"""
        if not self.supabase_service or not SESSION.current_user:
            QMessageBox.critical(self, "Error", "Cannot change password: Database connection not available.")
            return
        
        current_password = self.current_password_input.text()
        new_password = self.new_password_input.text()
        confirm_password = self.confirm_password_input.text()
        
        # Validation
        if not current_password:
            QMessageBox.warning(self, "Validation Error", "Please enter your current password.")
            self.current_password_input.setFocus()
            return
        
        if len(new_password) < 8:
            QMessageBox.warning(self, "Validation Error", "New password must be at least 8 characters.")
            self.new_password_input.setFocus()
            return
        
        if new_password != confirm_password:
            QMessageBox.warning(self, "Validation Error", "New passwords do not match.")
            self.confirm_password_input.setFocus()
            return
        
        if not SESSION.current_user:
            QMessageBox.critical(self, "Error", "User session invalid.")
            return
        
        # Verify current password
        user = self.supabase_service.get_user_by_email(SESSION.current_user.get('email'))
        if not user:
            QMessageBox.critical(self, "Error", "User not found.")
            return
        
        if not self.supabase_service.verify_password(user.get('password_hash'), current_password):
            QMessageBox.warning(self, "Validation Error", "Current password is incorrect.")
            self.current_password_input.clear()
            self.current_password_input.setFocus()
            return
        
        # Update password
        user_id = SESSION.current_user.get('id')
        success = self.supabase_service.update_user(user_id, {'password': new_password})
        
        if success:
            QMessageBox.information(self, "Success", "Password changed successfully!")
            self.accept()
        else:
            QMessageBox.critical(self, "Error", "Failed to change password. Please try again.")


# ============================================
# GALLERY PREVIEW WIDGET
# ============================================

class GalleryPreviewWidget(QWidget):
    """Gallery preview widget for main screen"""
    def __init__(self, supabase_service=None, parent=None):
        super().__init__(parent)
        self.supabase_service = supabase_service
        self._preview_attempts = 0
        self.setup_ui()
        self.load_preview_photos()
    
    def setup_ui(self):
        """Setup gallery preview UI"""
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        
        # Title
        title = QLabel("Featured Gallery")
        title.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        title.setObjectName("galleryTitle")
        title.setStyleSheet("margin-bottom: 8px;")
        layout.addWidget(title)
        
        # Photo grid
        self.grid = QGridLayout()
        self.grid.setSpacing(12)
        
        grid_widget = QWidget()
        grid_widget.setLayout(self.grid)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(grid_widget)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)
        
        layout.addWidget(scroll)
        self.setLayout(layout)
    
    def _clear_grid(self):
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item and item.widget():
                item.widget().deleteLater()

    def load_preview_photos(self):
        """Load preview photos from Supabase"""
        self._clear_grid()
        if not self.supabase_service:
            # Show placeholder
            placeholder = QLabel("Connect to view gallery")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setObjectName("galleryPlaceholder")
            placeholder.setStyleSheet("font-size: 16px; padding: 40px;")
            self.grid.addWidget(placeholder, 0, 0)
            if self._preview_attempts < 3:
                self._preview_attempts += 1
                QTimer.singleShot(1500, self.load_preview_photos)
            return
        
        try:
            photos = self.supabase_service.get_accepted_photos()
            if not photos:
                photos = []
            # Show first 6 photos
            for i, photo in enumerate(photos[:8]):
                if photo:
                    self.add_photo_preview(photo, i // 4, i % 4)
        except Exception as e:
            placeholder = QLabel(f"Error loading gallery: {str(e)}")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setObjectName("galleryError")
            placeholder.setStyleSheet("font-size: 14px; padding: 40px;")
            self.grid.addWidget(placeholder, 0, 0)
    
    def add_photo_preview(self, photo, row, col):
        """Add a photo preview to grid"""
        try:
            if not photo or not isinstance(photo, dict):
                return
            
            from urllib.request import urlopen
            from PyQt6.QtGui import QImage
            
            # Check if URL exists
            photo_url = photo.get('url')
            if not photo_url:
                return
            
            # Load image
            image_data = urlopen(photo_url).read()
            qimage = QImage.fromData(image_data)
            pixmap = QPixmap.fromImage(qimage)
            
            if not pixmap.isNull():
                # Create photo card
                card = QFrame()
                card.setObjectName("galleryCard")
                card.setStyleSheet("""
                    QFrame {
                        border-radius: 10px;
                        border: 1px solid #334155;
                    }
                """)
                card.setFixedSize(140, 140)
                
                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(0, 0, 0, 0)
                card_layout.setSpacing(0)
                
                # Photo
                photo_label = QLabel()
                scaled = pixmap.scaled(
                    QSize(140, 110),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label.setPixmap(scaled)
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                photo_label.setStyleSheet("border-radius: 10px 10px 0 0;")
                card_layout.addWidget(photo_label)
                
                # Info
                info = QLabel(f"{photo.get('airport', 'N/A')} | {photo.get('registration', 'N/A')}")
                info.setAlignment(Qt.AlignmentFlag.AlignCenter)
                info.setObjectName("galleryInfo")
                info.setStyleSheet("""
                    font-size: 12px;
                    padding: 8px;
                    border-radius: 0 0 10px 10px;
                """)
                card_layout.addWidget(info)
                
                self.grid.addWidget(card, row, col)
                
                def open_full():
                    self._open_photo_dialog(photo)
                card.mouseDoubleClickEvent = lambda event: open_full()
        except Exception as e:
            logger.error(f"Error loading photo preview: {e}")

    def _open_photo_dialog(self, photo: Dict):
        """Open full-size preview on double click."""
        try:
            dialog = QDialog(self)
            dialog.setWindowTitle("Photo Preview")
            dialog.setMinimumSize(900, 700)
            
            layout = QVBoxLayout(dialog)
            
            img_label = QLabel()
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(img_label)
            
            info = QLabel(
                f"Airport: {photo.get('airport', 'N/A')}  |  "
                f"Model: {photo.get('aircraft_model', 'N/A')}  |  "
                f"Registration: {photo.get('registration', 'N/A')}"
            )
            info.setAlignment(Qt.AlignmentFlag.AlignCenter)
            info.setObjectName("galleryDialogInfo")
            layout.addWidget(info)
            
            photo_url = photo.get("url")
            if photo_url:
                from urllib.request import urlopen
                from PyQt6.QtGui import QImage
                image_data = urlopen(photo_url).read()
                qimage = QImage.fromData(image_data)
                pixmap = QPixmap.fromImage(qimage)
                if not pixmap.isNull():
                    screen = QApplication.primaryScreen()
                    size = screen.availableGeometry().size() if screen else QSize(1200, 800)
                    img_label.setPixmap(
                        pixmap.scaled(size * 0.8, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
                    )
            
            dialog.exec()
        except Exception as e:
            logger.error(f"Error opening preview dialog: {e}")


# ============================================
# ULTIMATE MAIN APPLICATION
# ============================================

class UltimateSkyGalleryApp(QMainWindow):
    """Ultimate professional Sky Gallery application"""
    def __init__(self):
        super().__init__()
        try:
            # Window title will be updated after login with nickname
            self.setWindowTitle("Sky Gallery - Professional Aircraft Photography")
            
            # Get screen geometry to ensure window is on screen
            screen = QApplication.primaryScreen().geometry()
            window_width = 1600
            window_height = 1000
            x = max(50, (screen.width() - window_width) // 2)
            y = max(50, (screen.height() - window_height) // 2)
            self.setGeometry(x, y, window_width, window_height)
            
            # Initialize Supabase first (non-blocking)
            self.supabase_service = None
            self._connect_worker = None
            self._connect_dialog = None
            self.gallery_window = None
            self.screener_window = None
            
            # Initialize theme (default to dark) - MUST be before _setup_ui()
            self.current_theme = "dark"
            
            # CRITICAL: Show UI FIRST, everything else later!
            # SHOW WINDOW IMMEDIATELY - NO BLOCKING!
            self.show()
            self.raise_()
            self.activateWindow()
            QApplication.processEvents()  # Force UI update
            
            # Setup UI immediately
            self._setup_ui()
            
            # Try direct connection first (fast path)
            self._connect_to_supabase()
            
            # Also start background connection as backup
            QTimer.singleShot(50, self._start_background_connection)  # Supabase after 50ms
            QTimer.singleShot(100, self._try_background_login)  # Login after 100ms
            
            # Update theme and other stuff later
            QTimer.singleShot(200, self._update_theme_and_title)
            QTimer.singleShot(1000, self._update_user_location_from_ip)
            QTimer.singleShot(600, self._show_beta_notice)
        except Exception as e:
            logger.critical(f"Fatal error in __init__: {e}", exc_info=True)
            try:
                QMessageBox.critical(
                    None, "Fatal Error",
                    f"Application failed to initialize:\n\n{str(e)}\n\n"
                    "Please check error.log for details."
                )
            except:
                pass
            raise
    
    def _update_window_title(self):
        """Update window title with user nickname"""
        if SESSION.current_user:
            nickname = SESSION.current_user.get('photographer_name') or SESSION.current_user.get('email', '').split('@')[0]
            self.setWindowTitle(f"Sky Gallery - {nickname}")
        else:
            self.setWindowTitle("Sky Gallery - Professional Aircraft Photography")
    
    def _update_user_location_from_ip(self):
        """Update user location from IP detection"""
        if not SESSION.is_logged_in or not self.supabase_service:
            return
        
        try:
            location_data = get_user_location_from_ip()
            if location_data and SESSION.current_user:
                user_id = SESSION.current_user.get('id')
                if not user_id:
                    # Try to get user ID from email
                    email = SESSION.current_user.get('email')
                    if email:
                        user = self.supabase_service.get_user_by_email(email)
                        if user:
                            user_id = user.get('id')
                
                if user_id and location_data.get('location'):
                    # Update user location in database
                    update_data = {
                        "detected_ip": location_data.get('ip', ''),
                        "detected_location": location_data.get('location', ''),
                        "city": location_data.get('city', ''),
                        "country": location_data.get('country', '')
                    }
                    self.supabase_service.update_user(user_id, update_data)
                    
                    # Update session
                    SESSION.current_user.update(update_data)
                    logger.info(f"Updated user location: {location_data.get('location')}")
        except Exception as e:
            logger.warning(f"Could not update user location: {e}")

    def _show_beta_notice(self):
        """Show beta notice on startup"""
        QMessageBox.information(
            self,
            "Beta Notice",
            "This app is beta right now\n"
            "We will try to fix all of the problems on the next release\n\n"
            "💬 Join our Discord: https://discord.gg/YTzNw9c4Bf"
        )

    def _try_auto_login(self) -> bool:
        """Attempt auto-login using remembered session token."""
        if not self.supabase_service:
            return False
        remembered = load_remembered_session()
        if not remembered or not remembered.get("remember"):
            return False
        
        session_token = remembered.get("session_token")
        device_id = remembered.get("device_id")
        if not session_token or not device_id:
            return False
        
        try:
            ip_data = get_user_location_from_ip()
            current_ip = ip_data.get("ip") if ip_data else None
            user = self.supabase_service.get_user_by_session(session_token, device_id, current_ip)
            if not user:
                return False
            
            SESSION.current_user = user
            SESSION.is_logged_in = True
            if not SESSION.current_user.get("photographer_name"):
                email = user.get("email", "")
                SESSION.current_user["photographer_name"] = email.split("@")[0] if email else "User"
            logger.info("Auto-login successful via remember-me session.")
            return True
        except Exception as e:
            logger.error(f"Auto-login failed: {e}")
            return False

    def _handle_remember_me(self, login_dialog: ProfessionalLoginDialog, email: str) -> None:
        """Create or clear remember-me session after login."""
        remember = login_dialog.get_remember_me()
        if not self.supabase_service or not SESSION.current_user:
            return
        
        if remember:
            device_id = get_or_create_device_id()
            session_token = uuid.uuid4().hex
            expires_at = (datetime.now().astimezone() + timedelta(days=REMEMBER_DAYS)).isoformat()
            ip_data = get_user_location_from_ip()
            last_ip = ip_data.get("ip") if ip_data else None
            user_agent = f"SkyGallery/{QApplication.applicationVersion()} ({sys.platform})"
            
            user_id = SESSION.current_user.get("id")
            if user_id and self.supabase_service.create_or_refresh_session(
                user_id=user_id,
                device_id=device_id,
                session_token=session_token,
                expires_at=expires_at,
                last_ip=last_ip,
                user_agent=user_agent,
                remembered=True
            ):
                save_remembered_session({
                    "remember": True,
                    "email": email,
                    "device_id": device_id,
                    "session_token": session_token,
                    "expires_at": expires_at
                })
        else:
            remembered = load_remembered_session()
            if remembered and remembered.get("session_token") and remembered.get("device_id"):
                self.supabase_service.revoke_session(
                    remembered["session_token"], remembered["device_id"]
                )
            clear_remembered_session()

    def _start_background_connection(self):
        """Start Supabase connection in background - completely optional, non-blocking"""
        if not USE_SUPABASE or not SUPABASE_AVAILABLE or not SUPABASE_URL or not SUPABASE_KEY:
            return
        
        # Start connection in background - don't wait, don't block, don't care if it fails
        try:
            self._connect_worker = SupabaseConnectWorker(SUPABASE_URL, SUPABASE_KEY)
            self._connect_worker.connected.connect(self._on_supabase_connected)
            self._connect_worker.failed.connect(self._on_supabase_failed)
            self._connect_worker.start()
        except Exception as e:
            logger.warning(f"Could not start Supabase connection: {e}")
            # Ignore - app works fine without it

    def _on_supabase_connected(self, service):
        """Called when Supabase connection succeeds - update service and UI"""
        logger.info("Supabase connected successfully")
        self.supabase_service = service
        # Update UI to show connected status
        QTimer.singleShot(100, self._update_connection_status)

    def _on_supabase_failed(self, error: str):
        """Called when Supabase connection fails - update UI"""
        logger.info(f"Supabase connection failed: {error} - continuing in offline mode")
        self.supabase_service = None
        # Update UI to show disconnected status
        QTimer.singleShot(100, self._update_connection_status)

    def _try_background_login(self):
        """Try login in background - non-blocking"""
        try:
            if SESSION.is_logged_in:
                return
            
            # Try auto-login first (non-blocking)
            auto_login_success = False
            try:
                auto_login_success = self._try_auto_login()
            except Exception as e:
                logger.warning(f"Auto-login failed: {e}")
            
            if not auto_login_success:
                # Show login dialog - but don't block
                QTimer.singleShot(200, lambda: self._show_login_non_blocking())
        except Exception as e:
            logger.error(f"Error in background login: {e}")
    
    def _show_login_non_blocking(self):
        """Show login dialog non-blocking"""
        try:
            if SESSION.is_logged_in:
                return
            self._show_login()
        except Exception as e:
            logger.error(f"Error showing login: {e}")
    
    def _update_theme_and_title(self):
        """Update theme and title after login"""
        try:
            theme = (SESSION.current_user.get("theme") if SESSION.current_user else "dark") or "dark"
            self.current_theme = theme if theme in {"dark", "light"} else "dark"
            self._update_window_title()
        except Exception as e:
            logger.warning(f"Error updating theme: {e}")
    
    def _show_internet_warning(self):
        """Show internet warning dialog"""
        dialog = NoInternetDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            if not check_internet_connection():
                QMessageBox.critical(
                    self, "No Internet", 
                    "Sky Gallery requires internet connection.\n\nApplication will now exit."
                )
                QApplication.quit()
    
    def _show_login(self):
        """Show login dialog - REQUIRED"""
        try:
            max_retries = 3
            retry_count = 0
            
            while retry_count < max_retries:
                try:
                    login_dialog = ProfessionalLoginDialog(self)
                    # Make sure dialog is visible and on top
                    login_dialog.setWindowFlags(
                        login_dialog.windowFlags() | Qt.WindowType.WindowStaysOnTopHint
                    )
                    login_dialog.show()
                    login_dialog.raise_()
                    login_dialog.activateWindow()
                    QApplication.processEvents()
                    
                    if login_dialog.exec():
                        email, password = login_dialog.get_credentials()
                        if email and password:
                            if SESSION.login(email, password, self.supabase_service):
                                self._handle_remember_me(login_dialog, email)
                                return
                        retry_count += 1
                        if retry_count < max_retries:
                            QMessageBox.warning(self, "Login Failed", 
                                f"Invalid credentials. Please try again.\n({retry_count}/{max_retries} attempts)")
                        else:
                            QMessageBox.critical(self, "Login Failed", 
                                "Maximum login attempts reached.\n\nPlease restart the application.")
                            return  # Don't quit, let caller handle
                    else:
                        # User cancelled
                        return  # Don't quit, let caller handle
                except Exception as e:
                    logger.error(f"Error showing login dialog: {e}")
                    if retry_count < max_retries - 1:
                        retry_count += 1
                        continue
                    else:
                        raise
        except Exception as e:
            logger.critical(f"Fatal error in _show_login: {e}", exc_info=True)
            raise
    
    def _connect_to_supabase(self):
        """Connect to Supabase with error handling - non-blocking"""
        if not USE_SUPABASE:
            self.supabase_service = None
            return
        
        if not SUPABASE_AVAILABLE:
            self.supabase_service = None
            return
        
        if not SUPABASE_URL or not SUPABASE_KEY:
            self.supabase_service = None
            return
        
        try:
            # Try direct connection first (fast path)
            self.supabase_service = create_supabase_service(SUPABASE_URL, SUPABASE_KEY)
            if self.supabase_service:
                logger.info("Connected to Supabase")
                # Update UI immediately
                QTimer.singleShot(100, self._update_connection_status)
        except Exception as e:
            logger.error(f"Supabase connection error: {e}")
            self.supabase_service = None
            # Update UI to show disconnected
            QTimer.singleShot(100, self._update_connection_status)
    
    def _update_connection_status(self):
        """Update connection status label in sidebar"""
        if not hasattr(self, 'connection_status_label') or not self.connection_status_label:
            return
        
        if self.supabase_service:
            self.connection_status_label.setText("🟢 Cloud Connected")
            self.connection_status_label.setStyleSheet("""
                color: #10b981;
                background: #064e3b;
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 11px;
            """)
        else:
            self.connection_status_label.setText("🔴 Cloud Disconnected")
            self.connection_status_label.setStyleSheet("""
                color: #ef4444;
                background: #7f1d1d;
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 11px;
            """)

    def _apply_theme(self, theme: str):
        """Apply light/dark theme to the UI."""
        theme = theme if theme in {"dark", "light"} else "dark"
        self.current_theme = theme
        
        if theme == "light":
            style = """
                QMainWindow {
                    background: #f8fafc;
                }
                QLabel {
                    color: #0f172a;
                }
                QFrame#appSidebar {
                    background: #ffffff;
                    border-right: 1px solid #e2e8f0;
                }
                QFrame#userFrame {
                    background: #f1f5f9;
                    border-radius: 12px;
                    padding: 16px;
                    border: 1px solid #e2e8f0;
                }
                QPushButton#navButton {
                    background: #e2e8f0;
                    color: #0f172a;
                    text-align: left;
                    padding: 16px 20px;
                    border-radius: 12px;
                    font-size: 15px;
                    font-weight: 500;
                }
                QPushButton#navButton:hover {
                    background: #cbd5f5;
                    color: #0f172a;
                }
                QPushButton#logoutButton {
                    background: #ef4444;
                    color: #ffffff;
                    padding: 14px;
                    border-radius: 10px;
                    font-weight: 600;
                }
                QPushButton#logoutButton:hover {
                    background: #dc2626;
                }
                QComboBox#themeCombo {
                    background: #e2e8f0;
                    color: #0f172a;
                    border: 1px solid #cbd5e1;
                    border-radius: 8px;
                    padding: 8px 10px;
                }
                QLabel#galleryTitle {
                    color: #0f172a;
                }
                QFrame#galleryCard {
                    background: #ffffff;
                    border: 1px solid #e2e8f0;
                }
                QLabel#galleryInfo {
                    color: #0f172a;
                    background: #f1f5f9;
                }
                QLabel#galleryPlaceholder, QLabel#galleryError, QLabel#galleryDialogInfo {
                    color: #0f172a;
                }
                QMessageBox {
                    background: #ffffff;
                    color: #0f172a;
                }
                QMessageBox QLabel {
                    color: #0f172a;
                }
                QMessageBox QPushButton {
                    background: #e2e8f0;
                    color: #0f172a;
                    border: 1px solid #cbd5e1;
                    border-radius: 6px;
                    padding: 6px 12px;
                }
            """
        else:
            style = """
                QMainWindow {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                        stop:0 #0f172a, stop:1 #020617);
                }
                QLabel {
                    color: #e5e7eb;
                }
                QFrame#appSidebar {
                    background: #020617;
                    border-right: 1px solid #1f2937;
                }
                QFrame#userFrame {
                    background: #1e293b;
                    border-radius: 12px;
                    padding: 16px;
                    border: 1px solid #334155;
                }
                QPushButton#navButton {
                    background: #1e293b;
                    color: #cbd5e1;
                    text-align: left;
                    padding: 16px 20px;
                    border-radius: 12px;
                    font-size: 15px;
                    font-weight: 500;
                }
                QPushButton#navButton:hover {
                    background: #334155;
                    color: #ffffff;
                }
                QPushButton#logoutButton {
                    background: #7f1d1d;
                    color: #ffffff;
                    padding: 14px;
                    border-radius: 10px;
                    font-weight: 600;
                }
                QPushButton#logoutButton:hover {
                    background: #991b1b;
                }
                QComboBox#themeCombo {
                    background: #1e293b;
                    color: #e5e7eb;
                    border: 1px solid #334155;
                    border-radius: 8px;
                    padding: 8px 10px;
                }
                QLabel#galleryTitle {
                    color: #ffffff;
                }
                QFrame#galleryCard {
                    background: #1e293b;
                    border: 1px solid #334155;
                }
                QLabel#galleryInfo {
                    color: #cbd5e1;
                    background: #1e293b;
                }
                QLabel#galleryPlaceholder {
                    color: #94a3b8;
                }
                QLabel#galleryError {
                    color: #ef4444;
                }
                QLabel#galleryDialogInfo {
                    color: #e5e7eb;
                }
                QMessageBox {
                    background: #ffffff;
                    color: #0f172a;
                }
                QMessageBox QLabel {
                    color: #0f172a;
                }
                QMessageBox QPushButton {
                    background: #e2e8f0;
                    color: #0f172a;
                    border: 1px solid #cbd5e1;
                    border-radius: 6px;
                    padding: 6px 12px;
                }
            """
        
        app = QApplication.instance()
        if app:
            app.setStyleSheet(style)
        else:
            self.setStyleSheet(style)

    def _on_theme_changed(self, value: str):
        theme = "dark" if value.lower().startswith("dark") else "light"
        self._apply_theme(theme)
        if self.supabase_service and SESSION.current_user:
            try:
                user_id = SESSION.current_user.get("id")
                if user_id:
                    self.supabase_service.update_user(user_id, {"theme": theme})
                    SESSION.current_user["theme"] = theme
            except Exception as e:
                logger.warning(f"Failed to update theme in profile: {e}")
    
    def _setup_ui(self):
        """Setup ultimate professional UI"""
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content with gallery preview
        content = self._create_main_content()
        main_layout.addWidget(content, 1)
        
        # Hidden screener button (bottom right corner)
        self._create_screener_button()
        
        # Apply theme after UI is created
        self._apply_theme(self.current_theme)

        # === Global alert polling ===
        self._last_alert_seen_at = None
        self._alert_timer = QTimer(self)
        self._alert_timer.setInterval(30_000)  # 30 seconds
        self._alert_timer.timeout.connect(self._check_global_alerts)
        self._alert_timer.start()

        # Check once shortly after startup
        QTimer.singleShot(3_000, self._check_global_alerts)

    def _check_global_alerts(self):
        """Poll backend for active global alerts and show latest one."""
        if not self.supabase_service:
            return
        try:
            alerts = self.supabase_service.get_active_global_alerts()
            if not alerts:
                return

            latest = alerts[0]
            created_at = str(latest.get("created_at"))

            # Show only if it's new
            if self._last_alert_seen_at == created_at:
                return

            self._last_alert_seen_at = created_at

            title = latest.get("title", "Sky Gallery Alert")
            message = latest.get("message", "")
            level = (latest.get("level") or "info").lower()

            icon = QMessageBox.Icon.Information
            if level == "warning":
                icon = QMessageBox.Icon.Warning
            elif level == "critical":
                icon = QMessageBox.Icon.Critical

            QMessageBox(icon, title, message, parent=self).exec()
        except Exception as e:
            logger.error(f"Global alert check error: {e}")
        
        # Store windows
        self.screener_window = None
        self.gallery_window = None
        self.upload_dialog = None
    
    def _create_sidebar(self):
        """Create professional sidebar"""
        sidebar = QFrame()
        sidebar.setObjectName("appSidebar")
        sidebar.setFixedWidth(300)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(24, 32, 24, 24)
        layout.setSpacing(24)
        
        # Logo
        logo = QLabel("✈️ Sky Gallery")
        logo.setFont(QFont("SF Pro Display", 28, QFont.Weight.Bold))
        logo.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(logo)
        
        tagline = QLabel("LIGHT UP THE SKY")
        tagline.setFont(QFont("SF Pro Text", 12))
        tagline.setStyleSheet("color: #94a3b8; margin-bottom: 24px;")
        tagline.setWordWrap(True)
        layout.addWidget(tagline)
        
        # Connection status
        self.connection_status_label = QLabel()
        self.connection_status_label.setFont(QFont("SF Pro Text", 10, QFont.Weight.Medium))
        self.connection_status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.connection_status_label)
        # Update status after label is created
        QTimer.singleShot(100, self._update_connection_status)
        
        # User info
        if SESSION.current_user:
            user_frame = QFrame()
            user_frame.setObjectName("userFrame")
            user_layout = QVBoxLayout(user_frame)
            
            user_name_text = "User"
            user_email_text = ""
            if SESSION.current_user:
                user_name_text = SESSION.current_user.get('photographer_name', 'User')
                user_email_text = SESSION.current_user.get('email', '')
            user_name = QLabel(f"👤 {user_name_text}")
            user_name.setFont(QFont("SF Pro Text", 14, QFont.Weight.Medium))
            user_name.setStyleSheet("color: #ffffff;")
            user_layout.addWidget(user_name)
            
            user_email = QLabel(user_email_text)
            user_email.setFont(QFont("SF Pro Text", 12))
            user_email.setStyleSheet("color: #94a3b8;")
            user_layout.addWidget(user_email)
            
            layout.addWidget(user_frame)
        
        layout.addSpacing(16)
        
        # Navigation
        self._nav_buttons = []
        
        self.upload_btn = QPushButton("📷 Upload Photo")
        self.upload_btn.setObjectName("navButton")
        self.upload_btn.clicked.connect(self.upload_photo)
        layout.addWidget(self.upload_btn)
        self._nav_buttons.append(self.upload_btn)
        
        self.gallery_btn = QPushButton("🖼️ Browse Gallery")
        self.gallery_btn.setObjectName("navButton")
        self.gallery_btn.clicked.connect(self.show_full_gallery)
        layout.addWidget(self.gallery_btn)
        self._nav_buttons.append(self.gallery_btn)
        
        self.account_btn = QPushButton("⚙️ Account Settings")
        self.account_btn.setObjectName("navButton")
        self.account_btn.clicked.connect(self.show_account_settings)
        layout.addWidget(self.account_btn)
        self._nav_buttons.append(self.account_btn)
        
        # Theme selector
        theme_label = QLabel("Theme")
        theme_label.setFont(QFont("SF Pro Text", 12, QFont.Weight.Medium))
        layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.setObjectName("themeCombo")
        self.theme_combo.addItems(["Dark", "Light"])
        self.theme_combo.setCurrentText("Dark" if self.current_theme == "dark" else "Light")
        self.theme_combo.currentTextChanged.connect(self._on_theme_changed)
        layout.addWidget(self.theme_combo)
        
        layout.addStretch()
        
        # Logout
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setObjectName("logoutButton")
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        return sidebar
    
    def _create_main_content(self):
        """Create main content area with gallery preview"""
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(24)
        
        # Welcome section
        user_name = "User"
        if SESSION.current_user:
            user_name = SESSION.current_user.get('photographer_name', 'User')
            if user_name == 'User' and SESSION.current_user.get('email'):
                user_name = SESSION.current_user.get('email', 'User').split('@')[0]
        welcome = QLabel(f"Welcome, {user_name}! 👋")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setFont(QFont("SF Pro Display", 32, QFont.Weight.Bold))
        welcome.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(welcome)
        
        subtitle = QLabel("Explore our gallery or upload your own aircraft photos")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("SF Pro Text", 16))
        subtitle.setStyleSheet("color: #94a3b8; margin-bottom: 32px;")
        layout.addWidget(subtitle)
        
        # Sign up to add photos button (if not logged in as photographer)
        if not SESSION.current_user or not SESSION.current_user.get('photos_uploaded', 0) > 0:
            signup_frame = QFrame()
            signup_frame.setStyleSheet("""
                QFrame {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                        stop:0 #3b82f6, stop:1 #2563eb);
                    border-radius: 16px;
                    padding: 24px;
                }
            """)
            signup_layout = QHBoxLayout(signup_frame)
            
            signup_text = QLabel("Ready to share your photos? Sign up to start uploading!")
            signup_text.setFont(QFont("SF Pro Text", 16, QFont.Weight.Medium))
            signup_text.setStyleSheet("color: white;")
            signup_layout.addWidget(signup_text)
            
            signup_btn = QPushButton("Sign Up to Add Photos")
            signup_btn.setStyleSheet("""
                QPushButton {
                    background: white;
                    color: #3b82f6;
                    border: none;
                    border-radius: 10px;
                    padding: 14px 28px;
                    font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: #f1f5f9;
                }
            """)
            signup_btn.clicked.connect(self.show_signup)
            signup_layout.addWidget(signup_btn)
            
            layout.addWidget(signup_frame)
        
        # Notifications section (show unread notifications)
        self.notifications_widget = self._create_notifications_widget()
        if self.notifications_widget:
            layout.addWidget(self.notifications_widget)
        
        # Gallery preview
        self.gallery_preview = GalleryPreviewWidget(self.supabase_service)
        layout.addWidget(self.gallery_preview)
        
        layout.addStretch()
        
        # Contact information at bottom
        contact_frame = QFrame()
        contact_frame.setStyleSheet("""
            QFrame {
                background: #1e293b;
                border-radius: 12px;
                border: 1px solid #334155;
                padding: 16px;
            }
            QLabel {
                color: #94a3b8;
                font-size: 13px;
            }
        """)
        contact_layout = QHBoxLayout(contact_frame)
        contact_layout.setContentsMargins(12, 8, 12, 8)
        
        contact_label = QLabel("For support and inquiries, contact us:")
        contact_label.setStyleSheet("color: #cbd5e1; font-size: 13px;")
        contact_layout.addWidget(contact_label)
        
        email_label = QLabel("📧 info@skygallery.com.tr")
        email_label.setStyleSheet("color: #3b82f6; font-size: 13px; font-weight: 600;")
        email_label.setOpenExternalLinks(False)
        contact_layout.addWidget(email_label)
        
        beta_label = QLabel(
            "This app is beta right now\n"
            "We will try to fix all of the problems on the next release\n\n"
            "💬 Join our Discord: https://discord.gg/YTzNw9c4Bf"
        )
        beta_label.setStyleSheet("color: #94a3b8; font-size: 12px;")
        beta_label.setOpenExternalLinks(True)
        beta_label.setWordWrap(True)
        contact_layout.addWidget(beta_label)
        
        contact_layout.addStretch()
        
        layout.addWidget(contact_frame)
        
        return content
    
    def _create_notifications_widget(self):
        """Create notifications widget to show unread notifications"""
        if not self.supabase_service or not SESSION.current_user:
            return None
        
        try:
            # Get user ID from current user
            user_id = SESSION.current_user.get('id')
            if not user_id:
                # Try to find user by email
                email = SESSION.current_user.get('email')
                if email:
                    result = self.supabase_service.client.table("users").select("id").eq("email", email).execute()
                    if result.data:
                        user_id = result.data[0]["id"]
            
            if not user_id:
                return None
            
            # Get unread notifications
            notifications = self.supabase_service.get_notifications(user_id, unread_only=True)
            
            if not notifications:
                return None
            
            # Create notifications frame
            notifications_frame = QFrame()
            notifications_frame.setStyleSheet("""
                QFrame {
                    background: #1e293b;
                    border-radius: 12px;
                    border: 2px solid #334155;
                    padding: 20px;
                }
            """)
            
            notifications_layout = QVBoxLayout(notifications_frame)
            notifications_layout.setSpacing(12)
            
            # Header
            header = QLabel(f"🔔 You have {len(notifications)} new notification(s)")
            header.setFont(QFont("SF Pro Display", 18, QFont.Weight.Bold))
            header.setStyleSheet("color: #ffffff; margin-bottom: 12px;")
            notifications_layout.addWidget(header)
            
            # Show notifications (limit to 5 most recent)
            for notif in notifications[:5]:
                notif_frame = QFrame()
                notif_frame.setStyleSheet("""
                    QFrame {
                        background: #0f172a;
                        border-radius: 8px;
                        border: 1px solid #334155;
                        padding: 12px;
                    }
                """)
                notif_layout = QVBoxLayout(notif_frame)
                notif_layout.setSpacing(4)
                
                # Title
                title_label = QLabel(notif.get('title', 'Notification'))
                title_label.setFont(QFont("SF Pro Text", 14, QFont.Weight.Medium))
                title_label.setStyleSheet("color: #ffffff;")
                notif_layout.addWidget(title_label)
                
                # Message
                message = notif.get('message', '')
                if notif.get('rejection_reason'):
                    message += f"\nReason: {notif['rejection_reason']}"
                if notif.get('rejection_message'):
                    message += f"\nMessage: {notif['rejection_message']}"
                message_label = QLabel(message)
                message_label.setWordWrap(True)
                message_label.setStyleSheet("color: #94a3b8; font-size: 13px;")
                notif_layout.addWidget(message_label)
                
                # Mark as read button
                read_btn = QPushButton("Mark as Read")
                read_btn.setStyleSheet("""
                    QPushButton {
                        background: #3b82f6;
                        color: white;
                        border: none;
                        border-radius: 6px;
                        padding: 6px 12px;
                        font-size: 12px;
                    }
                    QPushButton:hover {
                        background: #2563eb;
                    }
                """)
                read_btn.clicked.connect(lambda checked, nid=notif['id']: self._mark_notification_read(nid, notif_frame))
                notif_layout.addWidget(read_btn)
                
                notifications_layout.addWidget(notif_frame)
            
            # Mark all as read button
            if len(notifications) > 0:
                mark_all_btn = QPushButton("Mark All as Read")
                mark_all_btn.setStyleSheet("""
                    QPushButton {
                        background: #475569;
                        color: white;
                        border: none;
                        border-radius: 8px;
                        padding: 10px;
                        font-size: 13px;
                    }
                    QPushButton:hover {
                        background: #64748b;
                    }
                """)
                mark_all_btn.clicked.connect(self._mark_all_notifications_read)
                notifications_layout.addWidget(mark_all_btn)
            
            return notifications_frame
            
        except Exception as e:
            logger.error(f"Error loading notifications: {e}")
            # Show error notification
            error_frame = QFrame()
            error_frame.setStyleSheet("""
                QFrame {
                    background: #7f1d1d;
                    border-radius: 12px;
                    border: 2px solid #991b1b;
                    padding: 16px;
                }
            """)
            error_layout = QVBoxLayout(error_frame)
            error_label = QLabel("⚠️ Error loading notifications. Please check your connection.")
            error_label.setStyleSheet("color: #ffffff; font-size: 14px;")
            error_layout.addWidget(error_label)
            return error_frame
    
    def _mark_notification_read(self, notification_id: str, widget: QFrame):
        """Mark a notification as read"""
        try:
            if self.supabase_service:
                self.supabase_service.mark_notification_read(notification_id)
                widget.hide()
                # Refresh notifications
                self._refresh_notifications()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not mark notification as read: {str(e)}")
    
    def _mark_all_notifications_read(self):
        """Mark all notifications as read"""
        try:
            if self.supabase_service and SESSION.current_user:
                user_id = SESSION.current_user.get('id')
                if not user_id:
                    email = SESSION.current_user.get('email')
                    if email:
                        result = self.supabase_service.client.table("users").select("id").eq("email", email).execute()
                        if result.data:
                            user_id = result.data[0]["id"]
                
                if user_id:
                    self.supabase_service.mark_all_notifications_read(user_id)
                    self._refresh_notifications()
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Could not mark all notifications as read: {str(e)}")
    
    def _refresh_notifications(self):
        """Refresh notifications widget"""
        try:
            # Get main content layout
            main_content = None
            for i in range(self.centralWidget().layout().count()):
                item = self.centralWidget().layout().itemAt(i)
                if item and item.widget():
                    widget = item.widget()
                    # Find the main content widget (not sidebar)
                    if widget.width() > 500:  # Main content is wider
                        main_content = widget
                        break
            
            if main_content and hasattr(main_content, 'layout'):
                layout = main_content.layout()
                # Remove old notifications widget
                for i in reversed(range(layout.count())):
                    item = layout.itemAt(i)
                    if item and item.widget():
                        widget = item.widget()
                        if isinstance(widget, QFrame):
                            style = widget.styleSheet() or ""
                            if "notifications" in style.lower() or "notification" in str(widget).lower():
                                widget.setParent(None)
                                layout.removeWidget(widget)
                
                # Add new notifications
                notifications_widget = self._create_notifications_widget()
                if notifications_widget:
                    # Insert after subtitle (index 2)
                    layout.insertWidget(2, notifications_widget)
        except Exception as e:
            logger.error(f"Error refreshing notifications: {e}")
    
    def _create_screener_button(self):
        """Create screener button in bottom right corner"""
        # Create floating button (always visible)
        self.screener_btn = QPushButton("👀")
        self.screener_btn.setFixedSize(50, 50)
        self.screener_btn.setStyleSheet("""
            QPushButton {
                background: #f59e0b;
                color: white;
                border: none;
                border-radius: 25px;
                font-size: 20px;
            }
            QPushButton:hover {
                background: #d97706;
            }
        """)
        self.screener_btn.setToolTip("Screener Panel")
        self.screener_btn.clicked.connect(self.show_screener)
        
        # Position in bottom right
        self.screener_btn.setParent(self.centralWidget())
        self.screener_btn.raise_()
        
        # Move to bottom right on resize
        self._move_screener_button()

    def _move_screener_button(self):
        if getattr(self, "screener_btn", None):
            rect = self.centralWidget().geometry()
            self.screener_btn.move(rect.width() - 70, rect.height() - 70)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._move_screener_button()
    
    def upload_photo(self):
        """Open upload dialog"""
        # Import enhanced upload dialog
        from desktop_app_professional import EnhancedUploadDialog
        self.upload_dialog = EnhancedUploadDialog(self, self.supabase_service)
        if self.upload_dialog.exec():
            filepath, airport, model, airline, reg, photographer = self.upload_dialog.get_data()
            
            if not filepath:
                QMessageBox.warning(self, "No File", "Please select a photo")
                return
            
            try:
                file_size = os.path.getsize(filepath)
                if file_size > MAX_UPLOAD_BYTES:
                    QMessageBox.warning(
                        self, "File Too Large",
                        f"Please select a photo under {MAX_UPLOAD_MB}MB."
                    )
                    return
            except Exception as e:
                logger.warning(f"Could not read file size: {e}")
            
            if not all([airport, model, airline, reg, photographer]):
                QMessageBox.warning(self, "Incomplete", "Please fill all fields")
                return
            
            metadata = {
                "airport": airport,
                "model": model,
                "airline": airline,
                "reg": reg,
                "photographer": photographer
            }
            
            if self.supabase_service:
                try:
                    photo_id = self.supabase_service.upload_photo(filepath, metadata)
                    if not photo_id:
                        # Retry once after reconnect
                        self._connect_to_supabase()
                        if self.supabase_service:
                            photo_id = self.supabase_service.upload_photo(filepath, metadata)
                    if photo_id:
                        QMessageBox.information(
                            self, "Success", 
                            f"Photo uploaded successfully! ✅\n\nID: {photo_id[:8]}...\n\nIt will be reviewed by a screener."
                        )
                        # Refresh gallery preview
                        self.gallery_preview.load_preview_photos()
                        # Refresh notifications in case of any updates
                        self._refresh_notifications()
                    else:
                        QMessageBox.critical(
                            self, "Upload Error",
                            "Failed to upload photo. Please check:\n"
                            "• Your internet connection\n"
                            f"• File size (max {MAX_UPLOAD_MB}MB)\n"
                            "• File format (JPG, PNG)\n"
                            "• Cloud connection status"
                        )
                except Exception as e:
                    error_msg = str(e)
                    if "network" in error_msg.lower() or "connection" in error_msg.lower():
                        QMessageBox.critical(self, "Connection Error", 
                            "Could not connect to server.\n\n"
                            "Please check:\n"
                            "• Your internet connection\n"
                            "• Supabase service status\n"
                            "• Try again in a moment")
                    else:
                        QMessageBox.critical(self, "Upload Error", f"Could not upload photo:\n{error_msg}")
            else:
                QMessageBox.critical(self, "Service Error", 
                    "Supabase service is not available.\n\n"
                    "Please check:\n"
                    "• Your internet connection\n"
                    "• Supabase configuration\n"
                    "• Application settings")
    
    def show_full_gallery(self):
        """Show full gallery window"""
        if not GALLERY_AVAILABLE:
            QMessageBox.critical(self, "Error", "GalleryWindow not available. Please rebuild the application.")
            return
        if self.gallery_window is None:
            self.gallery_window = GalleryWindow(self, self.supabase_service)
        self.gallery_window.show()
    
    def show_account_settings(self):
        """Show account settings dialog"""
        try:
            dialog = AccountSettingsDialog(self.supabase_service, self)
            if dialog.exec():
                # Reload user data from database
                if SESSION.current_user and self.supabase_service:
                    try:
                        updated_user = self.supabase_service.get_user_by_email(SESSION.current_user.get('email'))
                        if updated_user:
                            SESSION.current_user = updated_user
                            logger.info("User data refreshed after account settings update")
                    except Exception as e:
                        logger.error(f"Error refreshing user data: {e}")
        except Exception as e:
            logger.error(f"Error showing account settings: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open account settings: {str(e)}")
        # No gallery refresh here; account settings should not touch gallery window
    
    def show_screener(self):
        """Show screener panel"""
        try:
            if not SCREENER_AVAILABLE:
                raise ImportError("ScreenerPanel not available")
            # ScreenerPanel is already imported at top
            # Local password check
            password, ok = QInputDialog.getText(
                self, "Screener Access", "Enter screener password:",
                QLineEdit.EchoMode.Password
            )
            if not ok:
                return
            if password != get_screener_password():
                QMessageBox.warning(self, "Access Denied", "Incorrect screener password.")
                return
            if self.screener_window is None:
                self.screener_window = ScreenerPanel(self, self.supabase_service)
            # ScreenerPanel already centers itself in __init__, just show it
            self.screener_window.show()
            self.screener_window.raise_()
            self.screener_window.activateWindow()
        except Exception as e:
            logger.error(f"Error opening screener panel: {e}")
            QMessageBox.critical(self, "Error", f"Failed to open screener panel: {str(e)}")
    
    def show_signup(self):
        """Show signup dialog"""
        dialog = ProfessionalSignupDialog(self, supabase_service=self.supabase_service)
        if dialog.exec():
            # Account created successfully, user can now login
            pass
    
    def logout(self):
        """Logout user"""
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            remembered = load_remembered_session()
            if remembered and self.supabase_service:
                try:
                    self.supabase_service.revoke_session(
                        remembered.get("session_token", ""),
                        remembered.get("device_id", "")
                    )
                except Exception as e:
                    logger.warning(f"Failed to revoke session: {e}")
            clear_remembered_session()
            SESSION.logout()
            self.close()
            # Restart with login
            app = QApplication.instance()
            window = UltimateSkyGalleryApp()
            window.show()


def main():
    """Main entry point"""
    try:
        QApplication.setApplicationName("Sky Gallery")
        QApplication.setOrganizationName("Sky Gallery")
        QApplication.setApplicationVersion("3.0.0")
        
        install_global_exception_handler()
        
        app = QApplication(sys.argv)
        app.setStyle("Fusion")
        
        # Set application icon
        try:
            icon_path = BASE_DIR / "Elegant cover image  (1).png"
            if icon_path.exists():
                from PyQt6.QtGui import QIcon
                app.setWindowIcon(QIcon(str(icon_path)))
        except Exception as e:
            logger.warning(f"Could not set icon: {e}")
        
        logger.info("Starting Sky Gallery application...")
        window = UltimateSkyGalleryApp()
        
        # Make sure window is visible and on top
        window.show()
        window.raise_()
        window.activateWindow()
        QApplication.processEvents()
        
        logger.info("Application window shown")
        
        sys.exit(app.exec())
    except Exception as e:
        logger.critical(f"Fatal error in main: {e}", exc_info=True)
        try:
            QMessageBox.critical(
                None,
                "Fatal Error",
                f"Sky Gallery failed to start:\n\n{str(e)}\n\n"
                "Please check error.log for details."
            )
        except:
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
