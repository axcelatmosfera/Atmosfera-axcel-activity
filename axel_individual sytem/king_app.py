from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from werkzeug.security import generate_password_hash, check_password_hash


app = Flask(__name__)
app.secret_key = '12345676'

def db_conn():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="axel"
    )

@app.route('/')
def root():
    return redirect(url_for('user_login'))

@app.route('/signup', methods=['GET', 'POST'])
def user_signup():
    if request.method == 'POST':
        data = (
            request.form['fullname'],
            request.form['email'],
            request.form['phone'],
            request.form['address'],
            request.form['username'],
            generate_password_hash(request.form['password'])
        )
        conn = db_conn()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (fullname, email, phone, address, username, password) VALUES (%s, %s, %s, %s, %s, %s)", data)
        conn.commit()
        conn.close()
        flash("Signup successful! Please login.", "success")
        return redirect(url_for('user_login'))
    return render_template('user_register.html')

@app.route('/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = db_conn()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password'], password):
            session['id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('boss_dashboard'))
        else:
            flash("Invalid credentials.", "danger")
    return render_template('user_login.html')

@app.route('/dashboard')
def boss_dashboard():
    if 'id' not in session:
        return redirect(url_for('user_login'))
    conn = db_conn()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM employee_data")
    employees = cursor.fetchall()
    conn.close()
    return render_template('boss_dashboard.html', employees=employees)

@app.route('/add', methods=['GET', 'POST'])
def add_worker():
    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['position'],
            request.form['department'],
            request.form['contact']
        )
        conn = db_conn()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO employee_data (name, position, department, contact) VALUES (%s, %s, %s, %s)", data)
        conn.commit()
        conn.close()
        flash("Employee added.", "success")
        return redirect(url_for('boss_dashboard'))
    return render_template('add_worker.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_worker(id):
    conn = db_conn()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        data = (
            request.form['name'],
            request.form['position'],
            request.form['department'],
            request.form['contact'],
            id
        )
        cursor.execute("UPDATE employee_data SET name=%s, position=%s, department=%s, contact=%s WHERE id=%s", data)
        conn.commit()
        conn.close()
        flash("Employee updated.", "info")
        return redirect(url_for('boss_dashboard'))

    cursor.execute("SELECT * FROM employee_data WHERE id=%s", (id,))
    emp = cursor.fetchone()
    conn.close()
    return render_template('edit_worker.html', emp=emp)

@app.route('/delete/<int:id>')
def delete_worker(id):
    conn = db_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM employee_data WHERE id=%s", (id,))
    conn.commit()
    conn.close()
    flash("Employee deleted.", "warning")
    return redirect(url_for('boss_dashboard'))

@app.route('/logout')
def logout_user():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for('user_login'))

if __name__ == '__main__':
    app.run(debug=True)
