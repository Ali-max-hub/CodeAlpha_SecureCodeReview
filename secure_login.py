import os
import sqlite3
import bcrypt
from flask import Flask, request, render_template_string, session, g

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', os.urandom(24))

def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect('users.db')
    return db

# Initialize database with hashed passwords
with app.app_context():
    db = get_db()
    db.execute('''CREATE TABLE IF NOT EXISTS users 
                  (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT)''')
    
    # Hash passwords using bcrypt
    admin_hash = bcrypt.hashpw(b'admin123', bcrypt.gensalt())
    alice_hash = bcrypt.hashpw(b'password', bcrypt.gensalt())
    
    db.execute("INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)", ('admin', admin_hash))
    db.execute("INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)", ('alice', alice_hash))
    db.commit()

login_form = '''
<form method="post">
    Username: <input name="username" maxlength="50"><br>
    Password: <input name="password" type="password" maxlength="100"><br>
    <input type="submit">
</form>
'''

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        # Input validation
        if not username or not password:
            return "Username and password required. <a href='/'>Try again</a>"
        if len(username) > 50 or len(password) > 100:
            return "Input too long. <a href='/'>Try again</a>"
        
        # Parameterized query prevents SQL injection
        db = get_db()
        cur = db.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
        row = cur.fetchone()
        
        if row and bcrypt.checkpw(password.encode('utf-8'), row[0]):
            session['user'] = username
            return f"Welcome {username}! <a href='/logout'>Logout</a>"
        else:
            return "Login failed. <a href='/'>Try again</a>"
    return render_template_string(login_form)

@app.route('/logout')
def logout():
    session.pop('user', None)
    return "Logged out. <a href='/'>Login again</a>"

if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode)