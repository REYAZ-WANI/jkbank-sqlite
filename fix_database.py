import sqlite3
import os
import pandas as pd

DB_PATH = 'members.db'

# Delete old database if exists
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print("✅ Old database deleted")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Create members table
cursor.execute('''
    CREATE TABLE members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        CODE_NO TEXT UNIQUE,
        MEMBER_NO TEXT,
        FPP_NO TEXT,
        NAME TEXT,
        ADDRESS TEXT,
        MOBILE TEXT,
        CELL_NO TEXT
    )
''')

# Create family_protection table
cursor.execute('''
    CREATE TABLE family_protection (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        CODE_NO TEXT UNIQUE,
        FPP_NO TEXT,
        NAME TEXT,
        CELL_NO TEXT,
        ADDRESS TEXT,
        DOR TEXT,
        NOMINATION TEXT,
        ZONE TEXT
    )
''')

# Create applications table
cursor.execute('''
    CREATE TABLE applications (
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
    )
''')

conn.commit()
print("✅ Database tables created")

# Import members
if os.path.exists('members.xlsx'):
    df = pd.read_excel('members.xlsx', dtype=str)
    df = df.fillna('')
    count = 0
    for _, row in df.iterrows():
        code = str(row.get('CODE_NO', '')).strip()
        if not code or code == 'nan':
            continue
        code = code.zfill(6)
        
        member_no = str(row.get('MEMBER NO', '')).strip()
        member_no = ''.join(filter(str.isdigit, member_no))
        if not member_no or member_no == '0':
            member_no = 'NOT AVAILABLE'
        else:
            member_no = member_no.zfill(6)
        
        name = str(row.get('NAME', '')).upper()
        address = str(row.get('ADDRESS', '')).upper()
        
        cursor.execute('''
            INSERT OR REPLACE INTO members (CODE_NO, MEMBER_NO, NAME, ADDRESS)
            VALUES (?, ?, ?, ?)
        ''', (code, member_no, name, address))
        count += 1
    conn.commit()
    print(f"✅ Imported {count} members")

conn.close()
print("✅ Database setup complete!")
