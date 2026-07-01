#!/usr/bin/env python3
"""
SQLite 迁移脚本：为 users 表添加 openid 列
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "property_mgmt.db")

def migrate():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 检查 openid 列是否已存在
    cursor.execute("PRAGMA table_info(users)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if "openid" in columns:
        print("[migrate] openid 列已存在，跳过")
    else:
        cursor.execute("ALTER TABLE users ADD COLUMN openid VARCHAR(100)")
        cursor.execute("CREATE UNIQUE INDEX ix_users_openid ON users(openid)")
        conn.commit()
        print("[migrate] 已添加 openid 列并创建唯一索引")
    
    conn.close()

if __name__ == "__main__":
    migrate()
