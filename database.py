import sqlite3

conn = sqlite3.connect('exam.db')

cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    unit TEXT,
    difficulty TEXT,
    question TEXT
)
''')

conn.commit()
conn.close()

print("Database Created")