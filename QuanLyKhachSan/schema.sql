-- ============================================================
-- schema.sql : Tạo CSDL cho ứng dụng quản lý đặt phòng khách sạn
-- Cách chạy: mysql -u root -p < schema.sql
--            (hoặc mở file này trong MySQL Workbench rồi bấm Execute)
-- ============================================================

CREATE DATABASE IF NOT EXISTS hotel_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE hotel_db;

DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS rooms;
DROP TABLE IF EXISTS users;

-- Bảng người dùng (đăng nhập + phân quyền)
CREATE TABLE users (
  id        INT AUTO_INCREMENT PRIMARY KEY,
  username  VARCHAR(50) NOT NULL UNIQUE,
  password  VARCHAR(64) NOT NULL,        -- mật khẩu đã mã hóa SHA-256
  role      VARCHAR(10) NOT NULL         -- 'admin' hoặc 'staff'
);

-- Bảng phòng
CREATE TABLE rooms (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  room_number  VARCHAR(10) NOT NULL UNIQUE,
  room_type    VARCHAR(30) NOT NULL,
  price        DECIMAL(12,0) NOT NULL    -- giá mỗi đêm (VND)
);

-- Bảng khách hàng
CREATE TABLE customers (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  full_name  VARCHAR(100) NOT NULL,
  phone      VARCHAR(15),
  id_card    VARCHAR(20)
);

-- Bảng đặt phòng (nối khách hàng với phòng)
CREATE TABLE bookings (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  customer_id  INT NOT NULL,
  room_id      INT NOT NULL,
  check_in     DATE NOT NULL,
  check_out    DATE NOT NULL,
  total        DECIMAL(14,0) NOT NULL,   -- tổng tiền = số đêm x giá phòng
  status       VARCHAR(20) NOT NULL DEFAULT 'Đã đặt',
  FOREIGN KEY (customer_id) REFERENCES customers(id),
  FOREIGN KEY (room_id) REFERENCES rooms(id)
);

-- ===== Dữ liệu mẫu =====
-- Tài khoản: admin / admin123  và  staff / staff123
INSERT INTO users (username, password, role) VALUES
  ('admin', '240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9', 'admin'),
  ('staff', '10176e7b7b24d317acfcf8d2064cfd2f24e154f7b5a96603077d5ef813d6a6b6', 'staff');

INSERT INTO rooms (room_number, room_type, price) VALUES
  ('101', 'Standard', 500000),
  ('102', 'Deluxe',   800000),
  ('201', 'Suite',   1500000);

INSERT INTO customers (full_name, phone, id_card) VALUES
  ('Nguyễn Văn An', '0901234567', '001200000001'),
  ('Trần Thị Bình', '0912345678', '001200000002'),
  ('Lê Hoàng Cường', '0987654321', '001200000003');

INSERT INTO bookings (customer_id, room_id, check_in, check_out, total, status) VALUES
  (1, 1, '2026-10-05', '2026-10-07', 1000000, 'Đã trả phòng'),
  (2, 2, '2026-11-10', '2026-11-13', 2400000, 'Đã trả phòng'),
  (3, 3, '2026-12-01', '2026-12-03', 3000000, 'Đã trả phòng'),
  (1, 2, '2026-12-10', '2026-12-12', 1600000, 'Đã đặt'),
  (2, 1, '2026-12-05', '2026-12-06',  500000, 'Đã hủy');
