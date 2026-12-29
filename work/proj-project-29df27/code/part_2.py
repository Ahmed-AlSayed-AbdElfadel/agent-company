import sqlite3
import json
import os

def read_project_memory(db_path="project_memory.db", search_query=""):
    """
    تفحص المشاريع السابقة وتستخرج المخرجات المفيدة المطابقة للبحث لإدراجها في سياق الطلب الحالي.
    تعمل بدون أخطاء حتى لو لم تكن قاعدة البيانات أو الجدول موجودين.
    """
    projects = []
    if not os.path.exists(db_path):
        return projects
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT name, sqlite_version() FROM sqlite_master WHERE type='table' AND name='projects';"
        )
        if not cursor.fetchone():
            conn.close()
            return projects
            
        if search_query:
            query = "SELECT project_id, title, output_data, timestamp FROM projects WHERE title LIKE ? OR output_data LIKE ? ORDER BY timestamp DESC"
            cursor.execute(query, (f"%{search_query}%", f"%{search_query}%"))
        else:
            query = "SELECT project_id, title, output_data, timestamp FROM projects ORDER BY timestamp DESC"
            cursor.execute(query)
            
        rows = cursor.fetchall()
        for row in rows:
            project = {
                "project_id": row[0],
                "title": row[1],
                "output_data": json.loads(row[2]) if row[2] else {},
                "timestamp": row[3]
            }
            projects.append(project)
            
        conn.close()
    except Exception as e:
        pass
        
    return projects
