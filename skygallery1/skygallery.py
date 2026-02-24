import sqlite3
import getpass
from werkzeug.security import generate_password_hash, check_password_hash
from pydrive2.auth import GoogleAuth
from pydrive2.drive import GoogleDrive

gauth = GoogleAuth()
gauth.LoadClientConfigFile("C:/Users/arvin/Desktop/JP/skygallery1/client_secrets.json")
gauth.LocalWebserverAuth()
drive = GoogleDrive(gauth)

# ------------------ DATABASE ------------------
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    is_admin INTEGER DEFAULT 0
)""")

cursor.execute("""CREATE TABLE IF NOT EXISTS photos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    filename TEXT,
    drive_id TEXT,
    approved INTEGER DEFAULT 0,
    user_id INTEGER
)""")
conn.commit()

# ------------------ GOOGLE DRIVE ------------------




# ------------------ FUNCTIONS ------------------
def register():
    username = input("Kullanıcı adı: ")
    password = getpass.getpass("Şifre: ")
    hashed = generate_password_hash(password)
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, hashed))
        conn.commit()
        print("Kayıt başarılı!")
    except:
        print("Bu kullanıcı adı zaten var.")

def login():
    username = input("Kullanıcı adı: ")
    password = getpass.getpass("Şifre: ")
    cursor.execute("SELECT id, password, is_admin FROM users WHERE username=?", (username,))
    user = cursor.fetchone()
    if user and check_password_hash(user[1], password):
        print("Giriş başarılı!")
        return {"id": user[0], "is_admin": user[2]}
    else:
        print("Hatalı giriş.")
        return None

def upload(user):
    filename = input("Yüklenecek dosya adı (ör: ucak.jpg): ")
    try:
        gfile = drive.CreateFile({'title': filename})
        gfile.SetContentFile(filename)
        gfile.Upload()
        cursor.execute("INSERT INTO photos (filename, drive_id, user_id) VALUES (?,?,?)",
                       (filename, gfile['id'], user['id']))
        conn.commit()
        print("Fotoğraf yüklendi, admin onayı bekleniyor.")
    except Exception as e:
        print("Yükleme hatası:", e)

def list_photos():
    cursor.execute("SELECT filename, drive_id FROM photos WHERE approved=1")
    photos = cursor.fetchall()
    print("\n--- Onaylı Fotoğraflar ---")
    for p in photos:
        print(f"{p[0]} -> https://drive.google.com/uc?id={p[1]}")

def admin_panel():
    cursor.execute("SELECT id, filename, drive_id FROM photos WHERE approved=0")
    photos = cursor.fetchall()
    print("\n--- Admin Paneli ---")
    for p in photos:
        print(f"{p[0]}: {p[1]} -> https://drive.google.com/uc?id={p[2]}")
    choice = input("Onaylamak istediğiniz fotoğraf ID (boş bırak çıkış): ")
    if choice:
        cursor.execute("UPDATE photos SET approved=1 WHERE id=?", (choice,))
        conn.commit()
        print("Fotoğraf onaylandı.")


# ------------------ MAIN LOOP ------------------
def main():
    print("JetPhotos Clone CLI")
    while True:
        print("\n1- Kayıt Ol\n2- Giriş Yap\n3- Çıkış")
        choice = input("Seçim: ")
        if choice == "1":
            register()
        elif choice == "2":
            user = login()
            if user:
                while True:
                    if user['is_admin']:
                        print("\n1- Fotoğraf Listele\n2- Admin Paneli\n3- Çıkış")
                        c = input("Seçim: ")
                        if c == "1": list_photos()
                        elif c == "2": admin_panel()
                        else: break
                    else:
                        print("\n1- Fotoğraf Yükle\n2- Fotoğraf Listele\n3- Çıkış")
                        c = input("Seçim: ")
                        if c == "1": upload(user)
                        elif c == "2": list_photos()
                        else: break
        else:
            break

if __name__ == "__main__":
    main()


    