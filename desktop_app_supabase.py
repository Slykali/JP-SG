#!/usr/bin/env python3
"""
Sky Gallery Desktop Application with Supabase Integration
Cross-platform desktop app for photo submission and review
"""

import sys
import os
import shutil
from pathlib import Path
from typing import Optional
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QMessageBox, QLineEdit, QFormLayout,
    QDialog, QListWidget, QInputDialog, QScrollArea, QComboBox, QGridLayout,
    QTextEdit, QSplitter, QCheckBox, QFrame
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QSize, QThread, pyqtSignal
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
# Handle PyInstaller bundle path
if getattr(sys, 'frozen', False):
    # Running as compiled executable
    BASE_DIR = Path(sys.executable).parent
else:
    # Running as script
    BASE_DIR = Path(__file__).parent

# Load environment variables - try multiple locations
env_loaded = False
env_paths = [
    BASE_DIR / '.env',
    Path('.env'),  # Current directory
    Path.home() / '.skygallery' / '.env',  # User home
]

for env_path in env_paths:
    if env_path.exists():
        load_dotenv(env_path)
        env_loaded = True
        print(f"✓ Loaded .env from: {env_path}")
        break

if not env_loaded:
    print("⚠️  .env file not found, trying to load from bundle...")
    load_dotenv()  # Try default location

PENDING_FOLDER = BASE_DIR / "pending"
ACCEPTED_FOLDER = BASE_DIR / "accepted"
REJECTED_FOLDER = BASE_DIR / "rejected"

# Create folders if they don't exist
for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER]:
    folder.mkdir(exist_ok=True)

# Configuration
SCREENER_PASSWORD = "ruhi123123"  # Change this in production
MAX_WIDTH, MAX_HEIGHT = 1280, 853

# Supabase configuration - with fallback to hardcoded values if .env not found
USE_SUPABASE = os.getenv("USE_SUPABASE", "true").lower() == "true"
SUPABASE_URL = os.getenv("SUPABASE_URL", "https://puaoqerutmhupcnqmqzq.supabase.co")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InB1YW9xZXJ1dG1odXBjbnFtcXpxIiwicm9sZSI6InNlcnZpY2Vfcm9sZSIsImlhdCI6MTc2OTk3MTAzNSwiZXhwIjoyMDg1NTQ3MDM1fQ.q9gflJrF_A0iwnxgzNhkZ-0D3aZB8OHH2bgZqJAeJxQ")

# Debug output
print(f"Supabase Config: USE={USE_SUPABASE}, URL={SUPABASE_URL[:30]}..., KEY={'***' if SUPABASE_KEY else 'MISSING'}")


class UploadThread(QThread):
    """Thread for uploading photos to Supabase"""
    finished = pyqtSignal(bool, str)
    
    def __init__(self, service, filepath, metadata):
        super().__init__()
        self.service = service
        self.filepath = filepath
        self.metadata = metadata
    
    def run(self):
        try:
            photo_id = self.service.upload_photo(self.filepath, self.metadata)
            if photo_id:
                self.finished.emit(True, f"Uploaded successfully (ID: {photo_id})")
            else:
                self.finished.emit(False, "Upload failed")
        except Exception as e:
            self.finished.emit(False, f"Error: {str(e)}")


class UploadDialog(QDialog):
    """Dialog for uploading photos with metadata"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Upload Photo")
        self.setMinimumWidth(480)
        self.setMinimumHeight(500)
        
        # Modern dialog styling
        self.setStyleSheet("""
            QDialog {
                background: #ffffff;
            }
            QLineEdit, QComboBox {
                padding: 10px;
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                font-size: 14px;
                background: #ffffff;
            }
            QLineEdit:focus, QComboBox:focus {
                border: 2px solid #6366f1;
            }
            QLabel {
                color: #1e293b;
                font-size: 13px;
                font-weight: 500;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-size: 14px;
                font-weight: 600;
                min-height: 44px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
            QPushButton:pressed {
                background: #4f46e5;
            }
        """)
        
        layout = QFormLayout()
        layout.setSpacing(18)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Form fields
        self.isim = QLineEdit()
        self.isim.setPlaceholderText("Photographer name")
        
        self.airport = QComboBox()
        self.airport.setEditable(True)
        self.airport.setPlaceholderText("Airport code (e.g., LTFM)")
        
        self.model = QComboBox()
        self.model.setEditable(True)
        self.model.setPlaceholderText("Aircraft model")
        
        self.airline = QComboBox()
        self.airline.setEditable(True)
        self.airline.setPlaceholderText("Airline name")
        
        self.reg = QComboBox()
        self.reg.setEditable(True)
        self.reg.setPlaceholderText("Registration (e.g., TC-ABC)")
        
        layout.addRow("Photographer:", self.isim)
        layout.addRow("Airport:", self.airport)
        layout.addRow("Aircraft Model:", self.model)
        layout.addRow("Airline:", self.airline)
        layout.addRow("Registration:", self.reg)
        
        # File selection button
        self.file_btn = QPushButton("Select Photo")
        self.file_btn.clicked.connect(self.select_file)
        layout.addRow(self.file_btn)
        
        self.file_label = QLabel("No file selected")
        self.file_label.setWordWrap(True)
        layout.addRow("", self.file_label)
        
        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #f1f5f9;
                color: #475569;
            }
            QPushButton:hover {
                background: #e2e8f0;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        self.ok_btn = QPushButton("Upload Photo")
        self.ok_btn.setDefault(True)
        self.ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(self.ok_btn)
        layout.addRow(btn_layout)
        
        self.setLayout(layout)
        self.filepath = None
        self.populate_comboboxes()
    
    def populate_comboboxes(self):
        """Populate comboboxes with existing values"""
        airports, models, airlines, regs = set(), set(), set(), set()
        
        # Try Supabase first
        if USE_SUPABASE and SUPABASE_AVAILABLE:
            try:
                from supabase_service import create_supabase_service
                service = create_supabase_service(SUPABASE_URL, SUPABASE_KEY)
                if service:
                    photos = service.get_accepted_photos()
                    for photo in photos:
                        if photo.get("airport"):
                            airports.add(photo["airport"])
                        if photo.get("aircraft_model"):
                            models.add(photo["aircraft_model"])
                        if photo.get("airline"):
                            airlines.add(photo["airline"])
                        if photo.get("registration"):
                            regs.add(photo["registration"])
            except:
                pass
        
        # Also check local files
        if ACCEPTED_FOLDER.exists():
            for txt_file in ACCEPTED_FOLDER.rglob("*.txt"):
                try:
                    with open(txt_file, "r", encoding="utf-8") as f:
                        meta = f.read().strip().split("|")
                        if len(meta) >= 6:
                            airports.add(meta[1])
                            models.add(meta[2])
                            airlines.add(meta[3])
                            regs.add(meta[4])
                except:
                    continue
        
        self.airport.addItems(sorted(airports))
        self.model.addItems(sorted(models))
        self.airline.addItems(sorted(airlines))
        self.reg.addItems(sorted(regs))
    
    def select_file(self):
        """Open file dialog to select photo"""
        file, _ = QFileDialog.getOpenFileName(
            self, "Select Photo", "", "Images (*.jpg *.jpeg *.png *.JPG *.JPEG *.PNG)"
        )
        if file:
            try:
                # Resize if needed
                img = Image.open(file)
                if img.width > MAX_WIDTH or img.height > MAX_HEIGHT:
                    img.thumbnail((MAX_WIDTH, MAX_HEIGHT), Image.Resampling.LANCZOS)
                    img.save(file, quality=95)
                
                self.filepath = file
                self.file_label.setText(f"Selected: {os.path.basename(file)}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not open image: {str(e)}")
    
    def get_data(self):
        """Return form data"""
        return (
            self.filepath,
            self.airport.currentText(),
            self.model.currentText(),
            self.airline.currentText(),
            self.reg.currentText(),
            self.isim.text()
        )


class ScreenerPanel(QMainWindow):
    """Panel for screeners to review pending photos"""
    def __init__(self, parent=None, supabase_service: Optional[SupabaseService] = None):
        super().__init__(parent)
        self.setWindowTitle("Screener Panel - Sky Gallery")
        
        # Position window at top-right corner
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        window_width = 1600
        window_height = 980
        x = screen.width() - window_width - 20  # 20px margin from right
        y = 20  # 20px margin from top
        self.setGeometry(x, y, window_width, window_height)
        
        self.supabase_service = supabase_service
        self.use_supabase = USE_SUPABASE and supabase_service is not None
        
        # Modern styling
        self.setStyleSheet("""
            QMainWindow {
                background: #f8f9fa;
            }
            QListWidget {
                background: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px;
                font-size: 15px;
            }
            QListWidget::item {
                padding: 10px;
                border-radius: 6px;
                margin: 2px;
            }
            QListWidget::item:selected {
                background: #6366f1;
                color: white;
            }
            QLabel {
                color: #1e293b;
                font-size: 14px;
            }
            QComboBox, QTextEdit, QLineEdit {
                background: #ffffff;
                color: #1e293b;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px 10px;
                font-size: 14px;
            }
            QTextEdit {
                min-height: 90px;
            }
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6366f1, stop:1 #4f46e5);
                color: white;
                border: none;
                border-radius: 8px;
                padding: 16px 30px;
                font-size: 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #818cf8, stop:1 #6366f1);
            }
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        
        # Splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel: Photo list
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        list_label = QLabel("Pending Photos")
        list_label.setFont(QFont("SF Pro Text", 14, QFont.Weight.Bold))
        left_layout.addWidget(list_label)
        
        self.list_widget = QListWidget()
        self.list_widget.currentItemChanged.connect(self.show_preview)
        left_layout.addWidget(self.list_widget)
        
        splitter.addWidget(left_panel)
        
        # Right panel: Preview and controls
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Preview
        self.preview_label = QLabel("Select a photo to preview")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(1100, 700)
        self.preview_label.setStyleSheet("""
            border: 2px solid #e2e8f0;
            border-radius: 12px;
            background: #f8f9fa;
            color: #64748b;
            font-size: 14px;
        """)
        right_layout.addWidget(self.preview_label)
        
        # Info
        self.info_label = QLabel("No photo selected")
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("""
            padding: 16px;
            background: white;
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            color: #1e293b;
            font-size: 14px;
        """)
        right_layout.addWidget(self.info_label)
        
        # Rejection controls
        reject_frame = QFrame()
        reject_layout = QVBoxLayout(reject_frame)
        reject_layout.setSpacing(8)
        reject_layout.setContentsMargins(0, 0, 0, 0)
        
        reason_label = QLabel("Rejection Reason (Guideline)")
        reason_label.setFont(QFont("SF Pro Text", 12, QFont.Weight.Bold))
        reject_layout.addWidget(reason_label)
        
        self.reject_reason_combo = QComboBox()
        self.reject_reason_combo.addItems([
            "Select guideline reason",
            "Poor quality",
            "Wrong information",
            "Bad angle",
            "Low resolution",
            "Duplicate photo",
            "Backlit",
            "Poor composition",
            "Bad weather",
            "Over edited",
            "Privacy/Legal concern"
        ])
        reject_layout.addWidget(self.reject_reason_combo)
        
        message_label = QLabel("Message to Photographer")
        message_label.setFont(QFont("SF Pro Text", 12, QFont.Weight.Bold))
        reject_layout.addWidget(message_label)
        
        self.reject_message_input = QTextEdit()
        self.reject_message_input.setPlaceholderText(
            "Explain the issue clearly and reference the guideline if needed."
        )
        reject_layout.addWidget(self.reject_message_input)
        
        right_layout.addWidget(reject_frame)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(12)
        accept_btn = QPushButton("✓ Accept")
        accept_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #10b981, stop:1 #059669);
                color: white;
                font-weight: 600;
                padding: 14px 28px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #34d399, stop:1 #10b981);
            }
        """)
        accept_btn.clicked.connect(self.accept_photo)
        btn_layout.addWidget(accept_btn)
        
        reject_btn = QPushButton("✗ Reject")
        reject_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ef4444, stop:1 #dc2626);
                color: white;
                font-weight: 600;
                padding: 14px 28px;
                border-radius: 8px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f87171, stop:1 #ef4444);
            }
        """)
        reject_btn.clicked.connect(self.reject_photo)
        btn_layout.addWidget(reject_btn)
        
        right_layout.addLayout(btn_layout)
        
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        main_layout.addWidget(splitter)
        
        # Store current photo data
        self.current_photo_data = None
        
        self.refresh_list()
    
    def refresh_list(self):
        """Refresh the pending photos list"""
        self.list_widget.clear()
        
        if not self.use_supabase:
            QMessageBox.warning(self, "Cloud Required", "Screener panel requires Supabase connection.")
            return
        
            # Load from Supabase
            photos = self.supabase_service.get_pending_photos()
            for photo in photos:
                self.list_widget.addItem(f"{photo['id']}|{photo.get('original_filename', 'unknown')}")
    
    def show_preview(self, current, previous):
        """Show preview of selected photo"""
        if not current:
            return
        
        if not self.use_supabase:
            QMessageBox.warning(self, "Cloud Required", "Screener panel requires Supabase connection.")
            return
        
            # Load from Supabase
            item_text = current.text()
            photo_id = item_text.split('|')[0]
            
            photos = self.supabase_service.get_pending_photos()
            photo = next((p for p in photos if str(p['id']) == photo_id), None)
            
            if photo:
                self.current_photo_data = photo
                # Load image from URL
                from urllib.request import urlopen
                from PyQt6.QtGui import QImage
                try:
                    image_data = urlopen(photo['url']).read()
                    qimage = QImage.fromData(image_data)
                    pixmap = QPixmap.fromImage(qimage)
                    if not pixmap.isNull():
                        scaled = pixmap.scaled(
                        QSize(1100, 700),
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                        self.preview_label.setPixmap(scaled)
                    
                    info = (
                        f"<b>Photographer:</b> {photo.get('photographer', 'N/A')}<br>"
                        f"<b>Airport:</b> {photo.get('airport', 'N/A')}<br>"
                        f"<b>Model:</b> {photo.get('aircraft_model', 'N/A')}<br>"
                        f"<b>Airline:</b> {photo.get('airline', 'N/A')}<br>"
                        f"<b>Registration:</b> {photo.get('registration', 'N/A')}"
                    )
                    self.info_label.setText(info)
                except Exception as e:
                    self.info_label.setText(f"Error loading image: {str(e)}")
    
    def accept_photo(self):
        """Accept the selected photo"""
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a photo first")
            return
        
        if not self.use_supabase:
            QMessageBox.warning(self, "Cloud Required", "Screener panel requires Supabase connection.")
            return
        
        item_text = selected.text()
        photo_id = item_text.split('|')[0]
        
        # Get airport from current photo data or prompt
        airport = None
        if self.current_photo_data:
            airport = self.current_photo_data.get('airport')
        
        if self.supabase_service.accept_photo(photo_id, airport):
            QMessageBox.information(self, "Accepted", "Photo accepted successfully!")
            self.refresh_list()
            self.preview_label.clear()
            self.info_label.setText("No photo selected")
        else:
            QMessageBox.critical(self, "Error", "Could not accept photo")
    
    def reject_photo(self):
        """Reject the selected photo"""
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a photo first")
            return
        
        reason = self.reject_reason_combo.currentText().strip()
        message = self.reject_message_input.toPlainText().strip()
        
        if reason == "Select guideline reason":
            QMessageBox.warning(self, "Guideline Required", "Please select a guideline reason.")
            return
        if not message:
            QMessageBox.warning(self, "Message Required", "Please add a rejection message for the photographer.")
            return
        
        if not self.use_supabase:
            QMessageBox.warning(self, "Cloud Required", "Screener panel requires Supabase connection.")
            return
        
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a photo first")
            return
        
        item_text = selected.text()
        photo_id = item_text.split('|')[0]
        
        if self.supabase_service.reject_photo(photo_id, reason, message):
            QMessageBox.information(self, "Rejected", f"Photo rejected. Reason: {reason}")
            self.refresh_list()
            self.preview_label.clear()
            self.info_label.setText("No photo selected")
            self.reject_reason_combo.setCurrentIndex(0)
            self.reject_message_input.clear()
        else:
            QMessageBox.critical(self, "Error", "Could not reject photo")


class GalleryWindow(QMainWindow):
    """Gallery window to browse accepted photos"""
    def __init__(self, parent=None, supabase_service: Optional[SupabaseService] = None):
        super().__init__(parent)
        self.setWindowTitle("Gallery - Sky Gallery")
        self.setGeometry(100, 100, 1200, 800)
        
        # Modern styling
        self.setStyleSheet("""
            QMainWindow {
                background: #f8f9fa;
            }
            QListWidget {
                background: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px;
                font-size: 13px;
            }
            QListWidget::item {
                padding: 10px;
                border-radius: 6px;
                margin: 2px;
            }
            QListWidget::item:selected {
                background: #6366f1;
                color: white;
            }
            QLabel {
                color: #1e293b;
            }
        """)
        self.supabase_service = supabase_service
        self.use_supabase = USE_SUPABASE and supabase_service is not None
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        
        # Airport selection
        airport_label = QLabel("Select Airport:")
        airport_label.setFont(QFont("Arial", 11, QFont.Weight.Bold))
        layout.addWidget(airport_label)
        
        self.airport_list = QListWidget()
        self.airport_list.currentItemChanged.connect(self.show_airport_photos)
        layout.addWidget(self.airport_list)
        
        # Scroll area for photos
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        self.scroll_widget = QWidget()
        self.scroll_layout = QGridLayout(self.scroll_widget)
        self.scroll_layout.setSpacing(12)
        scroll.setWidget(self.scroll_widget)
        layout.addWidget(scroll)
        
        self.load_airports()
    
    def load_airports(self):
        """Load list of airports"""
        self.airport_list.clear()
        
        if self.use_supabase:
            airports = self.supabase_service.get_airports()
            self.airport_list.addItems(airports)
        else:
            if ACCEPTED_FOLDER.exists():
                airports = [d.name for d in ACCEPTED_FOLDER.iterdir() if d.is_dir()]
                self.airport_list.addItems(sorted(airports))
    
    def show_airport_photos(self, current, previous):
        """Show photos for selected airport"""
        # Clear previous photos
        for i in reversed(range(self.scroll_layout.count())):
            item = self.scroll_layout.itemAt(i)
            if item and item.widget():
                item.widget().setParent(None)
        
        if current:
            airport = current.text()
            
            if self.use_supabase:
                photos = self.supabase_service.get_accepted_photos(airport)
                self._display_supabase_photos(photos)
            else:
                airport_folder = ACCEPTED_FOLDER / airport
                if airport_folder.exists():
                    photos = [f for f in airport_folder.iterdir() 
                             if f.is_file() and f.suffix.lower() in ['.jpg', '.jpeg', '.png']]
                    self._display_local_photos(sorted(photos), airport_folder)
    
    def _display_supabase_photos(self, photos):
        """Display photos from Supabase"""
        from urllib.request import urlopen
        from PyQt6.QtGui import QImage
        
        col_count = 4
        row = 0
        col = 0
        for photo in photos:
            try:
                image_data = urlopen(photo['url']).read()
                qimage = QImage.fromData(image_data)
                pixmap = QPixmap.fromImage(qimage)
                
                if not pixmap.isNull():
                    card = QFrame()
                    card.setFixedSize(160, 160)
                    card.setStyleSheet("""
                        QFrame {
                            background: #ffffff;
                            border: 1px solid #e2e8f0;
                            border-radius: 10px;
                        }
                    """)
                    card_layout = QVBoxLayout(card)
                    card_layout.setContentsMargins(0, 0, 0, 0)
                    
                    scaled = pixmap.scaled(
                        QSize(160, 160),
                        Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    photo_label = QLabel()
                    photo_label.setPixmap(scaled)
                    photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    photo_label.setStyleSheet("border-radius: 10px;")
                    card_layout.addWidget(photo_label)
                
                    def open_full(p=photo):
                        self._open_photo_dialog(
                            p.get("url"),
                            f"Photographer: {p.get('photographer','N/A')} | "
                            f"Registration: {p.get('registration','N/A')} | "
                            f"Model: {p.get('aircraft_model','N/A')} | "
                            f"Airline: {p.get('airline','N/A')}"
                )
                    card.mouseDoubleClickEvent = lambda event, fn=open_full: fn()
                    
                    self.scroll_layout.addWidget(card, row, col)
                    col += 1
                    if col >= col_count:
                        col = 0
                        row += 1
            except Exception as e:
                error_label = QLabel(f"Error loading photo: {str(e)}")
                self.scroll_layout.addWidget(error_label, row, col)
                col += 1
                if col >= col_count:
                    col = 0
                    row += 1
    
    def _display_local_photos(self, photos, airport_folder):
        """Display photos from local files"""
        col_count = 4
        row = 0
        col = 0
        for photo_file in photos:
            pixmap = QPixmap(str(photo_file))
            if not pixmap.isNull():
                card = QFrame()
                card.setFixedSize(160, 160)
                card.setStyleSheet("""
                    QFrame {
                        background: #ffffff;
                        border: 1px solid #e2e8f0;
                        border-radius: 10px;
                    }
                """)
                card_layout = QVBoxLayout(card)
                card_layout.setContentsMargins(0, 0, 0, 0)
                
                scaled = pixmap.scaled(
                    QSize(160, 160),
                    Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                    Qt.TransformationMode.SmoothTransformation
                )
                photo_label = QLabel()
                photo_label.setPixmap(scaled)
                photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                photo_label.setStyleSheet("border-radius: 10px;")
                card_layout.addWidget(photo_label)
            
            meta_file = airport_folder / (photo_file.name + ".txt")
            info = "No metadata"
            if meta_file.exists():
                try:
                    with open(meta_file, "r", encoding="utf-8") as f:
                        meta = f.read().strip().split("|")
                        if len(meta) >= 6:
                            info = (
                                    f"Photographer: {meta[5]} | "
                                    f"Registration: {meta[4]} | "
                                    f"Model: {meta[2]} | "
                                    f"Airline: {meta[3]}"
                            )
                        else:
                            info = "Metadata incomplete"
                except:
                    info = "Could not read metadata"
                
                def open_full(path=str(photo_file), meta_text=info):
                    self._open_photo_dialog(path, meta_text, is_local=True)
                card.mouseDoubleClickEvent = lambda event, fn=open_full: fn()
                
                self.scroll_layout.addWidget(card, row, col)
                col += 1
                if col >= col_count:
                    col = 0
                    row += 1

    def _open_photo_dialog(self, source: str, info_text: str, is_local: bool = False):
        """Open full-size preview on double click."""
        dialog = QDialog(self)
        dialog.setWindowTitle("Photo Preview")
        dialog.setMinimumSize(900, 700)
        
        layout = QVBoxLayout(dialog)
        img_label = QLabel()
        img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(img_label)
        
        info_label = QLabel(info_text)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: #1e293b; padding: 8px;")
        layout.addWidget(info_label)
        
        if is_local:
            pixmap = QPixmap(source)
        else:
            from urllib.request import urlopen
            from PyQt6.QtGui import QImage
            image_data = urlopen(source).read()
            qimage = QImage.fromData(image_data)
            pixmap = QPixmap.fromImage(qimage)
        
        if not pixmap.isNull():
            screen = QApplication.primaryScreen()
            size = screen.availableGeometry().size() if screen else QSize(1200, 800)
            img_label.setPixmap(
                pixmap.scaled(size * 0.8, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            )
        
        dialog.exec()


class SkyGalleryApp(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Sky Gallery")
        self.setGeometry(140, 140, 1080, 640)

        # Initialize Supabase (CRITICAL - cloud first)
        self.supabase_service = None
        self.status_label = None  # connection status badge
        self.retry_btn = None
        self._connect_to_supabase()

        # ---------- ROOT LAYOUT ----------
        central = QWidget()
        self.setCentralWidget(central)

        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f172a, stop:1 #020617);
            }
            QLabel {
                color: #e5e7eb;
            }
        """)

        root = QHBoxLayout(central)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(24)

        # ---------- LEFT SIDEBAR ----------
        sidebar = QFrame()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet("""
            QFrame {
                background: #020617;
                border-radius: 24px;
                border: 1px solid #1f2937;
            }
        """)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(20, 20, 20, 20)
        side_layout.setSpacing(18)

        logo = QLabel("✈️ Sky Gallery")
        logo.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        logo.setFont(QFont("SF Pro Display", 20, QFont.Weight.Bold))
        logo.setStyleSheet("color: #f9fafb; letter-spacing: -0.5px;")
        side_layout.addWidget(logo)

        tagline = QLabel("Cloud aircraft photo platform.\nUpload, review, publish.")
        tagline.setFont(QFont("SF Pro Text", 11))
        tagline.setStyleSheet("color: #9ca3af;")
        tagline.setWordWrap(True)
        side_layout.addWidget(tagline)

        side_layout.addSpacing(12)

        # Connection badge
        self.connection_label = QLabel()
        self.connection_label.setFont(QFont("SF Pro Text", 10, QFont.Weight.DemiBold))
        self.connection_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        side_layout.addWidget(self.connection_label)

        # Quick info cards
        info_box = QFrame()
        info_box.setStyleSheet("""
            QFrame {
                background: #020617;
                border-radius: 16px;
                border: 1px solid #111827;
            }
        """)
        info_layout = QVBoxLayout(info_box)
        info_layout.setContentsMargins(14, 14, 14, 14)
        info_layout.setSpacing(6)

        for text in [
            "• Cloud storage (Supabase)",
            "• Screener workflow",
            "• Airports / regs / photographers",
        ]:
            lab = QLabel(text)
            lab.setFont(QFont("SF Pro Text", 10))
            lab.setStyleSheet("color: #9ca3af;")
            info_layout.addWidget(lab)

        side_layout.addWidget(info_box)
        side_layout.addStretch()

        footer = QLabel("v1.0.0  •  Desktop")
        footer.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        footer.setFont(QFont("SF Pro Text", 9))
        footer.setStyleSheet("color: #6b7280;")
        side_layout.addWidget(footer)

        # ---------- RIGHT CONTENT CARD ----------
        content_card = QFrame()
        content_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0b1120, stop:1 #020617);
                border-radius: 24px;
                border: 1px solid #1f2937;
            }
        """)
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(28, 24, 28, 24)
        content_layout.setSpacing(22)

        # Top title & subtitle
        title_row = QHBoxLayout()
        title_label = QLabel("Dashboard")
        title_label.setFont(QFont("SF Pro Display", 22, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #f9fafb;")
        title_row.addWidget(title_label)
        title_row.addStretch()
        content_layout.addLayout(title_row)

        subtitle = QLabel("Choose what you want to do:")
        subtitle.setFont(QFont("SF Pro Text", 12))
        subtitle.setStyleSheet("color: #9ca3af; margin-bottom: 4px;")
        content_layout.addWidget(subtitle)

        # Connection badge under subtitle
        self._update_connection_label()
        content_layout.addWidget(self.connection_label)

        # Retry button if not connected
        if not self.supabase_service:
            self.retry_btn = QPushButton("🔄 Retry cloud connection")
            self.retry_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.retry_btn.setStyleSheet("""
                QPushButton {
                    background: #f97316;
                    color: white;
                    border: none;
                    border-radius: 999px;
                    padding: 8px 18px;
                    font-size: 11px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: #ea580c;
                }
            """)
            self.retry_btn.clicked.connect(self.retry_supabase_connection)
            content_layout.addWidget(self.retry_btn)

        # Button style for main actions
        button_style = """
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #4f46e5, stop:1 #22c55e);
                color: #f9fafb;
                border: none;
                border-radius: 16px;
                padding: 18px 22px;
                font-size: 15px;
                font-weight: 600;
                text-align: left;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #6366f1, stop:1 #16a34a);
            }
        """

        # Upload button (primary)
        self.upload_btn = QPushButton("📷   Upload new photo")
        self.upload_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.upload_btn.setStyleSheet(button_style)
        self.upload_btn.clicked.connect(self.upload_photo)
        content_layout.addWidget(self.upload_btn)

        # Screener & Gallery in a row
        row = QHBoxLayout()
        row.setSpacing(16)

        self.screener_btn = QPushButton("👀   Open screener panel")
        self.screener_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.screener_btn.setStyleSheet(button_style)
        self.screener_btn.clicked.connect(self.screener_login)
        row.addWidget(self.screener_btn)

        self.gallery_btn = QPushButton("🖼   Browse gallery")
        self.gallery_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gallery_btn.setStyleSheet(button_style)
        self.gallery_btn.clicked.connect(self.show_gallery)
        row.addWidget(self.gallery_btn)

        content_layout.addLayout(row)

        # Upload status (alt bilgi)
        self.upload_status_label = QLabel("")
        self.upload_status_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.upload_status_label.setFont(QFont("SF Pro Text", 11))
        self.upload_status_label.setStyleSheet("color: #9ca3af; margin-top: 18px;")
        content_layout.addWidget(self.upload_status_label)

        content_layout.addStretch()

        # Add to root layout
        root.addWidget(sidebar)
        root.addWidget(content_card, 1)

        # Store windows
        self.screener_window = None
        self.gallery_window = None
    
    def _connect_to_supabase(self):
        """Connect to Supabase - called on init and retry"""
        if USE_SUPABASE and SUPABASE_AVAILABLE and SUPABASE_URL and SUPABASE_KEY:
            try:
                self.supabase_service = create_supabase_service(SUPABASE_URL, SUPABASE_KEY)
                if self.supabase_service:
                    print("✓ Connected to Supabase")
                    if self.status_label:
                        self.status_label.setText("● Cloud Connected")
                        self.status_label.setStyleSheet("""
                            color: #10b981;
                            background: #d1fae5;
                            border-radius: 20px;
                            padding: 8px 18px;
                            margin-bottom: 25px;
                            font-weight: 600;
                        """)
                    # Hide retry button if connected
                    if self.retry_btn:
                        self.retry_btn.hide()
                    return True
            except Exception as e:
                print(f"Supabase connection failed: {e}")
                import traceback
                traceback.print_exc()
                self.supabase_service = None
        else:
            print(f"Supabase config: USE={USE_SUPABASE}, URL={'SET' if SUPABASE_URL else 'MISSING'}, KEY={'SET' if SUPABASE_KEY else 'MISSING'}")
            self.supabase_service = None
        return False
    
    def retry_supabase_connection(self):
        """Retry Supabase connection"""
        if self.status_label:
            self.status_label.setText("● Connecting...")
            self.status_label.setStyleSheet("""
                color: #f59e0b;
                background: #fef3c7;
                border-radius: 20px;
                padding: 8px 18px;
                margin-bottom: 25px;
                font-weight: 600;
            """)
        QApplication.processEvents()
        
        if self._connect_to_supabase():
            QMessageBox.information(self, "Success", "Connected to Cloud! ✅\n\nAll photos will sync to cloud.")
        else:
            QMessageBox.warning(self, "Connection Failed", 
                              "Could not connect to Supabase Cloud.\n\n"
                              "Check your internet connection and try again.")
            if self.status_label:
                self.status_label.setText("● Connection Failed")
                self.status_label.setStyleSheet("""
                    color: #ef4444;
                    background: #fee2e2;
                    border-radius: 20px;
                    padding: 8px 18px;
                    margin-bottom: 25px;
                    font-weight: 600;
                """)
    
    def upload_photo(self):
        """Open upload dialog"""
        dialog = UploadDialog(self)
        if dialog.exec():
            filepath, airport, model, airline, reg, isim = dialog.get_data()
            
            if not filepath:
                QMessageBox.warning(self, "No File", "Please select a photo")
                return
            
            if not all([airport, model, airline, reg, isim]):
                QMessageBox.warning(self, "Incomplete", "Please fill all fields")
                return
            
            metadata = {
                "airport": airport,
                "model": model,
                "airline": airline,
                "reg": reg,
                "photographer": isim
            }
            
            if self.supabase_service:
                # Upload to Supabase
                self.status_label.setText("Uploading to Supabase...")
                QApplication.processEvents()
                
                try:
                    photo_id = self.supabase_service.upload_photo(filepath, metadata)
                    if photo_id:
                        self.upload_status_label.setText(f"✓ Uploaded to Cloud (ID: {photo_id[:8]}...)")
                        self.upload_status_label.setStyleSheet("color: #10b981; margin-top: 25px; font-weight: 600;")
                        QMessageBox.information(self, "Success", f"Photo uploaded to Cloud successfully! ✅\n\nIt will be reviewed by a screener.")
                    else:
                        QMessageBox.critical(self, "Error", "Failed to upload to Cloud")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Could not upload to Cloud: {str(e)}")
            else:
                # Save locally (fallback)
                try:
                    filename = os.path.basename(filepath)
                    dest_path = PENDING_FOLDER / filename
                    
                    # Copy photo
                    shutil.copy2(filepath, dest_path)
                    
                    # Create metadata
                    meta_content = f"{filename}|{airport}|{model}|{airline}|{reg}|{isim}"
                    meta_file = PENDING_FOLDER / (filename + ".txt")
                    with open(meta_file, "w", encoding="utf-8") as f:
                        f.write(meta_content)
                    
                    self.upload_status_label.setText(f"✓ Saved locally: {filename}")
                    self.upload_status_label.setStyleSheet("color: #64748b; margin-top: 25px;")
                    QMessageBox.information(self, "Success", f"Photo '{filename}' saved locally.\n\nConnect to Cloud to sync with server.")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Could not save photo: {str(e)}")
    
    def screener_login(self):
        """Show screener login dialog"""
        password, ok = QInputDialog.getText(
            self, "Screener Login", "Enter screener password:", 
            QLineEdit.EchoMode.Password
        )
        
        if ok and password == SCREENER_PASSWORD:
            if self.screener_window is None:
                self.screener_window = ScreenerPanel(self, self.supabase_service)
            self.screener_window.show()
            self.screener_window.raise_()
            self.screener_window.activateWindow()
        elif ok:
            QMessageBox.warning(self, "Access Denied", "Incorrect password")
    
    def show_gallery(self):
        """Show gallery window"""
        if self.gallery_window is None:
            self.gallery_window = GalleryWindow(self, self.supabase_service)
        self.gallery_window.show()
        self.gallery_window.raise_()
        self.gallery_window.activateWindow()
        self.gallery_window.load_airports()


def main():
    """Main entry point"""
    # Set application properties
    QApplication.setApplicationName("Sky Gallery")
    QApplication.setOrganizationName("Sky Gallery")
    QApplication.setApplicationVersion("1.0.0")
    
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern, cross-platform style
    
    # Set application icon if available
    try:
        icon_path = Path(__file__).parent / "Elegant cover image  (1).png"
        if icon_path.exists():
            from PyQt6.QtGui import QIcon
            app.setWindowIcon(QIcon(str(icon_path)))
    except:
        pass  # Icon not critical
    
    window = SkyGalleryApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
