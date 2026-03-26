from flask import Flask, render_template, jsonify, request, redirect, url_for, session, send_from_directory
import sqlite3
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "supersecretkey"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'members.db')

app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['DOCUMENT_FOLDER'] = os.path.join(BASE_DIR, 'static', 'documents')
app.config['PHOTO_GALLERY_FOLDER'] = os.path.join(BASE_DIR, 'static', 'gallery')
PHOTO_FOLDER = os.path.join(BASE_DIR, 'static', 'photos')

ADMIN_USER = "Reyaz Wani"
ADMIN_PASS = "Reyaz@5748"

# Create folders
for folder in [app.config['UPLOAD_FOLDER'], app.config['DOCUMENT_FOLDER'], 
               app.config['PHOTO_GALLERY_FOLDER'], PHOTO_FOLDER,
               os.path.join(BASE_DIR, 'static', 'logo')]:
    os.makedirs(folder, exist_ok=True)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def find_photo(code):
    code_str = str(code).zfill(6)
    for ext in ['.jpg', '.jpeg', '.png']:
        path = os.path.join(PHOTO_FOLDER, code_str + ext)
        if os.path.exists(path):
            return code_str + ext
    return None

def format_date_mmm_yyyy(date_str):
    if not date_str or date_str == "N/A":
        return "N/A"
    try:
        if ' ' in str(date_str):
            date_str = str(date_str).split(' ')[0]
        for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%d/%m/%Y']:
            try:
                date_obj = datetime.strptime(date_str, fmt)
                return date_obj.strftime('%b-%Y').upper()
            except:
                continue
        return date_str
    except:
        return date_str

@app.route("/")
def home():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM members")
        members = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM family_protection")
        family = cur.fetchone()[0]
    return render_template("index.html", members_count=members, family_count=family, documents_count=0)

@app.route("/members")
def members():
    return render_template("members.html")

@app.route("/family-protection")
def family_protection():
    return render_template("family_protection.html")

@app.route("/gallery")
def gallery():
    return render_template("gallery.html")

@app.route("/documents")
def documents():
    doc_folder = app.config['DOCUMENT_FOLDER']
    files = os.listdir(doc_folder) if os.path.exists(doc_folder) else []
    files.sort(reverse=True)
    return render_template("documents.html", files=files, is_admin=session.get('admin', False))

@app.route("/download/<filename>")
def download_document(filename):
    return send_from_directory(app.config['DOCUMENT_FOLDER'], filename)

@app.route("/upload", methods=['GET', 'POST'])
def upload_document():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        file = request.files.get('file')
        if file and file.filename:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['DOCUMENT_FOLDER'], filename))
            return render_template("upload.html", success="File uploaded")
    return render_template("upload.html")

@app.route("/delete/<filename>", methods=['POST'])
def delete_document(filename):
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    file_path = os.path.join(app.config['DOCUMENT_FOLDER'], filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    return redirect(url_for('documents'))

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USER and request.form.get("password") == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("gallery"))
        return render_template("admin_login.html", error="Invalid")
    return render_template("admin_login.html")

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

@app.route("/search")
def search():
    query = request.args.get("query", "").strip().upper()
    if not query:
        return jsonify({"status": "error"})
    
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT m.*, f.MEMBER_NO, f.FPP_NO
            FROM members m
            LEFT JOIN family_protection f ON m.CODE_NO = f.CODE_NO
            WHERE m.CODE_NO LIKE ? OR m.NAME LIKE ?
            LIMIT 1
        """, (f"%{query}%", f"%{query}%"))
        row = cur.fetchone()
        
        if not row:
            return jsonify({"status": "not found"})
        
        member = dict(row)
        photo = find_photo(member.get('CODE_NO'))
        
        return jsonify({
            "status": "found",
            "code": member.get('CODE_NO'),
            "name": member.get('NAME'),
            "address": member.get('ADDRESS'),
            "mobile": member.get('MOBILE'),
            "member no": member.get('MEMBER_NO', 'NOT AVAILABLE'),
            "fpp_no": member.get('FPP_NO', 'NOT AVAILABLE'),
            "photo": f"/static/photos/{photo}" if photo else None
        })

@app.route("/search-family")
def search_family():
    query = request.args.get("query", "").strip().upper()
    if not query:
        return jsonify({"status": "error"})
    
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM family_protection WHERE CODE_NO LIKE ? LIMIT 1", (f"%{query}%",))
        row = cur.fetchone()
        
        if not row:
            return jsonify({"status": "not found"})
        
        member = dict(row)
        photo = find_photo(member.get('CODE_NO'))
        
        return jsonify({
            "status": "found",
            "code": member.get('CODE_NO'),
            "name": member.get('NAME'),
            "member_no": member.get('MEMBER_NO', 'NOT AVAILABLE'),
            "fpp_no": member.get('FPP_NO', '000000'),
            "cell_no": member.get('CELL_NO', 'NOT AVAILABLE'),
            "address": member.get('ADDRESS', 'N/A'),
            "zone": member.get('ZONE', 'N/A'),
            "dor": format_date_mmm_yyyy(member.get('DOR', 'N/A')),
            "photo": f"/static/photos/{photo}" if photo else None
        })

@app.route("/api/gallery/photos")
def get_gallery_photos():
    gallery_folder = app.config['PHOTO_GALLERY_FOLDER']
    photos = []
    if os.path.exists(gallery_folder):
        for filename in os.listdir(gallery_folder):
            ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
            if ext in ['jpg', 'jpeg', 'png', 'gif', 'webp', 'jfif']:
                photos.append({
                    'filename': filename,
                    'url': f'/static/gallery/{filename}'
                })
    return jsonify({'success': True, 'photos': photos, 'count': len(photos)})

@app.route("/membership-form")
def membership_form():
    return render_template("membership_form.html")

@app.route("/applications")
def applications():
    return render_template("applications.html")

@app.route("/trust-members")
def trust_members():
    return render_template("trust_members.html")

@app.route("/contact")
def contact():
    return render_template("contact.html")

application = app

if __name__ == "__main__":
    app.run(debug=False)
