import sys
import csv
import json
import sqlite3
import urllib.request
from pathlib import Path

def init_memory_db(db_path="project_memory.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            task_name TEXT NOT NULL,
            details TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def search_memory(project_name, db_path="project_memory.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT task_name, details FROM memory 
        WHERE project_name LIKE ?
    """, (f"%{project_name}%",))
    results = cursor.fetchall()
    conn.close()
    return results

def main():
    if len(sys.argv) < 2:
        print("استخدام غير صحيح. الطريقة:")
        print("python main.py <اسم_المشروع>")
        sys.exit(1)

    project_query = sys.argv[1]
    db_file = "project_memory.db"
    
    print(f"جاري البحث في ذاكرة المشروع عن: {project_query}...")
    results = search_memory(project_query, db_file)

    if not results:
        print("لا توجد سجلات سابقة مسجلة لهذا المشروع. سيتم البدء من الصفر.")
    else:
        print("\nتم العثور على شغل سابق، جاري استكماله:")
        print("-" * 40)
        for idx, (task, details) in enumerate(results, 1):
            print(f"{idx}. المهام: {task}")
            print(f"   التفاصيل: {details}")
            print("-" * 40)

if __name__ == "__main__":
    main()


import os
import sqlite3
import subprocess
