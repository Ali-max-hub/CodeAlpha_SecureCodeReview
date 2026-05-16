from flask import Flask, request, render_template_string, session
import sqlite3

app = Flask(__name__)
app.secret_key = "hardcoded_secret_123"   # BAD: hardcoded secret

# Create a database with plaintext passwords
conn = sqlite3.connect('users.db')
conn.execute('''CREATE TABLE IF NOT EXISTS users 
                (id INTEGER PRIMARY KEY, username TEXT, password TEXT)''')
conn.execute("INSERT OR IGNORE INTO users (username, password) VALUES ('admin', 'admin123')")
conn.execute("INSERT OR IGNORE INTO users (username, password) VALUES ('alice', 'password')")
conn.commit()
conn.close()

login_form = '''
<form method="post">
    Username: <input name="username"><br>
    Password: <input name="password" type="password"><br>
    <input type="submit">
</form>
'''

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # VULNERABLE: SQL injection via string formatting
        conn = sqlite3.connect('users.db')
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        cursor = conn.execute(query)
        user = cursor.fetchone()
        conn.close()
        
        if user:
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
    app.run(debug=True)   # BAD: debug mode on in production