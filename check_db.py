
import sqlite3
import os

def check_db(db_name):
    if not os.path.exists(db_name):
        print(f"{db_name} does not exist")
        return
    
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print(f"Tables in {db_name}: {tables}")
        
        for table in tables:
            table_name = table[0]
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            print(f"  Columns in {table_name}: {[col[1] for col in columns]}")
            
        conn.close()
    except Exception as e:
        print(f"Error checking {db_name}: {e}")

check_db('db.sqlite3')
check_db('attendence.db')

