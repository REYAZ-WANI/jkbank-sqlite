from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, session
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
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['DOCUMENT_FOLDER'], exist_ok=True)
os.makedirs(app.config['PHOTO_GALLERY_FOLDER'], exist_ok=True)
os.makedirs(PHOTO_FOLDER, exist_ok=True)
os.makedirs(os.path.join(BASE_DIR, 'static', 'logo'), exist_ok=True)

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

@app.route("/")
def home():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM members")
        members = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM family_protection")
        family = cur.fetchone()[0]
    return render_template("index.html", members_count=members, family_count=family)

@app.route("/members")
def members():
    return render_template("members.html")

@app.route("/family-protection")
def family_protection():
    return render_template("family_protection.html")

@app.route("/gallery")
def gallery():
    return render_template("gallery.html")

@app.route("/membership-form")
def membership_form():
    return render_template("membership_form.html")

@app.route("/applications")
def applications():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM applications ORDER BY id DESC")
        rows = cur.fetchall()
    return render_template("applications.html", applications=[dict(r) for r in rows])

@app.route("/contact")
def contact():
    return render_template("placeholder.html", page_name="CONTACT")

@app.route("/trust-members")
def trust_members():
    return render_template("placeholder.html", page_name="TRUST MEMBERS")

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form["username"] == ADMIN_USER and request.form["password"] == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("upload_document"))
        return render_template("admin_login.html", error="Invalid Credentials")
    return render_template("admin_login.html")

@app.route("/upload", methods=["GET", "POST"])
def upload_document():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    if request.method == "POST":
        file = request.files.get("file")
        if file and file.filename:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['DOCUMENT_FOLDER'], filename))
            return render_template("upload.html", success="Uploaded")
    return render_template("upload.html")

@app.route("/documents")
def documents():
    files = os.listdir(app.config['DOCUMENT_FOLDER'])
    files.sort(reverse=True)
    return render_template("documents.html", files=files)

@app.route("/download/<filename>")
def download_document(filename):
    return send_from_directory(app.config['DOCUMENT_FOLDER'], filename)

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))

@app.route("/search")
def search():
    query = request.args.get("query", "").strip().upper()
    if not query:
        return jsonify({"status": "error", "message": "Enter code or name"})
    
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
            "dor": member.get('DOR', 'N/A'),
            "photo": f"/static/photos/{photo}" if photo else None
        })

@app.route("/member/<code>")
def member_details(code):
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT m.*, f.MEMBER_NO, f.FPP_NO
            FROM members m
            LEFT JOIN family_protection f ON m.CODE_NO = f.CODE_NO
            WHERE m.CODE_NO = ?
        """, (code,))
        row = cur.fetchone()
        if not row:
            return "Member not found", 404
        member = dict(row)
    
    photo = find_photo(code)
    member['photo_url'] = f"/static/photos/{photo}" if photo else None
    return render_template("member_details.html", member=member)

@app.route('/static/logo/<path:filename>')
def serve_logo(filename):
    return send_from_directory('static/logo', filename)

@app.route('/static/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory('static/uploads', filename)

application = app

if __name__ == "__main__":
    app.run(debug=False)
