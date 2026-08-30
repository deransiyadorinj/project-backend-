"""
Quick database connection test
"""
import pymysql
import sys

print("Testing direct PyMySQL connection...")
try:
    conn = pymysql.connect(
        host='127.0.0.1',
        port=3306,
        user='root',
        password='$Libin2607',
        database='tamil_ji_holidays',
        charset='utf8mb4'
    )
    cursor = conn.cursor()
    cursor.execute("SHOW TABLES;")
    tables = cursor.fetchall()
    print(f"SUCCESS! Connected to tamil_ji_holidays")
    print(f"Tables found: {[t[0] for t in tables]}")
    conn.close()
    print("Connection closed successfully.")
except Exception as e:
    print(f"FAILED: {e}")
    sys.exit(1)
