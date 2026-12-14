# db.py - Kết nối MySQL. Cả ứng dụng chỉ dùng 1 hàm run() này để làm việc với CSDL.
import mysql.connector

# Sửa user/password cho đúng với MySQL trên máy của bạn
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",          # <-- điền mật khẩu MySQL của bạn vào đây
    "database": "hotel_db",
    "charset": "utf8mb4",
}


def run(sql, params=(), fetch=False):
    """Chạy 1 câu SQL.
    - fetch=True  : dùng cho SELECT, trả về danh sách các dòng.
    - fetch=False : dùng cho INSERT/UPDATE/DELETE, tự commit, trả về id vừa thêm.
    """
    conn = mysql.connector.connect(**DB_CONFIG)
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        if fetch:
            return cur.fetchall()
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()
