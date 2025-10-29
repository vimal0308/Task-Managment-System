from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "task_secret_123"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
        if user:
            session['user_id'] = user['id']
            session['role'] = user['role']
            if user['role'] == 'admin':
                return redirect('/admin')
            else:
                return redirect('/employee')
        else:
            return "Invalid username or password"
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        existing = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()

        if existing:
            return "Username already exists. Try another."

        
        conn.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                     (username, password, 'employee'))
        conn.commit()
        conn.close()
        return redirect('/')
    return render_template('register.html')


@app.route('/admin')
def admin_dashboard():
    if 'role' in session and session['role'] == 'admin':
        conn = get_db()
        tasks = conn.execute("SELECT tasks.*, users.username FROM tasks JOIN users ON users.id = tasks.assigned_to").fetchall()
        employees = conn.execute("SELECT * FROM users WHERE role='employee'").fetchall()
        return render_template('admin_dashboard.html', tasks=tasks, employees=employees)
    return redirect('/')

@app.route('/create_task', methods=['POST'])
def create_task():
    if 'role' in session and session['role'] == 'admin':
        title = request.form['title']
        description = request.form['description']
        assigned_to = request.form['assigned_to']
        conn = get_db()
        conn.execute("INSERT INTO tasks (title, description, assigned_to, status, created_at) VALUES (?, ?, ?, ?, ?)",
                     (title, description, assigned_to, 'Pending', datetime.now()))
        conn.commit()
        return redirect('/admin')
    return redirect('/')

@app.route('/employee')
def employee_dashboard():
    if 'role' in session and session['role'] == 'employee':
        conn = get_db()
        tasks = conn.execute("SELECT * FROM tasks WHERE assigned_to=?", (session['user_id'],)).fetchall()
        return render_template('employee_dashboard.html', tasks=tasks)
    return redirect('/')


@app.route('/update_task/<int:task_id>', methods=['POST'])
def update_task(task_id):
    status = request.form['status']
    remark = request.form['remark']
    conn = get_db()
    conn.execute("UPDATE tasks SET status=?, remark=? WHERE id=?", (status, remark, task_id))
    conn.commit()
    return redirect('/employee')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)
