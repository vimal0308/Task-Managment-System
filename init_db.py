import sqlite3
conn = sqlite3.connect("database.db")
conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
conn.execute("CREATE TABLE tasks (id INTEGER PRIMARY KEY, title TEXT, description TEXT, assigned_to INTEGER, status TEXT, remark TEXT, created_at TEXT)")
conn.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
conn.commit()
conn.close()
print("Database and tables created successfully!")
