import sqlite3
def init_db():
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS files 
                      (id INTEGER PRIMARY KEY, filename TEXT, status TEXT)''')
    conn.commit()
    conn.close()
def save_file_record(filename):
    conn = sqlite3.connect('data.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO files (filename, status) VALUES (?, ?)", (filename, 'uploaded'))
    conn.commit()
    conn.close()