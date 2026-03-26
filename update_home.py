import re

with open('app.py', 'r') as f:
    content = f.read()

# Find the home route and replace it
home_start = content.find('@app.route("/")\ndef home():')
if home_start != -1:
    home_end = content.find('@app.route("/members")')
    
    new_home = '''@app.route("/")
def home():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>JK Bank Pensioners Association</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <style>
            body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
            .container { max-width: 800px; margin: auto; background: white; padding: 20px; border-radius: 15px; box-shadow: 0 5px 15px rgba(0,0,0,0.2); }
            h1 { color: #333; text-align: center; border-bottom: 2px solid #667eea; padding-bottom: 10px; }
            .stats { display: flex; justify-content: space-around; margin: 20px 0; text-align: center; }
            .stat-card { background: #f8f9fa; padding: 15px; border-radius: 10px; flex: 1; margin: 0 5px; }
            .stat-number { font-size: 24px; font-weight: bold; color: #667eea; }
            .stat-label { font-size: 12px; color: #666; }
            .buttons { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin: 20px 0; }
            .btn { display: block; padding: 12px; background: #667eea; color: white; text-decoration: none; border-radius: 8px; text-align: center; font-weight: bold; transition: transform 0.2s; }
            .btn:hover { transform: translateY(-2px); background: #5a67d8; }
            .btn-secondary { background: #48bb78; }
            .btn-warning { background: #ed8936; }
            .footer { text-align: center; margin-top: 20px; font-size: 12px; color: #666; border-top: 1px solid #eee; padding-top: 15px; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏦 JK Bank Pensioners Association Kashmir</h1>
            <div class="stats">
                <div class="stat-card">
                    <div class="stat-number">1441</div>
                    <div class="stat-label">Total Members</div>
                </div>
                <div class="stat-card">
                    <div class="stat-number">910</div>
                    <div class="stat-label">Family Protection</div>
                </div>
            </div>
            <div class="buttons">
                <a href="/members" class="btn">🔍 Search Members</a>
                <a href="/family-protection" class="btn">👨‍👩‍👧‍👦 Family Protection</a>
                <a href="/gallery" class="btn btn-secondary">📸 Photo Gallery</a>
                <a href="/documents" class="btn btn-secondary">📄 Documents</a>
                <a href="/membership-form" class="btn btn-secondary">📝 Membership Form</a>
                <a href="/applications" class="btn btn-secondary">📋 Applications</a>
                <a href="/trust-members" class="btn btn-warning">⭐ Trust Members</a>
                <a href="/contact" class="btn btn-warning">📞 Contact Us</a>
                <a href="/admin" class="btn" style="background:#dc3545;">🔐 Admin Login</a>
            </div>
            <div class="footer">
                <p>Serving Since 2017 | Unity • Service • Welfare</p>
                <p>Office: Zaldagar Srinagar | Monday & Wednesday 11 AM - 2 PM</p>
            </div>
        </div>
    </body>
    </html>
    """
'''
    
    content = content[:home_start] + new_home + content[home_end:]
    
    with open('app.py', 'w') as f:
        f.write(content)
    print("✅ Home page updated with more buttons")
else:
    print("Could not find home route")
