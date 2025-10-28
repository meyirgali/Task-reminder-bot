import sqlite3

# База құру функциясы
def init_db():
    conn = sqlite3.connect("tasks.db")  # tasks.db файлын ашады немесе жасайды
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        task TEXT,
        time TEXT
    )
    """)
    conn.commit()
    conn.close()

# Жаңа тапсырма қосу функциясы
def add_task(user_id: int, task: str, time: str):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("INSERT INTO tasks (user_id, task, time) VALUES (?, ?, ?)", (user_id, task, time))
    conn.commit()
    conn.close()

def get_tasks(user_id: int):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("SELECT id, task, time FROM tasks WHERE user_id = ?", (user_id,))
    tasks = cur.fetchall()
    conn.close()
    return tasks


def delete_task(task_id: int, user_id: int):
    conn = sqlite3.connect("tasks.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
    conn.commit()
    conn.close()
