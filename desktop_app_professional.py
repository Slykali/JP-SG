#!/usr/bin/env python3
"""
Sky Gallery Professional Desktop Application
Complete professional UI with login/signup, enhanced features, and modern design
"""

import sys
import os
import json
import hashlib
import shutil
from pathlib import Path
from typing import Optional, Dict, List
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QMessageBox, QLineEdit, QFormLayout,
    QDialog, QListWidget, QInputDialog, QScrollArea, QComboBox, QGridLayout,
    QTextEdit, QSplitter, QCheckBox, QFrame, QStackedWidget, QGroupBox,
    QProgressBar, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtGui import QPixmap, QFont, QIcon, QColor, QPalette
from PyQt6.QtCore import Qt, QSize, QThread, pyqtSignal, QTimer
from PIL import Image
from dotenv import load_dotenv

# Try to import Supabase service
try:
    from supabase_service import create_supabase_service, SupabaseService
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    print("Supabase not available, using local storage only")

# Application directories
if getattr(sys, 'frozen', False):
    BASE_DIR = Path(sys.executable).parent
else:
    BASE_DIR = Path(__file__).parent

# Load environment variables
env_loaded = False
env_paths = [
    BASE_DIR / '.env',
    Path('.env'),
    Path.home() / '.skygallery' / '.env',
]

for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        env_loaded = True
        print(f"✓ Loaded .env from: {env_path}")
        break

if not env_loaded:
    load_dotenv()

PENDING_FOLDER = BASE_DIR / "pending"
ACCEPTED_FOLDER = BASE_DIR / "accepted"
REJECTED_FOLDER = BASE_DIR / "rejected"
DATA_FOLDER = BASE_DIR / "data"

for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER, DATA_FOLDER]:
    folder.mkdir(exist_ok=True)

# Configuration
SCREENER_PASSWORD = "ruhi123123"  # Change this in production
MAX_WIDTH, MAX_HEIGHT = 1280, 853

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

# User session management
class UserSession:
    """Simple user session management"""
    def __init__(self):
        self.current_user = None
        self.is_logged_in = False
    
    def login(self, username: str, password: str) -> bool:
        """Simple login (in production, use proper auth)"""
        # For demo: accept any username/password
        # In production, verify against database
        self.current_user = {
            "username": username,
            "display_name": username,
            "is_screener": password == SCREENER_PASSWORD,
            "is_admin": False
        }
        self.is_logged_in = True
        return True
    
    def logout(self):
        """Logout user"""
        self.current_user = None
        self.is_logged_in = False
    
    def is_screener(self) -> bool:
        return self.current_user and self.current_user.get("is_screener", False)

SESSION = UserSession()

# ============================================
# PROFESSIONAL LOGIN/REGISTER DIALOGS
# ============================================

class LoginDialog(QDialog):
    """Professional login dialog"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Login - Sky Gallery")
        self.setMinimumWidth(420)
        self.setMinimumHeight(500)
        self.setModal(True)
        
        # Modern professional styling
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #1e293b, stop:1 #0f172a);
            }
            QLabel {
                color: #f1f5f9;
                text-align: center;
            }
            QLineEdit {
                background: #1e293b;
                border: 2px solid #334155;
                border-radius: 12px;
                padding: 16px 20px;
                font-size: 15px;
                color: #f1f5f9;
                selection-background-color: #3b82f6;
                min-height: 50px;
            }
            QLineEdit:focus {
                border: 2px solid #3b82f6;
                background: #1e293b;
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
            QPushButton:pressed {
                background: #1e40af;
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
        layout.setSpacing(24)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Logo/Title
        title = QLabel("✈️ Sky Gallery")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 32, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(title)
        
        subtitle = QLabel("Professional Aircraft Photo Platform")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont("SF Pro Text", 14))
        subtitle.setStyleSheet("color: #94a3b8; margin-bottom: 32px;")
        layout.addWidget(subtitle)
        
        # Form
        form_layout = QVBoxLayout()
        form_layout.setSpacing(20)
        
        # Username
        username_label = QLabel("Username")
        username_label.setFont(QFont("SF Pro Text", 12, QFont.Weight.Medium))
        form_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        form_layout.addWidget(self.username_input)
        
        # Password
        password_label = QLabel("Password")
        password_label.setFont(QFont("SF Pro Text", 12, QFont.Weight.Medium))
        form_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter your password")
        form_layout.addWidget(self.password_input)
        
        # Remember me
        self.remember_check = QCheckBox("Remember me")
        self.remember_check.setStyleSheet("color: #94a3b8;")
        form_layout.addWidget(self.remember_check)
        
        layout.addLayout(form_layout)
        
        # Buttons - centered
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(12)
        
        login_btn = QPushButton("Sign In")
        login_btn.clicked.connect(self.accept)
        login_btn.setDefault(True)
        btn_layout.addWidget(login_btn)
        
        # Register link
        register_btn = QPushButton("Create Account")
        register_btn.setObjectName("secondary")
        register_btn.clicked.connect(self.show_register)
        btn_layout.addWidget(register_btn)
        
        layout.addLayout(btn_layout)
        
        # Download section
        download_frame = QFrame()
        download_frame.setStyleSheet("""
            QFrame {
                background: #1e293b;
                border-radius: 12px;
                border: 1px solid #334155;
                padding: 16px;
            }
        """)
        download_layout = QVBoxLayout(download_frame)
        download_layout.setSpacing(12)
        
        download_title = QLabel("Download for your platform:")
        download_title.setFont(QFont("SF Pro Text", 11, QFont.Weight.Medium))
        download_title.setStyleSheet("color: #cbd5e1;")
        download_layout.addWidget(download_title)
        
        # OS buttons
        os_buttons = QHBoxLayout()
        os_buttons.setSpacing(8)
        
        mac_btn = QPushButton("🍎 macOS")
        mac_btn.setObjectName("secondary")
        mac_btn.setMinimumHeight(40)
        mac_btn.clicked.connect(lambda: self.download_for_os("macos"))
        os_buttons.addWidget(mac_btn)
        
        win_btn = QPushButton("🪟 Windows")
        win_btn.setObjectName("secondary")
        win_btn.setMinimumHeight(40)
        win_btn.clicked.connect(lambda: self.download_for_os("windows"))
        os_buttons.addWidget(win_btn)
        
        linux_btn = QPushButton("🐧 Linux")
        linux_btn.setObjectName("secondary")
        linux_btn.setMinimumHeight(40)
        linux_btn.clicked.connect(lambda: self.download_for_os("linux"))
        os_buttons.addWidget(linux_btn)
        
        download_layout.addLayout(os_buttons)
        layout.addWidget(download_frame)
        
        layout.addStretch()
        
        self.setLayout(layout)
        self.register_dialog = None
    
    def show_register(self):
        """Show registration dialog"""
        if not self.register_dialog:
            self.register_dialog = RegisterDialog(self)
        if self.register_dialog.exec():
            self.accept()  # Auto-login after registration
    
    def download_for_os(self, os_name: str):
        """Handle OS download"""
        QMessageBox.information(
            self, 
            "Download", 
            f"Download link for {os_name.upper()} will be available soon!\n\n"
            f"Check our website for the latest releases."
        )
    
    def get_credentials(self):
        """Get login credentials"""
        return self.username_input.text(), self.password_input.text()


class RegisterDialog(QDialog):
    """Professional registration dialog"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Create Account - Sky Gallery")
        self.setMinimumWidth(420)
        self.setMinimumHeight(600)
        self.setModal(True)
        
        self.setStyleSheet(LoginDialog.__init__.__doc__)  # Same styling
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("Create Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("SF Pro Display", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(title)
        
        form_layout = QVBoxLayout()
        form_layout.setSpacing(16)
        
        # Username
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        form_layout.addWidget(QLabel("Username"))
        form_layout.addWidget(self.username_input)
        
        # Email
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email address")
        form_layout.addWidget(QLabel("Email"))
        form_layout.addWidget(self.email_input)
        
        # Password
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Password (min 8 characters)")
        form_layout.addWidget(QLabel("Password"))
        form_layout.addWidget(self.password_input)
        
        # Confirm Password
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.setPlaceholderText("Confirm password")
        form_layout.addWidget(QLabel("Confirm Password"))
        form_layout.addWidget(self.confirm_input)
        
        layout.addLayout(form_layout)
        
        # Register button
        register_btn = QPushButton("Create Account")
        register_btn.clicked.connect(self.validate_and_accept)
        layout.addWidget(register_btn)
        
        # Back to login
        back_btn = QPushButton("Back to Login")
        back_btn.setObjectName("secondary")
        back_btn.clicked.connect(self.reject)
        layout.addWidget(back_btn)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def validate_and_accept(self):
        """Validate registration and accept"""
        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_input.text()
        
        if not username:
            QMessageBox.warning(self, "Validation", "Username is required")
            return
        
        if not email or "@" not in email:
            QMessageBox.warning(self, "Validation", "Valid email is required")
            return
        
        if len(password) < 8:
            QMessageBox.warning(self, "Validation", "Password must be at least 8 characters")
            return
        
        if password != confirm:
            QMessageBox.warning(self, "Validation", "Passwords do not match")
            return
        
        # In production, create user in database
        QMessageBox.information(self, "Success", f"Account created for {username}!\n\nYou can now sign in.")
        self.accept()


# ============================================
# ENHANCED UPLOAD DIALOG WITH DATA INTEGRATION
# ============================================

class EnhancedUploadDialog(QDialog):
    """Professional upload dialog with comprehensive data"""
    def __init__(self, parent=None, supabase_service=None):
        super().__init__(parent)
        self.setWindowTitle("Upload Photo - Sky Gallery")
        self.setMinimumWidth(600)
        self.setMinimumHeight(700)
        self.supabase_service = supabase_service
        
        self.setStyleSheet("""
            QDialog {
                background: #ffffff;
            }
            QLabel {
                color: #1e293b;
                font-size: 13px;
                font-weight: 500;
                text-align: center;
            }
            QLineEdit, QComboBox {
                background: #ffffff;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                padding: 10px 14px;
                font-size: 14px;
                color: #1e293b;
                min-height: 40px;
                text-align: center;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #3b82f6;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox QAbstractItemView {
                background: #ffffff;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                selection-background-color: #3b82f6;
                selection-color: #ffffff;
                color: #1e293b;
                padding: 8px;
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
                background: #f1f5f9;
                color: #475569;
            }
            QPushButton#secondary:hover {
                background: #e2e8f0;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Title
        title = QLabel("📷 Upload New Photo")
        title.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        title.setStyleSheet("color: #1e293b; margin-bottom: 8px;")
        layout.addWidget(title)
        
        # Form
        form = QFormLayout()
        form.setSpacing(16)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        # Photographer
        self.photographer_input = QLineEdit()
        self.photographer_input.setPlaceholderText("Your name")
        if SESSION.current_user:
            self.photographer_input.setText(SESSION.current_user.get("display_name", ""))
        form.addRow("Photographer:", self.photographer_input)
        
        # Airport with comprehensive list
        self.airport_combo = QComboBox()
        self.airport_combo.setEditable(True)
        self.airport_combo.setPlaceholderText("Select or type airport code (e.g., LTFM)")
        self.airport_combo.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        form.addRow("Airport:", self.airport_combo)
        
        # Aircraft Model with comprehensive list and custom add button
        model_layout = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setEditable(True)
        self.model_combo.setPlaceholderText("Select or type aircraft model")
        model_layout.addWidget(self.model_combo)
        
        # Add custom model button
        add_model_btn = QPushButton("+")
        add_model_btn.setToolTip("Add custom aircraft model")
        add_model_btn.setFixedWidth(40)
        add_model_btn.setStyleSheet("""
            QPushButton {
                background: #10b981;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 18px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #059669;
            }
        """)
        add_model_btn.clicked.connect(self.add_custom_model)
        model_layout.addWidget(add_model_btn)
        
        form.addRow("Aircraft Model:", model_layout)
        
        # Airline with comprehensive list
        self.airline_combo = QComboBox()
        self.airline_combo.setEditable(True)
        self.airline_combo.setPlaceholderText("Select or type airline")
        form.addRow("Airline:", self.airline_combo)
        
        # Registration
        self.reg_input = QLineEdit()
        self.reg_input.setPlaceholderText("Aircraft registration (e.g., TC-ABC)")
        form.addRow("Registration:", self.reg_input)
        
        layout.addLayout(form)
        
        # File selection
        file_frame = QFrame()
        file_frame.setStyleSheet("""
            QFrame {
                background: #f8fafc;
                border: 2px dashed #cbd5e1;
                border-radius: 12px;
                padding: 24px;
            }
        """)
        file_layout = QVBoxLayout(file_frame)
        file_layout.setSpacing(12)
        
        self.file_btn = QPushButton("📁 Select Photo File")
        self.file_btn.clicked.connect(self.select_file)
        file_layout.addWidget(self.file_btn)
        
        self.file_label = QLabel("No file selected")
        self.file_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.file_label.setWordWrap(True)
        self.file_label.setStyleSheet("color: #64748b; font-size: 13px;")
        file_layout.addWidget(self.file_label)
        
        layout.addWidget(file_frame)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        self.upload_btn = QPushButton("🚀 Upload Photo")
        self.upload_btn.setDefault(True)
        self.upload_btn.clicked.connect(self.accept)
        btn_layout.addWidget(self.upload_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
        self.filepath = None
        self.populate_data()
    
    def add_custom_model(self):
        """Add custom aircraft model"""
        model, ok = QInputDialog.getText(
            self,
            "Add Custom Aircraft Model",
            "Enter aircraft model name:",
            QLineEdit.EchoMode.Normal,
            ""
        )
        if ok and model.strip():
            model = model.strip()
            # Add to combo box if not already there
            if self.model_combo.findText(model, Qt.MatchFlag.MatchExactly) == -1:
                self.model_combo.addItem(model)
            # Set as current selection
            index = self.model_combo.findText(model, Qt.MatchFlag.MatchExactly)
            if index >= 0:
                self.model_combo.setCurrentIndex(index)
            QMessageBox.information(
                self,
                "Model Added",
                f"Custom aircraft model '{model}' has been added and selected."
            )
    
    def populate_data(self):
        """Populate comboboxes with comprehensive data"""
        # Airports
        airport_items = []
        for airport in AIRPORTS:
            display = f"{airport.get('icao', '')} - {airport.get('name', '')} ({airport.get('city', '')})"
            airport_items.append(display)
        self.airport_combo.addItems(sorted(airport_items))
        
        # Aircraft Models
        model_items = []
        for model in AIRCRAFT_MODELS:
            display = f"{model.get('code', '')} - {model.get('name', '')}"
            model_items.append(display)
        self.model_combo.addItems(sorted(model_items))
        
        # Airlines
        airline_items = []
        for airline in AIRLINES:
            display = f"{airline.get('code', '')} - {airline.get('name', '')}"
            airline_items.append(display)
        self.airline_combo.addItems(sorted(airline_items))
        
        # Also add existing values from database
        if self.supabase_service:
            try:
                photos = self.supabase_service.get_accepted_photos()
                existing_airports = set()
                existing_models = set()
                existing_airlines = set()
                
                for photo in photos:
                    if photo.get("airport"):
                        existing_airports.add(photo["airport"])
                    if photo.get("aircraft_model"):
                        existing_models.add(photo["aircraft_model"])
                    if photo.get("airline"):
                        existing_airlines.add(photo["airline"])
                
                # Add unique existing values
                for ap in sorted(existing_airports):
                    if ap not in [self.airport_combo.itemText(i) for i in range(self.airport_combo.count())]:
                        self.airport_combo.addItem(ap)
                for mod in sorted(existing_models):
                    if mod not in [self.model_combo.itemText(i) for i in range(self.model_combo.count())]:
                        self.model_combo.addItem(mod)
                for al in sorted(existing_airlines):
                    if al not in [self.airline_combo.itemText(i) for i in range(self.airline_combo.count())]:
                        self.airline_combo.addItem(al)
            except:
                pass
    
    def select_file(self):
        """Select photo file"""
        file, _ = QFileDialog.getOpenFileName(
            self, "Select Photo", "", 
            "Images (*.jpg *.jpeg *.png *.JPG *.JPEG *.PNG);;All Files (*)"
        )
        if file:
            try:
                img = Image.open(file)
                if img.width > MAX_WIDTH or img.height > MAX_HEIGHT:
                    img.thumbnail((MAX_WIDTH, MAX_HEIGHT), Image.Resampling.LANCZOS)
                    img.save(file, quality=95)
                
                self.filepath = file
                filename = os.path.basename(file)
                self.file_label.setText(f"✓ Selected: {filename}\n({img.width}x{img.height} pixels)")
                self.file_label.setStyleSheet("color: #10b981; font-size: 13px; font-weight: 500;")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not open image: {str(e)}")
    
    def get_data(self):
        """Get form data"""
        airport_text = self.airport_combo.currentText()
        airport = airport_text.split(" - ")[0] if " - " in airport_text else airport_text
        
        model_text = self.model_combo.currentText()
        model = model_text.split(" - ")[0] if " - " in model_text else model_text
        
        airline_text = self.airline_combo.currentText()
        airline = airline_text.split(" - ")[1] if " - " in airline_text else airline_text
        
        return (
            self.filepath,
            airport,
            model,
            airline,
            self.reg_input.text(),
            self.photographer_input.text()
        )


# ============================================
# MAIN PROFESSIONAL APPLICATION
# ============================================

class ProfessionalSkyGalleryApp(QMainWindow):
    """Professional main application window"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sky Gallery - Professional Aircraft Photo Platform")
        self.setGeometry(100, 100, 1400, 900)
        
        # Initialize Supabase
        self.supabase_service = None
        self._connect_to_supabase()
        
        # Check login
        if not SESSION.is_logged_in:
            self.show_login()
            return
        
        self._setup_ui()
    
    def show_login(self):
        """Show login dialog"""
        login_dialog = LoginDialog(self)
        if login_dialog.exec():
            username, password = login_dialog.get_credentials()
            if SESSION.login(username, password):
                self._setup_ui()
            else:
                QMessageBox.warning(self, "Login Failed", "Invalid credentials")
                QApplication.quit()
        else:
            QApplication.quit()
    
    def _connect_to_supabase(self):
        """Connect to Supabase"""
        if USE_SUPABASE and SUPABASE_AVAILABLE and SUPABASE_URL and SUPABASE_KEY:
            try:
                self.supabase_service = create_supabase_service(SUPABASE_URL, SUPABASE_KEY)
                if self.supabase_service:
                    print("✓ Connected to Supabase")
            except Exception as e:
                print(f"Supabase connection failed: {e}")
                self.supabase_service = None
    
    def _setup_ui(self):
        """Setup professional UI"""
        # Modern professional styling
        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f172a, stop:1 #020617);
            }
            QLabel {
                color: #e5e7eb;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3b82f6, stop:1 #2563eb);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 14px 24px;
                font-size: 15px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #2563eb, stop:1 #1d4ed8);
            }
        """)
        
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Left sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content area with tabs
        content = self._create_content_area()
        main_layout.addWidget(content, 1)
        
        # Store windows
        self.screener_window = None
        self.gallery_window = None
    
    def _create_sidebar(self):
        """Create professional sidebar"""
        sidebar = QFrame()
        sidebar.setFixedWidth(280)
        sidebar.setStyleSheet("""
            QFrame {
                background: #020617;
                border-right: 1px solid #1f2937;
            }
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)
        
        # Logo
        logo = QLabel("✈️ Sky Gallery")
        logo.setFont(QFont("SF Pro Display", 24, QFont.Weight.Bold))
        logo.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(logo)
        
        # User info
        if SESSION.current_user:
            user_label = QLabel(f"👤 {SESSION.current_user.get('display_name', 'User')}")
            user_label.setStyleSheet("color: #94a3b8; font-size: 14px;")
            layout.addWidget(user_label)
        
        layout.addSpacing(20)
        
        # Navigation buttons
        nav_style = """
            QPushButton {
                background: #1e293b;
                color: #cbd5e1;
                text-align: left;
                padding: 14px 18px;
                border-radius: 10px;
                font-size: 15px;
            }
            QPushButton:hover {
                background: #334155;
                color: #ffffff;
            }
        """
        
        self.upload_btn = QPushButton("📷 Upload Photo")
        self.upload_btn.setStyleSheet(nav_style)
        self.upload_btn.clicked.connect(self.upload_photo)
        layout.addWidget(self.upload_btn)
        
        self.gallery_btn = QPushButton("🖼️ Browse Gallery")
        self.gallery_btn.setStyleSheet(nav_style)
        self.gallery_btn.clicked.connect(self.show_gallery)
        layout.addWidget(self.gallery_btn)
        
        if SESSION.is_screener():
            self.screener_btn = QPushButton("👀 Screener Panel")
            self.screener_btn.setStyleSheet(nav_style)
            self.screener_btn.clicked.connect(self.show_screener)
            layout.addWidget(self.screener_btn)
        
        self.stats_btn = QPushButton("📊 Statistics")
        self.stats_btn.setStyleSheet(nav_style)
        self.stats_btn.clicked.connect(self.show_statistics)
        layout.addWidget(self.stats_btn)
        
        layout.addStretch()
        
        # Logout
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setStyleSheet("""
            QPushButton {
                background: #7f1d1d;
                color: white;
                padding: 12px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background: #991b1b;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        return sidebar
    
    def _create_content_area(self):
        """Create main content area with tabs"""
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                background: #0f172a;
                border: 1px solid #1f2937;
                border-radius: 12px;
            }
            QTabBar::tab {
                background: #1e293b;
                color: #94a3b8;
                padding: 12px 24px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background: #0f172a;
                color: #ffffff;
            }
        """)
        
        # Dashboard tab
        dashboard = self._create_dashboard()
        tabs.addTab(dashboard, "🏠 Dashboard")
        
        # Upload tab
        upload_tab = QWidget()
        upload_layout = QVBoxLayout(upload_tab)
        upload_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        upload_btn = QPushButton("📷 Upload New Photo")
        upload_btn.setMinimumHeight(60)
        upload_btn.setFont(QFont("SF Pro Display", 18))
        upload_btn.clicked.connect(self.upload_photo)
        upload_layout.addWidget(upload_btn)
        tabs.addTab(upload_tab, "📤 Upload")
        
        return tabs
    
    def _create_dashboard(self):
        """Create professional dashboard"""
        dashboard = QWidget()
        layout = QVBoxLayout(dashboard)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        
        # Welcome section
        welcome = QLabel(f"Welcome back, {SESSION.current_user.get('display_name', 'User')}! 👋")
        welcome.setFont(QFont("SF Pro Display", 28, QFont.Weight.Bold))
        welcome.setStyleSheet("color: #ffffff; margin-bottom: 8px;")
        layout.addWidget(welcome)
        
        # Stats cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        # Create stat cards
        if self.supabase_service:
            try:
                # Get statistics (simplified - in production use views)
                photos = self.supabase_service.get_accepted_photos()
                total = len(photos)
                
                pending = self.supabase_service.get_pending_photos()
                pending_count = len(pending)
                
                stats = [
                    ("Total Photos", str(total), "#3b82f6"),
                    ("Pending Review", str(pending_count), "#f59e0b"),
                    ("My Uploads", "0", "#10b981"),
                ]
                
                for title, value, color in stats:
                    card = self._create_stat_card(title, value, color)
                    stats_layout.addWidget(card)
            except:
                pass
        
        layout.addLayout(stats_layout)
        
        # Quick actions
        actions_label = QLabel("Quick Actions")
        actions_label.setFont(QFont("SF Pro Display", 20, QFont.Weight.Bold))
        actions_label.setStyleSheet("color: #ffffff; margin-top: 24px;")
        layout.addWidget(actions_label)
        
        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(12)
        
        quick_upload = QPushButton("📷 Upload Photo")
        quick_upload.setMinimumHeight(50)
        quick_upload.clicked.connect(self.upload_photo)
        actions_layout.addWidget(quick_upload)
        
        quick_gallery = QPushButton("🖼️ View Gallery")
        quick_gallery.setMinimumHeight(50)
        quick_gallery.clicked.connect(self.show_gallery)
        actions_layout.addWidget(quick_gallery)
        
        layout.addLayout(actions_layout)
        layout.addStretch()
        
        return dashboard
    
    def _create_stat_card(self, title, value, color):
        """Create a statistics card"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: #1e293b;
                border-radius: 12px;
                border: 1px solid #334155;
                padding: 20px;
            }}
        """)
        
        layout = QVBoxLayout(card)
        
        value_label = QLabel(value)
        value_label.setFont(QFont("SF Pro Display", 32, QFont.Weight.Bold))
        value_label.setStyleSheet(f"color: {color};")
        layout.addWidget(value_label)
        
        title_label = QLabel(title)
        title_label.setStyleSheet("color: #94a3b8; font-size: 14px;")
        layout.addWidget(title_label)
        
        return card
    
    def upload_photo(self):
        """Open upload dialog"""
        dialog = EnhancedUploadDialog(self, self.supabase_service)
        if dialog.exec():
            filepath, airport, model, airline, reg, photographer = dialog.get_data()
            
            if not filepath:
                QMessageBox.warning(self, "No File", "Please select a photo")
                return
            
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
                    if photo_id:
                        QMessageBox.information(
                            self, "Success", 
                            f"Photo uploaded successfully! ✅\n\nID: {photo_id[:8]}...\n\nIt will be reviewed by a screener."
                        )
                    else:
                        QMessageBox.critical(self, "Error", "Failed to upload to Cloud")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Could not upload: {str(e)}")
            else:
                QMessageBox.warning(self, "Offline", "Cloud connection not available. Saving locally...")
    
    def show_gallery(self):
        """Show gallery window"""
        # Import from original app
        from desktop_app_supabase import GalleryWindow
        if self.gallery_window is None:
            self.gallery_window = GalleryWindow(self, self.supabase_service)
        self.gallery_window.show()
        self.gallery_window.raise_()
        self.gallery_window.activateWindow()
        self.gallery_window.load_airports()
    
    def show_screener(self):
        """Show screener panel"""
        from desktop_app_supabase import ScreenerPanel
        if self.screener_window is None:
            self.screener_window = ScreenerPanel(self, self.supabase_service)
        self.screener_window.show()
        self.screener_window.raise_()
        self.screener_window.activateWindow()
    
    def show_statistics(self):
        """Show statistics window"""
        QMessageBox.information(
            self, "Statistics", 
            "Statistics dashboard coming soon!\n\n"
            "Features:\n"
            "• Photo analytics\n"
            "• User statistics\n"
            "• Airport breakdown\n"
            "• Aircraft model distribution"
        )
    
    def logout(self):
        """Logout user"""
        reply = QMessageBox.question(
            self, "Logout", "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            SESSION.logout()
            self.close()
            # Restart app to show login
            app = QApplication.instance()
            window = ProfessionalSkyGalleryApp()
            window.show()


def main():
    """Main entry point"""
    QApplication.setApplicationName("Sky Gallery")
    QApplication.setOrganizationName("Sky Gallery")
    QApplication.setApplicationVersion("2.0.0")
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    # Set application icon if available
    try:
        icon_path = BASE_DIR / "Elegant cover image  (1).png"
        if icon_path.exists():
            from PyQt6.QtGui import QIcon
            app.setWindowIcon(QIcon(str(icon_path)))
    except:
        pass
    
    window = ProfessionalSkyGalleryApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
