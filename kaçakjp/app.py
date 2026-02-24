# app.py
import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Klasör Yolları: jp.py'nin olduğu 'real' klasörüne işaret ediyoruz
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'real'))
PENDING_FOLDER = os.path.join(BASE_DIR, "pending")
ACCEPTED_FOLDER = os.path.join(BASE_DIR, "accepted")

# Klasörlerin varlığından emin ol
for folder in [PENDING_FOLDER, ACCEPTED_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_file():
    if "photo" not in request.files:
        return "Dosya seçilmedi", 400
    
    file = request.files["photo"]
    if file.filename == "":
        return "Dosya ismi boş", 400

    if file:
        filename = secure_filename(file.filename)
        save_path = os.path.join(PENDING_FOLDER, filename)
        file.save(save_path)

        # Metadata (jp.py'nin okuyabileceği formatta .txt dosyası oluştur)
        airport = request.form.get("airport")
        model = request.form.get("model")
        airline = request.form.get("airline")
        reg = request.form.get("reg")
        isim = request.form.get("isim")

        # Format: filename|airport|model|airline|reg|isim
        meta_content = f"{filename}|{airport}|{model}|{airline}|{reg}|{isim}"
        with open(os.path.join(PENDING_FOLDER, filename + ".txt"), "w") as f:
            f.write(meta_content)

        return redirect(url_for("index", success=1))

@app.route("/gallery")
def gallery():
    # Accepted klasörünü tara
    photos = []
    for root, dirs, files in os.walk(ACCEPTED_FOLDER):
        for f in files:
            if f.lower().endswith(('.png', '.jpg', '.jpeg')):
                # URL için göreceli yol
                rel_path = os.path.relpath(os.path.join(root, f), ACCEPTED_FOLDER)
                
                # Metadata oku
                meta_file = os.path.join(root, f + ".txt")
                meta_data = {}
                if os.path.exists(meta_file):
                    with open(meta_file, "r") as mf:
                        parts = mf.read().strip().split("|")
                        if len(parts) >= 6:
                            meta_data = {
                                "airport": parts[1],
                                "model": parts[2],
                                "airline": parts[3],
                                "reg": parts[4],
                                "isim": parts[5]
                            }
                
                photos.append({
                    "url": url_for('serve_image', filename=rel_path),
                    "meta": meta_data
                })
    return render_template("gallery.html", photos=photos)

@app.route("/images/<path:filename>")
def serve_image(filename):
    return send_from_directory(ACCEPTED_FOLDER, filename)

if __name__ == "__main__":
    app.run(debug=True, port=5000)