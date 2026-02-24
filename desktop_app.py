#!/usr/bin/env python3
"""
JetPhotos Desktop Application
Cross-platform desktop app for photo submission and review
"""

import sys
import os
import shutil
from pathlib import Path
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog, QMessageBox, QLineEdit, QFormLayout,
    QDialog, QListWidget, QInputDialog, QScrollArea, QComboBox, QGridLayout,
    QTextEdit, QSplitter
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt, QSize
from PIL import Image

# Application directories
BASE_DIR = Path(__file__).parent
PENDING_FOLDER = BASE_DIR / "pending"
ACCEPTED_FOLDER = BASE_DIR / "accepted"
REJECTED_FOLDER = BASE_DIR / "rejected"

# Create folders if they don't exist
for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER]:
    folder.mkdir(exist_ok=True)

# Configuration
SCREENER_PASSWORD = "ruhi123123"  # Change this in production
MAX_WIDTH, MAX_HEIGHT = 1280, 853


class UploadDialog(QDialog):
    """Dialog for uploading photos with metadata"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Upload Photo")
        self.setMinimumWidth(400)
        
        layout = QFormLayout()
        layout.setSpacing(12)
        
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
        self.ok_btn = QPushButton("Upload")
        self.ok_btn.setDefault(True)
        self.ok_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(self.ok_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
        self.setLayout(layout)
        self.filepath = None
        self.populate_comboboxes()
    
    def populate_comboboxes(self):
        """Populate comboboxes with existing values from accepted photos"""
        airports, models, airlines, regs = set(), set(), set(), set()
        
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
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Screener Panel")
        self.setGeometry(100, 100, 1400, 900)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        
        # Splitter for resizable panels
        splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # Left panel: Photo list
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        
        list_label = QLabel("Pending Photos")
        list_label.setFont(QFont("Arial", 12, QFont.Weight.Bold))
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
        self.preview_label.setMinimumSize(MAX_WIDTH, MAX_HEIGHT)
        self.preview_label.setStyleSheet("border: 1px solid #ccc; background: #f5f5f5;")
        right_layout.addWidget(self.preview_label)
        
        # Info
        self.info_label = QLabel("No photo selected")
        self.info_label.setWordWrap(True)
        self.info_label.setStyleSheet("padding: 10px; background: #f9f9f9; border: 1px solid #ddd;")
        right_layout.addWidget(self.info_label)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        accept_btn = QPushButton("✓ Accept")
        accept_btn.setStyleSheet("background: #4CAF50; color: white; font-weight: bold; padding: 10px;")
        accept_btn.clicked.connect(self.accept_photo)
        btn_layout.addWidget(accept_btn)
        
        reject_btn = QPushButton("✗ Reject")
        reject_btn.setStyleSheet("background: #f44336; color: white; font-weight: bold; padding: 10px;")
        reject_btn.clicked.connect(self.reject_photo)
        btn_layout.addWidget(reject_btn)
        
        right_layout.addLayout(btn_layout)
        
        splitter.addWidget(right_panel)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        main_layout.addWidget(splitter)
        
        self.refresh_list()
    
    def refresh_list(self):
        """Refresh the pending photos list"""
        self.list_widget.clear()
        if PENDING_FOLDER.exists():
            photos = [f.name for f in PENDING_FOLDER.iterdir() 
                     if f.is_file() and f.suffix.lower() in ['.jpg', '.jpeg', '.png']]
            self.list_widget.addItems(sorted(photos))
    
    def show_preview(self, current, previous):
        """Show preview of selected photo"""
        if current:
            filename = current.text()
            filepath = PENDING_FOLDER / filename
            
            if filepath.exists():
                pixmap = QPixmap(str(filepath))
                if not pixmap.isNull():
                    scaled = pixmap.scaled(
                        QSize(MAX_WIDTH, MAX_HEIGHT),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    self.preview_label.setPixmap(scaled)
            
            # Show metadata
            meta_file = PENDING_FOLDER / (filename + ".txt")
            if meta_file.exists():
                try:
                    with open(meta_file, "r", encoding="utf-8") as f:
                        meta = f.read().strip().split("|")
                        if len(meta) >= 6:
                            info = (
                                f"<b>Photographer:</b> {meta[5]}<br>"
                                f"<b>Airport:</b> {meta[1]}<br>"
                                f"<b>Model:</b> {meta[2]}<br>"
                                f"<b>Airline:</b> {meta[3]}<br>"
                                f"<b>Registration:</b> {meta[4]}"
                            )
                        else:
                            info = "Metadata incomplete"
                    self.info_label.setText(info)
                except:
                    self.info_label.setText("Could not read metadata")
            else:
                self.info_label.setText("No metadata found")
    
    def accept_photo(self):
        """Accept the selected photo"""
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a photo first")
            return
        
        filename = selected.text()
        meta_file = PENDING_FOLDER / (filename + ".txt")
        
        # Determine airport folder
        airport = "GENEL"
        if meta_file.exists():
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    meta = f.read().strip().split("|")
                    if len(meta) >= 2 and meta[1]:
                        airport = meta[1]
            except:
                pass
        
        airport_folder = ACCEPTED_FOLDER / airport
        airport_folder.mkdir(parents=True, exist_ok=True)
        
        # Move files
        try:
            shutil.move(str(PENDING_FOLDER / filename), str(airport_folder / filename))
            if meta_file.exists():
                shutil.move(str(meta_file), str(airport_folder / (filename + ".txt")))
            
            QMessageBox.information(self, "Accepted", f"{filename} accepted and moved to {airport}")
            self.refresh_list()
            self.preview_label.clear()
            self.info_label.setText("No photo selected")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not accept photo: {str(e)}")
    
    def reject_photo(self):
        """Reject the selected photo"""
        selected = self.list_widget.currentItem()
        if not selected:
            QMessageBox.warning(self, "No Selection", "Please select a photo first")
            return
        
        filename = selected.text()
        reasons = [
            "Poor quality",
            "Wrong information",
            "Bad angle",
            "Low resolution",
            "Duplicate photo",
            "Backlit",
            "Poor composition",
            "Bad weather"
        ]
        
        reason, ok = QInputDialog.getItem(self, "Rejection Reason", "Select reason:", reasons, 0, False)
        if ok and reason:
            meta_file = PENDING_FOLDER / (filename + ".txt")
            
            # Add rejection reason to metadata
            if meta_file.exists():
                try:
                    with open(meta_file, "a", encoding="utf-8") as f:
                        f.write(f"|Rejection: {reason}")
                except:
                    pass
            
            # Move to rejected folder
            try:
                REJECTED_FOLDER.mkdir(exist_ok=True)
                shutil.move(str(PENDING_FOLDER / filename), str(REJECTED_FOLDER / filename))
                if meta_file.exists():
                    shutil.move(str(meta_file), str(REJECTED_FOLDER / (filename + ".txt")))
                
                QMessageBox.information(self, "Rejected", f"{filename} rejected. Reason: {reason}")
                self.refresh_list()
                self.preview_label.clear()
                self.info_label.setText("No photo selected")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not reject photo: {str(e)}")


class GalleryWindow(QMainWindow):
    """Gallery window to browse accepted photos"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Photo Gallery")
        self.setGeometry(100, 100, 1200, 800)
        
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
        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        scroll.setWidget(self.scroll_widget)
        layout.addWidget(scroll)
        
        self.load_airports()
    
    def load_airports(self):
        """Load list of airports"""
        self.airport_list.clear()
        if ACCEPTED_FOLDER.exists():
            airports = [d.name for d in ACCEPTED_FOLDER.iterdir() if d.is_dir()]
            self.airport_list.addItems(sorted(airports))
    
    def show_airport_photos(self, current, previous):
        """Show photos for selected airport"""
        # Clear previous photos
        for i in reversed(range(self.scroll_layout.count())):
            self.scroll_layout.itemAt(i).widget().setParent(None)
        
        if current:
            airport = current.text()
            airport_folder = ACCEPTED_FOLDER / airport
            
            if airport_folder.exists():
                photos = [f for f in airport_folder.iterdir() 
                         if f.is_file() and f.suffix.lower() in ['.jpg', '.jpeg', '.png']]
                
                for photo_file in sorted(photos):
                    # Photo
                    photo_label = QLabel()
                    pixmap = QPixmap(str(photo_file))
                    if not pixmap.isNull():
                        scaled = pixmap.scaled(
                            QSize(MAX_WIDTH, MAX_HEIGHT),
                            Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation
                        )
                        photo_label.setPixmap(scaled)
                        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        self.scroll_layout.addWidget(photo_label)
                    
                    # Metadata
                    meta_file = airport_folder / (photo_file.name + ".txt")
                    if meta_file.exists():
                        try:
                            with open(meta_file, "r", encoding="utf-8") as f:
                                meta = f.read().strip().split("|")
                                if len(meta) >= 6:
                                    info = (
                                        f"<b>Photographer:</b> {meta[5]} | "
                                        f"<b>Registration:</b> {meta[4]} | "
                                        f"<b>Model:</b> {meta[2]} | "
                                        f"<b>Airline:</b> {meta[3]}"
                                    )
                                else:
                                    info = "Metadata incomplete"
                        except:
                            info = "Could not read metadata"
                    else:
                        info = "No metadata"
                    
                    info_label = QLabel(info)
                    info_label.setWordWrap(True)
                    info_label.setStyleSheet("padding: 8px; background: #f9f9f9; margin-bottom: 20px;")
                    self.scroll_layout.addWidget(info_label)
                
                # Add spacer
                self.scroll_layout.addStretch()


class JetPhotosApp(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JetPhotos Desktop")
        self.setGeometry(200, 200, 600, 400)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Title
        title = QLabel("JetPhotos Desktop")
        title.setFont(QFont("Arial", 24, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        subtitle = QLabel("Aircraft Photo Management System")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666; margin-bottom: 30px;")
        layout.addWidget(subtitle)
        
        # Buttons
        self.upload_btn = QPushButton("📷 Upload Photo")
        self.upload_btn.setMinimumHeight(60)
        self.upload_btn.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.upload_btn.clicked.connect(self.upload_photo)
        layout.addWidget(self.upload_btn)
        
        self.screener_btn = QPushButton("👀 Screener Panel")
        self.screener_btn.setMinimumHeight(60)
        self.screener_btn.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.screener_btn.clicked.connect(self.screener_login)
        layout.addWidget(self.screener_btn)
        
        self.gallery_btn = QPushButton("🖼 Gallery")
        self.gallery_btn.setMinimumHeight(60)
        self.gallery_btn.setStyleSheet("font-size: 14px; font-weight: bold;")
        self.gallery_btn.clicked.connect(self.show_gallery)
        layout.addWidget(self.gallery_btn)
        
        # Status
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888; margin-top: 20px;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Store windows
        self.screener_window = None
        self.gallery_window = None
    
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
                
                self.status_label.setText(f"Photo uploaded: {filename}")
                QMessageBox.information(self, "Success", f"Photo '{filename}' uploaded successfully!\nIt will be reviewed by a screener.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not upload photo: {str(e)}")
    
    def screener_login(self):
        """Show screener login dialog"""
        password, ok = QInputDialog.getText(
            self, "Screener Login", "Enter screener password:", 
            QLineEdit.EchoMode.Password
        )
        
        if ok and password == SCREENER_PASSWORD:
            if self.screener_window is None:
                self.screener_window = ScreenerPanel(self)
            self.screener_window.show()
            self.screener_window.raise_()
            self.screener_window.activateWindow()
        elif ok:
            QMessageBox.warning(self, "Access Denied", "Incorrect password")
    
    def show_gallery(self):
        """Show gallery window"""
        if self.gallery_window is None:
            self.gallery_window = GalleryWindow(self)
        self.gallery_window.show()
        self.gallery_window.raise_()
        self.gallery_window.activateWindow()
        self.gallery_window.load_airports()


def main():
    """Main entry point"""
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Modern, cross-platform style
    
    window = JetPhotosApp()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
