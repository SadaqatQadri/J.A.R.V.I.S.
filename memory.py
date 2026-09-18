import sqlite3 

conn = sqlite3.connect("jarvis_memory.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS memory (
    id INTEGER PRIMARY KEY,
    topic TEXT, 
    content TEXT
)''')

conn.commit()
print("JARVIS memory database created successfully.")

cursor.execute("INSERT INTO memory (topic, content) VALUES (?, ?)",
               ("user_name", "Sadaqat"))
conn.commit()   
print("Memory saved. ")

cursor.execute("SELECT * FROM memory")
rows = cursor.fetchall()
for row in rows:
    print(row)  

def get_last_briefing_data():
    cursor.execute("SELECT content FROM memory WHERE topic = 'last_briefing_date'")
    result = cursor.fetchone()
    return result[0] if result else None

def set_last_briefing_date(date_str):
    cursor.execute("DELETE FROM memory WHERE topic = 'last_briefing_date'")
    cursor.execute("INSERT INTO memory (topic, content) VALUES (?, ?)", ("last_briefing_date", date_str))
    conn.commit()