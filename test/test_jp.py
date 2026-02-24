import sys
import os
import shutil
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QFileDialog,
    QMessageBox, QLineEdit, QFormLayout, QDialog, QListWidget, QHBoxLayout, QInputDialog,
    QScrollArea, QComboBox
)
from PyQt5.QtGui import QPixmap
from PIL import Image

# Google Cloud Storage
from google.cloud import storage

# Local fallback klasörler
PENDING_FOLDER = "pending"
ACCEPTED_FOLDER = "accepted"
REJECTED_FOLDER = "rejected"

for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

SCREENER_PASSWORD = "ruhi123"
MAX_WIDTH, MAX_HEIGHT = 1280, 853

# Cloud Storage ayarları
BUCKET_NAME = "jetphotos-bucket"   # kendi bucket adını yaz
storage_client = storage.Client()
bucket = storage_client.bucket(BUCKET_NAME)

def upload_to_cloud(local_path, remote_path):
    blob = bucket.blob(remote_path)
    blob.upload_from_filename(local_path)

def move_in_cloud(src_path, dest_path):
    src_blob = bucket.blob(src_path)
    bucket.copy_blob(src_blob, bucket, dest_path)
    src_blob.delete()

class UploadDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fotoğraf Yükle")
        layout = QFormLayout()

        self.isim = QLineEdit()
        self.airport = QComboBox(); self.airport.setEditable(True)
        self.model = QComboBox(); self.model.setEditable(True)
        self.airline = QComboBox(); self.airline.setEditable(True)
        self.reg = QComboBox(); self.reg.setEditable(True)

        layout.addRow("İsim", self.isim)
        layout.addRow("Havaalanı:", self.airport)
        layout.addRow("Uçak Modeli:", self.model)
        layout.addRow("Tescil:", self.reg)
        layout.addRow("Firma:", self.airline)

        self.file_btn = QPushButton("Fotoğraf Seç")
        self.file_btn.clicked.connect(self.select_file)
        layout.addRow(self.file_btn)

        self.ok_btn = QPushButton("Yükle")
        self.ok_btn.clicked.connect(self.accept)
        layout.addRow(self.ok_btn)

        self.setLayout(layout)
        self.filepath = None
        self.populate_comboboxes()

    def populate_comboboxes(self):
        airports, models, airlines, regs = set(), set(), set(), set()
        for root, dirs, files in os.walk(ACCEPTED_FOLDER):
            for f in files:
                if f.endswith(".txt"):
                    with open(os.path.join(root, f), "r") as file:
                        meta = file.read().strip().split("|")
                        if len(meta) >= 6:
                            airports.add(meta[1])
                            models.add(meta[2])
                            airlines.add(meta[3])
                            regs.add(meta[4])
        self.airport.addItems(sorted(airports))
        self.model.addItems(sorted(models))
        self.airline.addItems(sorted(airlines))
        self.reg.addItems(sorted(regs))

    def select_file(self):
        file, _ = QFileDialog.getOpenFileName(self, "Fotoğraf Seç", "", "Resimler (*.jpg *.png *.jpeg)")
        if file:
            img = Image.open(file)
            if img.width > MAX_WIDTH or img.height > MAX_HEIGHT:
                img = img.resize((MAX_WIDTH, MAX_HEIGHT))
                img.save(file)
            self.filepath = file

    def get_data(self):
        return self.filepath, self.airport.currentText(), self.model.currentText(), self.airline.currentText(), self.reg.currentText(), self.isim.text()
    
class JetPhotosApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Mini JetPhotos")
        self.setGeometry(100, 50, 1920, 1080)

        layout = QVBoxLayout()
        self.upload_btn = QPushButton("📷 Fotoğraf Yükle")
        self.upload_btn.setFixedHeight(60)
        self.upload_btn.clicked.connect(self.upload_photo)
        layout.addWidget(self.upload_btn)

        self.screener_btn = QPushButton("👀 Screener Paneli")
        self.screener_btn.setFixedHeight(60)
        self.screener_btn.clicked.connect(self.screener_login)
        layout.addWidget(self.screener_btn)

        self.gallery_btn = QPushButton("🖼 Galeri")
        self.gallery_btn.setFixedHeight(60)
        self.gallery_btn.clicked.connect(self.gallery_panel)
        layout.addWidget(self.gallery_btn)

        self.setLayout(layout)

    def upload_photo(self):
        dialog = UploadDialog()
        if dialog.exec_():
            filepath, airport, model, airline, reg, isim = dialog.get_data()
            if filepath:
                filename = os.path.basename(filepath)
                meta = f"{filename}|{airport}|{model}|{airline}|{reg}|{isim}"
                meta_file = os.path.join(PENDING_FOLDER, filename + ".txt")
                with open(meta_file, "w") as f:
                    f.write(meta)
                shutil.copy(filepath, os.path.join(PENDING_FOLDER, filename))

                # Cloud upload
                upload_to_cloud(filepath, f"pending/{filename}")
                upload_to_cloud(meta_file, f"pending/{filename}.txt")

                QMessageBox.information(self, "Başarılı", "Fotoğraf screener paneline gönderildi!")

    def screener_login(self):
        password, ok = QInputDialog.getText(self, "Şifre Girişi", "Screener şifresini girin:")
        if ok and password == SCREENER_PASSWORD:
            self.screener_panel()
        else:
            QMessageBox.warning(self, "Hatalı", "Yanlış şifre!")

    def screener_panel(self):
        self.screener_window = QWidget()
        self.screener_window.setWindowTitle("Screener Paneli")
        self.screener_window.setGeometry(150, 100, 1600, 900)

        layout = QVBoxLayout()
        self.list_widget = QListWidget()
        photos = [f for f in os.listdir(PENDING_FOLDER) if not f.endswith(".txt")]
        self.list_widget.addItems(photos)
        self.list_widget.currentItemChanged.connect(self.show_preview)
        layout.addWidget(self.list_widget)

        self.preview_label = QLabel("Fotoğraf Önizleme")
        self.preview_label.setFixedSize(MAX_WIDTH, MAX_HEIGHT)
        layout.addWidget(self.preview_label)

        self.info_label = QLabel("Bilgi: ")
        layout.addWidget(self.info_label)

        btn_layout = QHBoxLayout()
        accept_btn = QPushButton("✅ Kabul Et")
        accept_btn.setFixedHeight(50)
        accept_btn.clicked.connect(self.accept_photo)
        btn_layout.addWidget(accept_btn)

        reject_btn = QPushButton("❌ Reddet (Sebep Seç)")
        reject_btn.setFixedHeight(50)
        reject_btn.clicked.connect(self.reject_photo)
        btn_layout.addWidget(reject_btn)

        layout.addLayout(btn_layout)
        self.screener_window.setLayout(layout)
        self.screener_window.show()

    def show_preview(self, current, previous):
        if current:
            filename = current.text()
            pixmap = QPixmap(os.path.join(PENDING_FOLDER, filename))
            pixmap = pixmap.scaled(MAX_WIDTH, MAX_HEIGHT)
            self.preview_label.setPixmap(pixmap)

            meta_file = os.path.join(PENDING_FOLDER, filename + ".txt")
            if os.path.exists(meta_file):
                with open(meta_file, "r") as f:
                    meta = f.read().strip().split("|")
                    if len(meta) >= 6:
                        info = f"İsim: {meta[5]} | Havaalanı: {meta[1]} | Model: {meta[2]} | Firma: {meta[3]} | Tescil: {meta[4]}"
                    else:
                        info = "Bilgi eksik!"
                    self.info_label.setText(info)

    def accept_photo(self):
        selected = self.list_widget.currentItem()
        if selected:
            filename = selected.text()
            meta_file = os.path.join(PENDING_FOLDER, filename + ".txt")
            airport = "GENEL"
            if os.path.exists(meta_file):
                with open(meta_file, "r") as f:
                    meta = f.read().strip().split("|")
                    if len(meta) >= 2:
                        airport = meta[1]

            move_in_cloud(f"pending/{filename}", f"accepted/{airport}/{filename}")
            move_in_cloud(f"pending/{filename}.txt", f"accepted/{airport}/{filename}.txt")

            QMessageBox.information(self, "Kabul", f"{filename} kabul edildi! ({airport})")
            self.list_widget.takeItem(self.list_widget.currentRow())
            self.preview_label.clear()
            self.info_label.clear()


