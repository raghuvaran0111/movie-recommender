import sqlite3
import pandas as pd

# Load CSV
movies = pd.read_csv("movies.csv")

conn = sqlite3.connect("movies.db")
cursor = conn.cursor()

# Create movies table
cursor.execute("""
CREATE TABLE IF NOT EXISTS movies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    overview TEXT
)
""")

# Create admin table
cursor.execute("""
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

# Insert movies (only if empty)
cursor.execute("SELECT COUNT(*) FROM movies")
if cursor.fetchone()[0] == 0:
    for _, row in movies.iterrows():
        cursor.execute(
            "INSERT INTO movies (title, overview) VALUES (?, ?)",
            (row["title"], row["overview"])
        )

# Insert default admin (only if not exists)
cursor.execute("SELECT COUNT(*) FROM admin")
if cursor.fetchone()[0] == 0:
    cursor.execute(
        "INSERT INTO admin (username, password) VALUES (?, ?)",
        ("admin", "admin123")
    )

conn.commit()
conn.close()

print("Database initialized with admin and movies!")