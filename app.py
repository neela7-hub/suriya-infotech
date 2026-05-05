from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect('database.db')

    conn.execute('''CREATE TABLE IF NOT EXISTS service(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jobDate TEXT,
        jobNumber TEXT,
        phone TEXT,
        customerName TEXT,
        address TEXT,
        productName TEXT,

        processor TEXT,
        motherboard TEXT,
        ram TEXT,
        hdd TEXT,
        snvs TEXT,

        callType TEXT,
        time TEXT,
        engineer TEXT,
        materials TEXT,
        warranty TEXT,
        outdoor TEXT,
        amount TEXT,
        delivery TEXT,
        remark TEXT,

        antivirus TEXT,
        install_date TEXT,
        expiry_date TEXT
    )''')

    conn.execute('''CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )''')

    conn.execute("INSERT OR REPLACE INTO users (id, username, password, role) VALUES (1,'Suriyainfotech','suriya@123','admin')")

    conn.commit()
    conn.close()

init_db()

# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        user = conn.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        ).fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/dashboard')
        else:
            return "Invalid Login"

    return render_template('login.html')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------------- FORM ----------------
@app.route('/')
def form():
    if 'user' not in session:
        return redirect('/login')
    return render_template('form.html')


# ---------------- ADD ----------------
@app.route('/add', methods=['POST'])
def add():
    if 'user' not in session:
        return redirect('/login')

    data = request.form
    conn = sqlite3.connect('database.db')

    conn.execute('''INSERT INTO service 
    (jobDate, jobNumber, phone, customerName, address, productName,
    processor, motherboard, ram, hdd, snvs,
    callType, time, engineer, materials, warranty, outdoor, amount, delivery, remark,
    antivirus, install_date, expiry_date)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',

    (data['jobDate'], data['jobNumber'], data['phone'], data['customerName'],
     data['address'], data['productName'],
     data['processor'], data['motherboard'], data['ram'], data['hdd'], data['snvs'],
     data['callType'], data['time'], data['engineer'], data['materials'],
     data['warranty'], data['outdoor'], data['amount'], data['delivery'], data['remark'],
     data['antivirus'], data['install_date'], data['expiry_date']))

    conn.commit()
    conn.close()

    return redirect('/dashboard')


# ---------------- DASHBOARD ----------------
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')

    if request.method == 'POST':
        search = request.form['search']
        data = conn.execute("""
            SELECT * FROM service 
            WHERE phone LIKE ? OR customerName LIKE ? OR jobNumber LIKE ?
        """, ('%'+search+'%', '%'+search+'%', '%'+search+'%')).fetchall()
    else:
        data = conn.execute("SELECT * FROM service").fetchall()

    conn.close()

    return render_template('dashboard.html', data=data)


# ---------------- EDIT ----------------
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')

    if request.method == 'POST':
        data = request.form

        conn.execute('''UPDATE service SET
        jobDate=?, jobNumber=?, phone=?, customerName=?, address=?, productName=?,
        processor=?, motherboard=?, ram=?, hdd=?, snvs=?,
        callType=?, time=?, engineer=?, materials=?, warranty=?, outdoor=?, amount=?, delivery=?, remark=?,
        antivirus=?, install_date=?, expiry_date=?
        WHERE id=?''',

        (data['jobDate'], data['jobNumber'], data['phone'], data['customerName'],
         data['address'], data['productName'],
         data['processor'], data['motherboard'], data['ram'], data['hdd'], data['snvs'],
         data['callType'], data['time'], data['engineer'], data['materials'],
         data['warranty'], data['outdoor'], data['amount'], data['delivery'], data['remark'],
         data['antivirus'], data['install_date'], data['expiry_date'], id))

        conn.commit()
        conn.close()
        return redirect('/dashboard')

    data = conn.execute("SELECT * FROM service WHERE id=?", (id,)).fetchone()
    conn.close()

    return render_template('edit.html', data=data)


# ---------------- DELETE ----------------
@app.route('/delete/<int:id>')
def delete(id):
    if 'user' not in session:
        return redirect('/login')

    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM service WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect('/dashboard')


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run()