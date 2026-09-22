import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jarvis_memory.db")

conn = sqlite3.connect(DB_PATH, check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS memory (
    id INTEGER PRIMARY KEY,
    topic TEXT, 
    content TEXT
)''')
conn.commit()

def set_memory(topic, content):
    cursor.execute("DELETE FROM memory WHERE topic = ?", (topic,))
    cursor.execute("INSERT INTO memory (topic, content) VALUES (?, ?)", (topic, content))
    conn.commit()

def get_memory(topic):
    cursor.execute("SELECT content FROM memory WHERE topic = ?", (topic,))
    result = cursor.fetchone()
    return result[0] if result else None

def get_last_briefing_data():
    return get_memory("last_briefing_date")

def set_last_briefing_date(date_str):
    set_memory("last_briefing_date", date_str)

set_memory("user_name", "Sadaqat")