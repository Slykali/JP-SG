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

from googleapiclient.discovery import build
from google.oauth2 import service_account

SCOPES = ['https://www.googleapis.com/auth/drive']
SERVICE_ACCOUNT_FILE = 'SkyGallery/skygallery1.json'
PARENT_FOLDER_ID = "1V-5BlFCJsLKd5IzJBJWOo2CxD3gUdY2B"

def authenticate():
    creds = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return creds

def upload_photo(file_path):
    creds = authenticate()
    service = build('drive', 'v3', credentials=creds)

    file_metadata = {
        'name' : "Demonstration",
        'parents' : [PARENT_FOLDER_ID]
    }

    file = service.files().create(
        body=file_metadata,
        media_body=file_path
    ).execute()

upload_photo("SkyGallery/1airserbia.jpg")




import dropbox

# Dropbox bağlantısı
dbx = dropbox.Dropbox("a695idhfb0fxkck")

def upload_to_dropbox(local_path, remote_path):
    """Dosyayı Dropbox'a yükle"""
    try:
        with open(local_path, "rb") as f:
            dbx.files_upload(f.read(), f"/{remote_path}")
        print(f"Dropbox Upload OK: {remote_path}")
    except Exception as e:
        print(f"Dropbox Upload Error: {e}")

def move_in_dropbox(src_path, dest_path):
    """Dropbox içinde dosyayı taşı"""
    try:
        dbx.files_move_v2(f"/{src_path}", f"/{dest_path}")
        print(f"Dropbox Move OK: {src_path} -> {dest_path}")
    except Exception as e:
        print(f"Dropbox Move Error: {e}")   

# Google Cloud Storage
#from google.cloud import storage

# Klasörler
PENDING_FOLDER = "pending"
ACCEPTED_FOLDER = "accepted"
REJECTED_FOLDER = "rejected"

for folder in [PENDING_FOLDER, ACCEPTED_FOLDER, REJECTED_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

SCREENER_PASSWORD = "ruhi123123"  # Screener şifresi
MAX_WIDTH, MAX_HEIGHT = 1280, 853

# Cloud Storage ayarları
BUCKET_NAME = "jetphotos-bucket"   # kendi bucket adını yaz
bucket = None
try:
    storage_client = storage.Client()
    bucket = storage_client.bucket(BUCKET_NAME)
except Exception as e:
    print(f"Cloud Storage Error: {e}")

def upload_to_cloud(local_path, remote_path):
    if bucket:
        try:
            blob = bucket.blob(remote_path)
            blob.upload_from_filename(local_path)
        except Exception as e:
            print(f"Upload Error: {e}")

def move_in_cloud(src_path, dest_path):
    if bucket:
        try:
            src_blob = bucket.blob(src_path)
            bucket.copy_blob(src_blob, bucket, dest_path)
            src_blob.delete()
        except Exception as e:
            print(f"Move Error: {e}")

class UploadDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Fotoğraf Yükle")
        layout = QFormLayout()

        self.isim = QLineEdit()

        self.airport = QComboBox()
        self.airport.setEditable(True)

        self.model = QComboBox()
        self.model.setEditable(True)

        self.airline = QComboBox()
        self.airline.setEditable(True)

        self.reg = QComboBox()
        self.reg.setEditable(True)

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
                # metadata dosyası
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

            airport_folder = os.path.join(ACCEPTED_FOLDER, airport)
            if not os.path.exists(airport_folder):
                os.makedirs(airport_folder)

            shutil.move(os.path.join(PENDING_FOLDER, filename), os.path.join(airport_folder, filename))
            shutil.move(meta_file, os.path.join(airport_folder, filename + ".txt"))

            move_in_cloud(f"pending/{filename}", f"accepted/{airport}/{filename}")
            move_in_cloud(f"pending/{filename}.txt", f"accepted/{airport}/{filename}.txt")

            QMessageBox.information(self, "Kabul", f"{filename} kabul edildi! ({airport})")
            self.list_widget.takeItem(self.list_widget.currentRow())
            self.preview_label.clear()
            self.info_label.clear()

    def reject_photo(self):
        selected = self.list_widget.currentItem()
        if selected:
            filename = selected.text()
            reasons = ["Kalitesiz fotoğraf", "Yanlış bilgi", "Uygun olmayan açı", "Çok düşük çözünürlük",
                       "Tekrar fotoğraf", "Ters ışık", "Kötü kompozisyon", "Kötü hava durumu"]
            reason, ok = QInputDialog.getItem(self, "Red Sebebi", "Sebep seçin:", reasons, 0, True)
            if ok and reason:
                meta_file = os.path.join(PENDING_FOLDER, filename + ".txt")
                if os.path.exists(meta_file):
                    with open(meta_file, "a") as f:
                        f.write(f"|Red Sebebi: {reason}")
                shutil.move(os.path.join(PENDING_FOLDER, filename), os.path.join(REJECTED_FOLDER, filename))
                shutil.move(meta_file, os.path.join(REJECTED_FOLDER, filename + ".txt"))

                move_in_cloud(f"pending/{filename}", f"rejected/{filename}")
                move_in_cloud(f"pending/{filename}.txt", f"rejected/{filename}.txt")

                QMessageBox.information(self, "Red", f"{filename} reddedildi! Sebep: {reason}")
                self.list_widget.takeItem(self.list_widget.currentRow())
                self.preview_label.clear()
                self.info_label.clear()

    def gallery_panel(self):
        self.gallery_window = QWidget()
        self.gallery_window.setWindowTitle("Galeri - Havaalanları")
        self.gallery_window.setGeometry(150, 100, 1600, 900)

        layout = QVBoxLayout()

        # Havaalanı listesi
        self.airport_list = QListWidget()
        airports = [d for d in os.listdir(ACCEPTED_FOLDER) if os.path.isdir(os.path.join(ACCEPTED_FOLDER, d))]
        self.airport_list.addItems(sorted(airports))
        self.airport_list.currentItemChanged.connect(self.show_airport_gallery)
        layout.addWidget(QLabel("Havaalanları:"))
        layout.addWidget(self.airport_list)

        self.gallery_window.setLayout(layout)
        self.gallery_window.show()

    def show_airport_gallery(self, current, previous):
        if current:
            airport = current.text()
            airport_folder = os.path.join(ACCEPTED_FOLDER, airport)

            self.airport_window = QWidget()
            self.airport_window.setWindowTitle(f"{airport} Galeri")
            self.airport_window.setGeometry(200, 120, 1600, 900)

            scroll = QScrollArea()
            scroll.setWidgetResizable(True)

            container = QWidget()
            layout = QVBoxLayout(container)

            photos = [f for f in os.listdir(airport_folder) if not f.endswith(".txt")]
            for photo in photos:
                label = QLabel()
                pixmap = QPixmap(os.path.join(airport_folder, photo))
                pixmap = pixmap.scaled(MAX_WIDTH, MAX_HEIGHT)
                label.setPixmap(pixmap)
                layout.addWidget(label)

                meta_file = os.path.join(airport_folder, photo + ".txt")
                if os.path.exists(meta_file):
                    with open(meta_file, "r") as f:
                        meta = f.read().strip().split("|")
                        if len(meta) >= 6:
                            info = (f"İsim: {meta[5]} | Tescil: {meta[4]} | "
                                    f"Havaalanı: {meta[1]} | Model: {meta[2]} | Firma: {meta[3]}")
                        else:
                            info = "Bilgi eksik veya hatalı format!"
                        layout.addWidget(QLabel(info))

            scroll.setWidget(container)
            main_layout = QVBoxLayout()
            main_layout.addWidget(scroll)
            self.airport_window.setLayout(main_layout)
            self.airport_window.show()



if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = JetPhotosApp()
    window.show()
    sys.exit(app.exec_())

    