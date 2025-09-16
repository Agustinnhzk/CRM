import sqlite3

def crear_base():
    conn = sqlite3.connect("crm.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas_fijas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            tarea TEXT NOT NULL,
            completada INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()

crear_base()
