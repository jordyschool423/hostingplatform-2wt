import sqlite3

def initialize_db(db_path):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS deployments (
                    id INTEGER PRIMARY KEY,
                    student_id TEXT NOT NULL,
                    project_id TEXT NOT NULL,
                    pod_name TEXT NOT NULL UNIQUE,
                    port INTEGER NOT NULL UNIQUE,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(student_id,project_id),
                    CHECK (port BETWEEN 8000 AND 8999)
                    );"""
                )
    conn.commit()
    conn.close()