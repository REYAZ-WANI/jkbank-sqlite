from flask import Flask, render_template, request, jsonify, send_from_directory, redirect, url_for, session
import sqlite3
import os
import traceback
from datetime import datetime
from werkzeug.utils import secure_filename
import pandas as pd

app = Flask(__name__)
app.config['TEMPLATES_AUTO_RELOAD'] = True
app.secret_key = "supersecretkey"

# ==================== CONFIGURATION ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'members.db')

app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'static', 'uploads')
app.config['DOCUMENT_FOLDER'] = os.path.join(BASE_DIR, 'static', 'documents')
app.config['PHOTO_GALLERY_FOLDER'] = os.path.join(BASE_DIR, 'static', 'gallery')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}
app.config['ALLOWED_DOCUMENT_EXTENSIONS'] = {'pdf', 'doc', 'docx', 'xls', 'xlsx', 'txt'}
app.config['ALLOWED_GALLERY_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

ADMIN_USER = "Reyaz Wani"
ADMIN_PASS = "Reyaz@5748"

# Create folders
for folder in [app.config['UPLOAD_FOLDER'], app.config['DOCUMENT_FOLDER'], 
               app.config['PHOTO_GALLERY_FOLDER'], os.path.join(BASE_DIR, 'static', 'photos'),
               os.path.join(BASE_DIR, 'static', 'logo')]:
    os.makedirs(folder, exist_ok=True)

PHOTO_FOLDER = os.path.join(BASE_DIR, 'static', 'photos')

# ==================== DATABASE FUNCTIONS ====================
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Create all tables"""
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                CODE_NO TEXT UNIQUE,
                MEMBER_NO TEXT,
                FPP_NO TEXT,
                NAME TEXT,
                ADDRESS TEXT,
                MOBILE TEXT,
                CELL_NO TEXT
            );
            
            CREATE TABLE IF NOT EXISTS family_protection (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                CODE_NO TEXT UNIQUE,
                FPP_NO TEXT,
                NAME TEXT,
                CELL_NO TEXT,
                ADDRESS TEXT,
                DOR TEXT,
                NOMINATION TEXT,
                ZONE TEXT
            );
            
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                APPLICATION_ID TEXT UNIQUE,
                SUBMISSION_DATE TEXT,
                NAME TEXT,
                CODE_NO TEXT,
                ADDRESS TEXT,
                NOMINEE_NAME TEXT,
                RETIREMENT_DATE TEXT,
                ACCOUNT_NO TEXT,
                PHOTO_FILENAME TEXT,
                STATUS TEXT
            );
        ''')
        conn.commit()
    print("✅ Database tables created")

def import_from_excel():
    """Import data from Excel files to SQLite"""
    members_file = os.path.join(BASE_DIR, 'members.xlsx')
    fpp_file = os.path.join(BASE_DIR, 'DATA.xlsx')
    
    # Import members
    if os.path.exists(members_file):
        try:
            df = pd.read_excel(members_file, dtype=str)
            df = df.fillna('')
            print(f"📊 Members columns: {list(df.columns)}")
            
            with get_db() as conn:
                count = 0
                for _, row in df.iterrows():
                    code = str(row.get('CODE_NO', '')).strip()
                    if not code or code == 'nan':
                        continue
                    
                    code = code.zfill(6)
                    
                    # Get MEMBER_NO
                    member_no = ''
                    if 'MEMBER NO' in df.columns:
                        member_no = str(row.get('MEMBER NO', '')).strip()
                    elif 'MEMBER_NO' in df.columns:
                        member_no = str(row.get('MEMBER_NO', '')).strip()
                    
                    member_no = ''.join(filter(str.isdigit, member_no))
                    if not member_no or member_no == '0':
                        member_no = 'NOT AVAILABLE'
                    else:
                        member_no = member_no.zfill(6)
                    
                    # Get FPP_NO
                    fpp_no = ''
                    if 'FPP NO' in df.columns:
                        fpp_no = str(row.get('FPP NO', '')).strip()
                    elif 'FPP_NO' in df.columns:
                        fpp_no = str(row.get('FPP_NO', '')).strip()
                    
                    fpp_no = ''.join(filter(str.isdigit, fpp_no))
                    if not fpp_no or fpp_no == '0':
                        fpp_no = '000000'
                    else:
                        fpp_no = fpp_no.zfill(6)
                    
                    name = str(row.get('NAME', '')).upper()
                    address = str(row.get('ADDRESS', '')).upper()
                    
                    # Handle mobile
                    mobile = ''
                    if 'MOBILE NO' in df.columns:
                        mobile = str(row.get('MOBILE NO', '')).strip()
                    elif 'MOBILE' in df.columns:
                        mobile = str(row.get('MOBILE', '')).strip()
                    
                    if '.' in mobile:
                        mobile = mobile.split('.')[0]
                    mobile = ''.join(filter(str.isdigit, mobile))
                    if not mobile or mobile == '0':
                        mobile = 'NOT AVAILABLE'
                    
                    # Handle cell_no
                    cell_no = ''
                    if 'CELL NO' in df.columns:
                        cell_no = str(row.get('CELL NO', '')).strip()
                    elif 'CELL_NO' in df.columns:
                        cell_no = str(row.get('CELL_NO', '')).strip()
                    
                    cell_no = ''.join(filter(str.isdigit, cell_no))
                    if not cell_no or cell_no == '0':
                        cell_no = 'NOT AVAILABLE'
                    
                    conn.execute('''
                        INSERT OR REPLACE INTO members 
                        (CODE_NO, MEMBER_NO, FPP_NO, NAME, ADDRESS, MOBILE, CELL_NO)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (code, member_no, fpp_no, name, address, mobile, cell_no))
                    count += 1
                conn.commit()
            print(f"✅ Imported {count} members")
        except Exception as e:
            print(f"❌ Error importing members: {e}")
            traceback.print_exc()
    
    # Import family protection
    if os.path.exists(fpp_file):
        try:
            df = pd.read_excel(fpp_file, dtype=str)
            df = df.fillna('')
            print(f"📊 Family Protection columns: {list(df.columns)}")
            
            with get_db() as conn:
                count = 0
                for _, row in df.iterrows():
                    code = str(row.get('CODE_NO', '')).strip()
                    if not code or code == 'nan':
                        continue
                    
                    code = code.zfill(6)
                    
                    fpp_no = str(row.get('FPP_NO', '')).strip()
                    fpp_no = ''.join(filter(str.isdigit, fpp_no))
                    if not fpp_no or fpp_no == '0':
                        fpp_no = '000000'
                    else:
                        fpp_no = fpp_no.zfill(6)
                    
                    name = str(row.get('NAME', '')).upper()
                    
                    cell_no = str(row.get('CELL_NO', '')).strip()
                    cell_no = ''.join(filter(str.isdigit, cell_no))
                    if not cell_no or cell_no == '0':
                        cell_no = 'NOT AVAILABLE'
                    
                    address = str(row.get('ADDRESS', '')).upper()
                    dor = str(row.get('DOR', '')).strip()
                    nomination = str(row.get('NOMINATION', '')).strip()
                    zone = str(row.get('Zone', '')).upper()
                    
                    conn.execute('''
                        INSERT OR REPLACE INTO family_protection 
                        (CODE_NO, FPP_NO, NAME, CELL_NO, ADDRESS, DOR, NOMINATION, ZONE)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (code, fpp_no, name, cell_no, address, dor, nomination, zone))
                    count += 1
                conn.commit()
            print(f"✅ Imported {count} family protection records")
        except Exception as e:
            print(f"❌ Error importing family protection: {e}")
            traceback.print_exc()

# Initialize database on first run
if not os.path.exists(DB_PATH):
    print("📦 Creating new database...")
    init_db()
    import_from_excel()

# ==================== HELPER FUNCTIONS ====================
def find_photo(code):
    """Find photo for given code"""
    code_str = str(code).zfill(6)
    extensions = ['.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG']
    
    for ext in extensions:
        filename = f"{code_str}{ext}"
        filepath = os.path.join(PHOTO_FOLDER, filename)
        if os.path.exists(filepath):
            return filename
    
    try:
        code_without_zeros = str(int(code_str))
        for ext in extensions:
            filename = f"{code_without_zeros}{ext}"
            filepath = os.path.join(PHOTO_FOLDER, filename)
            if os.path.exists(filepath):
                return filename
    except:
        pass
    return None

def allowed_file(filename, allowed_set):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_set

def allowed_document_file(filename):
    return allowed_file(filename, app.config['ALLOWED_DOCUMENT_EXTENSIONS'])

def allowed_gallery_file(filename):
    return allowed_file(filename, app.config['ALLOWED_GALLERY_EXTENSIONS'])

def format_date_mmm_yyyy(date_str):
    if not date_str or date_str == "N/A":
        return "N/A"
    try:
        for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m/%d/%Y', '%d/%m/%Y']:
            try:
                date_obj = datetime.strptime(str(date_str).split()[0], fmt)
                return date_obj.strftime('%b-%Y').upper()
            except:
                continue
        return str(date_str)
    except:
        return str(date_str)

# ==================== CONTEXT PROCESSORS ====================
@app.context_processor
def utility_processor():
    return dict(os=os)

@app.context_processor
def inject_app():
    return dict(app=app)

@app.context_processor
def inject_gallery_info():
    try:
        gallery_folder = app.config['PHOTO_GALLERY_FOLDER']
        photo_count = len([f for f in os.listdir(gallery_folder) if allowed_gallery_file(f)]) if os.path.exists(gallery_folder) else 0
        return dict(gallery_photo_count=photo_count)
    except:
        return dict(gallery_photo_count=0)

@app.context_processor
def inject_logo():
    logo_path = os.path.join('static', 'logo')
    logo_url = None
    if os.path.exists(logo_path):
        logo_files = [f for f in os.listdir(logo_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.svg'))]
        if logo_files:
            logo_url = url_for('static', filename=f'logo/{logo_files[0]}')
    return dict(logo_url=logo_url)

# ==================== ROUTES ====================
@app.route("/")
def home():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM members")
        members_count = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM family_protection")
        family_count = cur.fetchone()[0]
    documents_count = len(os.listdir(app.config['DOCUMENT_FOLDER'])) if os.path.exists(app.config['DOCUMENT_FOLDER']) else 0
    return render_template("index.html", 
                         members_count=members_count,
                         family_count=family_count,
                         documents_count=documents_count)

@app.route("/members")
def members():
    return render_template("members.html")

@app.route("/family-protection")
def family_protection():
    return render_template("family_protection.html")

@app.route("/membership-form")
def membership_form():
    return render_template("membership_form.html")

@app.route("/applications")
def view_applications():
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM applications ORDER BY id DESC")
        rows = cur.fetchall()
        applications = [dict(row) for row in rows]
    return render_template("applications.html", applications=applications)

@app.route("/submit-membership", methods=['POST'])
def submit_membership():
    try:
        name = request.form.get('name', '').strip().upper()
        code_no = request.form.get('codeNo', '').strip()
        address = request.form.get('address', '').strip().upper()
        nominee_name = request.form.get('nomineeName', '').strip().upper()
        retirement_date = request.form.get('retirementDate', '').strip()
        account_number = request.form.get('accountNumber', '').strip()

        if not all([name, code_no, address, nominee_name, retirement_date, account_number]):
            return jsonify({'success': False, 'message': 'ALL FIELDS ARE REQUIRED'}), 400

        if not (code_no.isdigit() and len(code_no) <= 6):
            return jsonify({'success': False, 'message': 'CODE NO. MUST BE UP TO 6 DIGITS'}), 400
        code_no_formatted = code_no.zfill(6)

        if not (account_number.isdigit() and len(account_number) <= 16):
            return jsonify({'success': False, 'message': 'ACCOUNT NUMBER MUST BE UP TO 16 DIGITS'}), 400
        account_number_formatted = account_number.zfill(16)

        if retirement_date:
            try:
                day, month, year = retirement_date.split('-')
                month_names = ['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN',
                               'JUL', 'AUG', 'SEP', 'OCT', 'NOV', 'DEC']
                month_name = month_names[int(month)-1]
                retirement_date_formatted = f"{month_name}-{year}"
            except:
                return jsonify({'success': False, 'message': 'INVALID DATE FORMAT. USE DD-MM-YYYY'}), 400
        else:
            retirement_date_formatted = ""

        photo_filename = None
        if 'photo' in request.files:
            photo = request.files['photo']
            if photo and photo.filename:
                if allowed_file(photo.filename, app.config['ALLOWED_EXTENSIONS']):
                    ext = photo.filename.rsplit('.', 1)[1].lower()
                    photo_filename = f"{code_no_formatted}.{ext}"
                    photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
                    counter = 1
                    while os.path.exists(photo_path):
                        photo_filename = f"{code_no_formatted}_{counter}.{ext}"
                        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], photo_filename)
                        counter += 1
                    photo.save(photo_path)
                else:
                    return jsonify({'success': False, 'message': 'INVALID FILE TYPE'}), 400

        application_id = f"JKBP{datetime.now().strftime('%y%m%d')}{code_no_formatted}"
        submission_date = datetime.now().strftime('%d:%m:%y')

        with get_db() as conn:
            conn.execute('''
                INSERT INTO applications
                (APPLICATION_ID, SUBMISSION_DATE, NAME, CODE_NO, ADDRESS,
                 NOMINEE_NAME, RETIREMENT_DATE, ACCOUNT_NO, PHOTO_FILENAME, STATUS)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (application_id, submission_date, name, code_no_formatted, address,
                  nominee_name, retirement_date_formatted, account_number_formatted,
                  photo_filename, 'PENDING'))
            conn.commit()

        return jsonify({'success': True, 'message': 'APPLICATION SUBMITTED SUCCESSFULLY!', 
                       'application_id': application_id})
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return jsonify({'success': False, 'message': f'SERVER ERROR: {str(e)}'}), 500

@app.route("/search")
def search():
    try:
        query = request.args.get("query", "").strip().upper()
        if not query:
            return jsonify({"status": "error", "message": "PLEASE ENTER CODE NO OR NAME"})

        with get_db() as conn:
            cur = conn.cursor()
            # Get member from members table (which has MEMBER_NO)
            cur.execute('''
                SELECT * FROM members
                WHERE CODE_NO LIKE ? OR NAME LIKE ?
                LIMIT 1
            ''', (f"%{query}%", f"%{query}%"))
            row = cur.fetchone()
            
            if not row:
                return jsonify({"status": "not found", "query": query})
            
            member = dict(row)
            code = member.get('CODE_NO')
            photo = find_photo(code)
            
            return jsonify({
                "status": "found",
                "code": code,
                "name": member.get('NAME', 'N/A'),
                "address": member.get('ADDRESS', 'N/A'),
                "mobile": member.get('MOBILE', 'NOT AVAILABLE'),
                "member no": member.get('MEMBER_NO', 'NOT AVAILABLE'),
                "fpp_no": member.get('FPP_NO', 'NOT AVAILABLE'),
                "photo": f"/static/photos/{photo}" if photo else None,
                "total_found": 1
            })
    except Exception as e:
        print(f"❌ ERROR IN SEARCH: {str(e)}")
        traceback.print_exc()
        return jsonify({"status": "error", "message": "SERVER ERROR OCCURRED"}), 500

@app.route("/search-family")
def search_family():
    try:
        query = request.args.get("query", "").strip().upper()
        if not query:
            return jsonify({"status": "error", "message": "PLEASE ENTER CODE NO"})

        with get_db() as conn:
            cur = conn.cursor()
            cur.execute('''
                SELECT * FROM family_protection
                WHERE CODE_NO LIKE ?
                LIMIT 1
            ''', (f"%{query}%",))
            row = cur.fetchone()
            
            if not row:
                return jsonify({"status": "not found", "query": query})
            
            member = dict(row)
            code = member.get('CODE_NO')
            photo = find_photo(code)
            
            return jsonify({
                "status": "found",
                "code": code,
                "name": member.get('NAME', 'N/A'),
                "fpp_no": member.get('FPP_NO', '000000'),
                "cell_no": member.get('CELL_NO', 'NOT AVAILABLE'),
                "address": member.get('ADDRESS', 'N/A'),
                "zone": member.get('ZONE', 'N/A'),
                "dor": format_date_mmm_yyyy(member.get('DOR', 'N/A')),
                "photo": f"/static/photos/{photo}" if photo else None
            })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/member/<code>")
def member_details(code):
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute('''
            SELECT * FROM members WHERE CODE_NO = ?
        ''', (code,))
        row = cur.fetchone()
        if not row:
            return "Member not found", 404
        member = dict(row)
    
    photo = find_photo(code)
    member['photo_url'] = f"/static/photos/{photo}" if photo else None
    
    if member.get('MEMBER_NO') in [None, '000000', '']:
        member['MEMBER_NO'] = 'NOT AVAILABLE'
    if member.get('FPP_NO') in [None, '000000', '']:
        member['FPP_NO'] = 'NOT AVAILABLE'
    
    return render_template("member_details.html", member=member)

# ==================== ADMIN ROUTES ====================
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]
        if user == ADMIN_USER and pwd == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("upload_document"))
        else:
            return render_template("admin_login.html", error="Invalid Credentials")
    return render_template("admin_login.html")

@app.route("/upload", methods=["GET", "POST"])
def upload_document():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    if request.method == "POST":
        file = request.files["file"]
        if file and file.filename:
            if allowed_document_file(file.filename):
                filename = secure_filename(file.filename)
                name, ext = os.path.splitext(filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"{name}_{timestamp}{ext}"
                file.save(os.path.join(app.config["DOCUMENT_FOLDER"], filename))
                return render_template("upload.html", success="File Uploaded Successfully")
            else:
                return render_template("upload.html", error="Invalid file type")
    return render_template("upload.html")

@app.route("/documents")
def documents():
    files = os.listdir(app.config["DOCUMENT_FOLDER"])
    files.sort(reverse=True)
    return render_template("documents.html", files=files)

@app.route("/download/<filename>")
def download_document(filename):
    return send_from_directory(app.config["DOCUMENT_FOLDER"], filename)

@app.route("/delete/<filename>", methods=["POST"])
def delete_document(filename):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))
    try:
        file_path = os.path.join(app.config["DOCUMENT_FOLDER"], filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return jsonify({"success": True})
        return jsonify({"success": False}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))

# ==================== GALLERY ROUTES ====================
@app.route("/gallery")
def photo_gallery():
    return render_template("gallery.html")

@app.route("/api/gallery/photos")
def get_gallery_photos():
    try:
        gallery_folder = app.config['PHOTO_GALLERY_FOLDER']
        photos = []
        if os.path.exists(gallery_folder):
            for filename in os.listdir(gallery_folder):
                if allowed_gallery_file(filename):
                    file_path = os.path.join(gallery_folder, filename)
                    stat = os.stat(file_path)
                    photos.append({
                        'filename': filename,
                        'url': f'/static/gallery/{filename}',
                        'uploaded': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M')
                    })
            photos.sort(key=lambda x: x['uploaded'], reverse=True)
        return jsonify({'success': True, 'photos': photos})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route("/gallery/upload", methods=['POST'])
def upload_gallery_photo():
    if not session.get("admin"):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    try:
        if 'photos' not in request.files:
            return jsonify({'success': False, 'message': 'No photos'}), 400
        files = request.files.getlist('photos')
        uploaded = []
        for file in files:
            if file and allowed_gallery_file(file.filename):
                filename = secure_filename(file.filename)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                name, ext = os.path.splitext(filename)
                new_name = f"{name}_{timestamp}{ext}"
                file.save(os.path.join(app.config['PHOTO_GALLERY_FOLDER'], new_name))
                uploaded.append(new_name)
        return jsonify({'success': True, 'uploaded': uploaded})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route("/gallery/delete/<filename>", methods=['POST'])
def delete_gallery_photo(filename):
    if not session.get("admin"):
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    try:
        file_path = os.path.join(app.config['PHOTO_GALLERY_FOLDER'], filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return jsonify({'success': True})
        return jsonify({'success': False}), 404
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route("/contact")
def contact():
    return render_template("placeholder.html", page_name="CONTACT")

@app.route("/trust-members")
def trust_members():
    return render_template("placeholder.html", page_name="TRUST MEMBERS")

@app.route("/error")
def error():
    return render_template("error.html", error=request.args.get('error', 'Unknown error'))

@app.route('/static/logo/<path:filename>')
def serve_logo(filename):
    return send_from_directory('static/logo', filename)

@app.route('/static/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory('static/uploads', filename)

# ==================== APPLICATION VARIABLE ====================
application = app

# ==================== RUN ====================
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🚀 JK BANK PENSIONERS APP (SQLite Version)")
    print("="*60)
    
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM members")
        members = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM family_protection")
        family = cur.fetchone()[0]
        print(f"📊 Members: {members}")
        print(f"📊 Family Protection: {family}")
    
    print("="*60 + "\n")
    app.run(debug=False)

@app.route("/download-applications")
def download_applications():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    try:
        import pandas as pd
        from io import BytesIO
        from flask import send_file
        from openpyxl.utils import get_column_letter
        from openpyxl.styles import Alignment, Font
        
        with get_db() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM applications ORDER BY id DESC")
            rows = cur.fetchall()
            apps = [dict(row) for row in rows]
        
        if not apps:
            return "No applications", 404
        
        df = pd.DataFrame(apps)
        
        # Format CODE_NO to 6 digits with leading zeros
        if 'CODE_NO' in df.columns:
            df['CODE_NO'] = df['CODE_NO'].apply(lambda x: str(x).zfill(6) if x and x != 'None' else '')
        
        # Format ACCOUNT_NO to 16 digits with leading zeros
        if 'ACCOUNT_NO' in df.columns:
            df['ACCOUNT_NO'] = df['ACCOUNT_NO'].apply(lambda x: str(x).zfill(16) if x and x != 'None' else '')
        
        # Convert text columns to uppercase
        for col in ['NAME', 'ADDRESS', 'NOMINEE_NAME', 'STATUS']:
            if col in df.columns:
                df[col] = df[col].apply(lambda x: str(x).upper() if x else '')
        
        # Rename columns
        df = df.rename(columns={
            'APPLICATION_ID': 'Application ID',
            'SUBMISSION_DATE': 'Submission Date',
            'NAME': 'Name',
            'CODE_NO': 'Code No',
            'ADDRESS': 'Address',
            'NOMINEE_NAME': 'Nominee Name',
            'RETIREMENT_DATE': 'Retirement Date',
            'ACCOUNT_NO': 'Account No',
            'STATUS': 'Status'
        })
        
        # Select and order columns
        display_columns = ['Application ID', 'Submission Date', 'Name', 'Code No', 
                          'Address', 'Nominee Name', 'Retirement Date', 'Account No', 'Status']
        df = df[[col for col in display_columns if col in df.columns]]
        
        # Create Excel file with auto-fit columns
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Applications', index=False)
            
            # Auto-fit columns
            worksheet = writer.sheets['Applications']
            
            # Set header font and alignment
            header_font = Font(bold=True)
            for cell in worksheet[1]:
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            # Auto-fit all columns
            for column in worksheet.columns:
                max_length = 0
                column_letter = get_column_letter(column[0].column)
                for cell in column:
                    try:
                        if cell.value:
                            cell_length = len(str(cell.value))
                            if cell_length > max_length:
                                max_length = cell_length
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        output.seek(0)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return send_file(
            output, 
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True, 
            download_name=f"membership_applications_{timestamp}.xlsx"
        )
        
    except Exception as e:
        print(f"Error: {e}")
        return f"Error: {str(e)}", 500
