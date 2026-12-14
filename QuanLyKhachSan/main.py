# main.py - Ứng dụng quản lý đặt phòng khách sạn (Python Tkinter + MySQL)
import hashlib
import json
import urllib.request
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import db

ROLE = ""      # quyền của người đang đăng nhập: "admin" hoặc "staff"
DS_TAI = []    # danh sách hàm "tải lại dữ liệu" của từng tab


# ===== Bước 3: Các hàm dùng chung (bảng, form, nút, ô tìm kiếm) =====
def tao_bang(cha, cot):
    """Tạo bảng hiển thị dữ liệu (Treeview) với các cột cho trước."""
    bang = ttk.Treeview(cha, columns=cot, show="headings", height=10)
    for c in cot:
        bang.heading(c, text=c)
        bang.column(c, width=120)
    bang.pack(fill="both", expand=True, padx=5, pady=5)
    return bang


def do_bang(bang, hang):
    """Xóa dữ liệu cũ rồi đổ danh sách dòng mới vào bảng. Cột đầu tiên (ID) được dùng làm iid."""
    for dong in bang.get_children():
        bang.delete(dong)
    for h in hang:
        bang.insert("", "end", iid=str(h[0]), values=h)


def tao_form(cha, nhan, lua_chon=None):
    """Tạo form nhập liệu. Nhãn nào có trong lua_chon thì dùng ô chọn (Combobox), còn lại là ô gõ chữ."""
    lua_chon = lua_chon or {}
    form = {}
    khung = tk.Frame(cha)
    khung.pack(padx=5, pady=5)
    for i, ten in enumerate(nhan):
        tk.Label(khung, text=ten).grid(row=i // 2, column=(i % 2) * 2, padx=5, pady=3, sticky="e")
        if ten in lua_chon:
            o = ttk.Combobox(khung, values=lua_chon[ten], width=28, state="readonly")
        else:
            o = tk.Entry(khung, width=30)
        o.grid(row=i // 2, column=(i % 2) * 2 + 1, padx=5, pady=3)
        form[ten] = o
    return form


def lay(form, ten):
    """Lấy chữ người dùng nhập trong 1 ô của form."""
    return form[ten].get().strip()


def gan(form, ten, gia_tri):
    """Điền giá trị vào 1 ô của form."""
    o = form[ten]
    if isinstance(o, ttk.Combobox):
        o.set(str(gia_tri))
    else:
        o.delete(0, "end")
        o.insert(0, str(gia_tri))


def xoa_trang(form):
    """Xóa trắng toàn bộ form."""
    for ten in form:
        gan(form, ten, "")


def bat_buoc(form, *ds_ten):
    """Báo lỗi nếu có ô bắt buộc bị bỏ trống."""
    for ten in ds_ten:
        if not lay(form, ten):
            raise ValueError("Chưa nhập: " + ten)


def dong_chon(bang):
    """Trả về ID của dòng đang chọn trong bảng, nếu chưa chọn thì báo lỗi."""
    if not bang.selection():
        raise ValueError("Hãy chọn một dòng trong bảng")
    return bang.selection()[0]


def tao_nut(cha, ds_nut):
    """Tạo 1 hàng nút bấm. ds_nut = [(tên nút, hàm xử lý), ...]. Trả về dict các nút."""
    khung = tk.Frame(cha)
    khung.pack(pady=3)
    nut = {}
    for ten, ham in ds_nut:
        n = tk.Button(khung, text=ten, width=10, command=ham)
        n.pack(side="left", padx=3)
        nut[ten] = n
    return nut


def tao_tim_kiem(cha, ham_tai):
    """Tạo ô tìm kiếm. Bấm Tìm thì gọi ham_tai (hàm này tự đọc chữ trong ô)."""
    khung = tk.Frame(cha)
    khung.pack(pady=5)
    tk.Label(khung, text="Tìm kiếm:").pack(side="left")
    o = tk.Entry(khung, width=30)
    o.pack(side="left", padx=5)
    tk.Button(khung, text="Tìm", command=ham_tai).pack(side="left")

    def tat_ca():
        o.delete(0, "end")
        ham_tai()

    tk.Button(khung, text="Tất cả", command=tat_ca).pack(side="left", padx=3)
    return o


def bao_loi(e):
    messagebox.showerror("Lỗi", str(e))


# ===== Bước 4: Màn hình đăng nhập =====
def dang_nhap():
    """Hiện cửa sổ đăng nhập. Đúng thì trả về (tên đăng nhập, quyền), sai/đóng cửa sổ thì trả về None."""
    ket_qua = []
    win = tk.Tk()
    win.title("Đăng nhập")
    win.geometry("300x180")
    tk.Label(win, text="Tên đăng nhập").pack(pady=(15, 0))
    e_tk = tk.Entry(win)
    e_tk.pack()
    tk.Label(win, text="Mật khẩu").pack()
    e_mk = tk.Entry(win, show="*")
    e_mk.pack()

    def xu_ly():
        mat_khau = hashlib.sha256(e_mk.get().encode()).hexdigest()
        try:
            hang = db.run("SELECT username, role FROM users WHERE username=%s AND password=%s",
                          (e_tk.get().strip(), mat_khau), True)
        except Exception as e:
            messagebox.showerror("Không kết nối được MySQL", str(e))
            return
        if hang:
            ket_qua.append(hang[0])
            win.destroy()
        else:
            messagebox.showerror("Sai", "Sai tên đăng nhập hoặc mật khẩu")

    tk.Button(win, text="Đăng nhập", width=12, command=xu_ly).pack(pady=12)
    win.bind("<Return>", lambda e: xu_ly())
    win.mainloop()
    return ket_qua[0] if ket_qua else None


# ===== Bước 5: Tab Phòng (Thêm - Sửa - Xóa - Tìm kiếm) =====
def tab_phong(tab):
    nhan = ["Số phòng", "Loại phòng", "Giá/đêm"]

    def tai():
        tu = "%" + o_tim.get().strip() + "%"
        hang = db.run("SELECT id, room_number, room_type, price FROM rooms "
                      "WHERE room_number LIKE %s OR room_type LIKE %s ORDER BY room_number",
                      (tu, tu), True)
        do_bang(bang, [(h[0], h[1], h[2], f"{int(h[3]):,}") for h in hang])

    def chon(event):
        if not bang.selection():
            return
        r = db.run("SELECT room_number, room_type, price FROM rooms WHERE id=%s",
                   (bang.selection()[0],), True)[0]
        for ten, gia_tri in zip(nhan, r):
            gan(form, ten, gia_tri)

    def them():
        try:
            bat_buoc(form, "Số phòng", "Loại phòng", "Giá/đêm")
            gia = int(lay(form, "Giá/đêm"))
            db.run("INSERT INTO rooms (room_number, room_type, price) VALUES (%s,%s,%s)",
                   (lay(form, "Số phòng"), lay(form, "Loại phòng"), gia))
            xoa_trang(form)
            tai()
        except Exception as e:
            bao_loi(e)

    def sua():
        try:
            id_phong = dong_chon(bang)
            bat_buoc(form, "Số phòng", "Loại phòng", "Giá/đêm")
            gia = int(lay(form, "Giá/đêm"))
            db.run("UPDATE rooms SET room_number=%s, room_type=%s, price=%s WHERE id=%s",
                   (lay(form, "Số phòng"), lay(form, "Loại phòng"), gia, id_phong))
            tai()
        except Exception as e:
            bao_loi(e)

    def xoa():
        try:
            id_phong = dong_chon(bang)
            if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa phòng này?"):
                db.run("DELETE FROM rooms WHERE id=%s", (id_phong,))
                xoa_trang(form)
                tai()
        except Exception as e:
            bao_loi(e)

    def lam_moi():
        xoa_trang(form)
        tai()

    o_tim = tao_tim_kiem(tab, tai)
    form = tao_form(tab, nhan)
    nut = tao_nut(tab, [("Thêm", them), ("Sửa", sua), ("Xóa", xoa), ("Làm mới", lam_moi)])
    bang = tao_bang(tab, ["ID", "Số phòng", "Loại phòng", "Giá/đêm"])
    bang.bind("<<TreeviewSelect>>", chon)
    if ROLE != "admin":                       # Phân quyền: nhân viên chỉ được xem phòng
        for t in ("Thêm", "Sửa", "Xóa"):
            nut[t].config(state="disabled")
    DS_TAI.append(tai)
    tai()


# ===== Bước 6: Tab Khách hàng (Thêm - Sửa - Xóa - Tìm kiếm) =====
def tab_khach(tab):
    nhan = ["Họ tên", "Số điện thoại", "CCCD"]

    def tai():
        tu = "%" + o_tim.get().strip() + "%"
        hang = db.run("SELECT id, full_name, phone, id_card FROM customers "
                      "WHERE full_name LIKE %s OR phone LIKE %s OR id_card LIKE %s ORDER BY id",
                      (tu, tu, tu), True)
        do_bang(bang, hang)

    def chon(event):
        if not bang.selection():
            return
        r = db.run("SELECT full_name, phone, id_card FROM customers WHERE id=%s",
                   (bang.selection()[0],), True)[0]
        for ten, gia_tri in zip(nhan, r):
            gan(form, ten, gia_tri)

    def them():
        try:
            bat_buoc(form, "Họ tên")
            db.run("INSERT INTO customers (full_name, phone, id_card) VALUES (%s,%s,%s)",
                   (lay(form, "Họ tên"), lay(form, "Số điện thoại"), lay(form, "CCCD")))
            xoa_trang(form)
            tai()
        except Exception as e:
            bao_loi(e)

    def sua():
        try:
            id_khach = dong_chon(bang)
            bat_buoc(form, "Họ tên")
            db.run("UPDATE customers SET full_name=%s, phone=%s, id_card=%s WHERE id=%s",
                   (lay(form, "Họ tên"), lay(form, "Số điện thoại"), lay(form, "CCCD"), id_khach))
            tai()
        except Exception as e:
            bao_loi(e)

    def xoa():
        try:
            id_khach = dong_chon(bang)
            if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa khách hàng này?"):
                db.run("DELETE FROM customers WHERE id=%s", (id_khach,))
                xoa_trang(form)
                tai()
        except Exception as e:
            bao_loi(e)

    def lam_moi():
        xoa_trang(form)
        tai()

    o_tim = tao_tim_kiem(tab, tai)
    form = tao_form(tab, nhan)
    nut = tao_nut(tab, [("Thêm", them), ("Sửa", sua), ("Xóa", xoa), ("Làm mới", lam_moi)])
    bang = tao_bang(tab, ["ID", "Họ tên", "Số điện thoại", "CCCD"])
    bang.bind("<<TreeviewSelect>>", chon)
    if ROLE != "admin":                       # Phân quyền: nhân viên không được xóa khách
        nut["Xóa"].config(state="disabled")
    DS_TAI.append(tai)
    tai()


# ===== Bước 7: Tab Đặt phòng (Thêm - Sửa - Xóa - Tìm kiếm, tự tính tiền, chống trùng phòng) =====
def tab_dat_phong(tab):
    nhan = ["Khách hàng", "Phòng", "Ngày nhận", "Ngày trả", "Trạng thái"]
    trang_thai_ds = ["Đã đặt", "Đã trả phòng", "Đã hủy"]

    def tai_combo():
        """Nạp danh sách khách và phòng vào 2 ô chọn, dạng 'ID - tên'."""
        khach = db.run("SELECT id, full_name FROM customers ORDER BY full_name", fetch=True)
        phong = db.run("SELECT id, room_number, room_type FROM rooms ORDER BY room_number", fetch=True)
        form["Khách hàng"]["values"] = [f"{k[0]} - {k[1]}" for k in khach]
        form["Phòng"]["values"] = [f"{p[0]} - {p[1]} - {p[2]}" for p in phong]

    def tim_lua_chon(ten, id_can_tim):
        for v in form[ten]["values"]:
            if v.split(" - ")[0] == str(id_can_tim):
                return v
        return ""

    def tai():
        tai_combo()
        tu = "%" + o_tim.get().strip() + "%"
        hang = db.run("SELECT b.id, c.full_name, r.room_number, b.check_in, b.check_out, b.total, b.status "
                      "FROM bookings b JOIN customers c ON b.customer_id = c.id "
                      "JOIN rooms r ON b.room_id = r.id "
                      "WHERE c.full_name LIKE %s OR r.room_number LIKE %s ORDER BY b.id DESC",
                      (tu, tu), True)
        do_bang(bang, [(h[0], h[1], h[2], h[3], h[4], f"{int(h[5]):,}", h[6]) for h in hang])

    def chon(event):
        if not bang.selection():
            return
        r = db.run("SELECT customer_id, room_id, check_in, check_out, status FROM bookings WHERE id=%s",
                   (bang.selection()[0],), True)[0]
        gan(form, "Khách hàng", tim_lua_chon("Khách hàng", r[0]))
        gan(form, "Phòng", tim_lua_chon("Phòng", r[1]))
        gan(form, "Ngày nhận", r[2])
        gan(form, "Ngày trả", r[3])
        gan(form, "Trạng thái", r[4])

    def kiem_tra(id_dat=0):
        """Kiểm tra dữ liệu nhập. Đúng thì trả về (id_khach, id_phong, ngày nhận, ngày trả, tổng tiền, trạng thái)."""
        bat_buoc(form, "Khách hàng", "Phòng")
        id_khach = lay(form, "Khách hàng").split(" - ")[0]
        id_phong = lay(form, "Phòng").split(" - ")[0]
        try:
            d1 = datetime.strptime(lay(form, "Ngày nhận"), "%Y-%m-%d")
            d2 = datetime.strptime(lay(form, "Ngày trả"), "%Y-%m-%d")
        except ValueError:
            raise ValueError("Ngày phải có dạng YYYY-MM-DD, ví dụ 2026-12-25")
        if d2 <= d1:
            raise ValueError("Ngày trả phải sau ngày nhận")
        trang_thai = lay(form, "Trạng thái") or "Đã đặt"
        if trang_thai != "Đã hủy":            # kiểm tra phòng đã có người đặt trong khoảng ngày này chưa
            trung = db.run("SELECT COUNT(*) FROM bookings WHERE room_id=%s AND status<>'Đã hủy' "
                           "AND check_in<%s AND check_out>%s AND id<>%s",
                           (id_phong, str(d2.date()), str(d1.date()), id_dat), True)[0][0]
            if trung > 0:
                raise ValueError("Phòng này đã có người đặt trong khoảng thời gian đó")
        gia = db.run("SELECT price FROM rooms WHERE id=%s", (id_phong,), True)[0][0]
        tong_tien = (d2 - d1).days * int(gia)
        return id_khach, id_phong, str(d1.date()), str(d2.date()), tong_tien, trang_thai

    def them():
        try:
            d = kiem_tra()
            db.run("INSERT INTO bookings (customer_id, room_id, check_in, check_out, total, status) "
                   "VALUES (%s,%s,%s,%s,%s,%s)", d)
            xoa_trang(form)
            tai()
        except Exception as e:
            bao_loi(e)

    def sua():
        try:
            id_dat = dong_chon(bang)
            d = kiem_tra(id_dat)
            db.run("UPDATE bookings SET customer_id=%s, room_id=%s, check_in=%s, check_out=%s, "
                   "total=%s, status=%s WHERE id=%s", d + (id_dat,))
            tai()
        except Exception as e:
            bao_loi(e)

    def xoa():
        try:
            id_dat = dong_chon(bang)
            if messagebox.askyesno("Xác nhận", "Bạn có chắc muốn xóa lượt đặt phòng này?"):
                db.run("DELETE FROM bookings WHERE id=%s", (id_dat,))
                xoa_trang(form)
                tai()
        except Exception as e:
            bao_loi(e)

    def lam_moi():
        xoa_trang(form)
        tai()

    o_tim = tao_tim_kiem(tab, tai)
    form = tao_form(tab, nhan, {"Khách hàng": [], "Phòng": [], "Trạng thái": trang_thai_ds})
    nut = tao_nut(tab, [("Thêm", them), ("Sửa", sua), ("Xóa", xoa), ("Làm mới", lam_moi)])
    bang = tao_bang(tab, ["ID", "Khách hàng", "Phòng", "Ngày nhận", "Ngày trả", "Tổng tiền", "Trạng thái"])
    bang.bind("<<TreeviewSelect>>", chon)
    if ROLE != "admin":                       # Phân quyền: nhân viên không được xóa lượt đặt
        nut["Xóa"].config(state="disabled")
    DS_TAI.append(tai)
    tai()


# ===== Bước 8: Tab Báo cáo thống kê + gọi API tỷ giá =====
def tab_bao_cao(tab):
    bien = {"ty_gia": 0}     # lưu tỷ giá USD -> VND (0 nghĩa là chưa lấy)

    def tai():
        tong = db.run("SELECT COUNT(*), IFNULL(SUM(total), 0) FROM bookings WHERE status<>'Đã hủy'",
                      fetch=True)[0]
        so_phong = db.run("SELECT COUNT(*) FROM rooms", fetch=True)[0][0]
        so_khach = db.run("SELECT COUNT(*) FROM customers", fetch=True)[0][0]
        doanh_thu = int(tong[1])
        chu = (f"Số phòng: {so_phong}    |    Số khách hàng: {so_khach}\n"
               f"Số lượt đặt (không tính đã hủy): {tong[0]}\n"
               f"Tổng doanh thu: {doanh_thu:,} VND")
        if bien["ty_gia"]:
            chu += f"  =  {doanh_thu / bien['ty_gia']:,.2f} USD   (1 USD = {bien['ty_gia']:,.0f} VND)"
        nhan_tong.config(text=chu)
        hang = db.run("SELECT CONCAT(YEAR(check_in), '-', LPAD(MONTH(check_in), 2, '0')) AS thang, "
                      "COUNT(*), SUM(total) FROM bookings WHERE status<>'Đã hủy' "
                      "GROUP BY thang ORDER BY thang", fetch=True)
        do_bang(bang, [(h[0], h[1], f"{int(h[2]):,}") for h in hang])

    def lay_ty_gia():
        """Gọi API miễn phí để lấy tỷ giá USD -> VND."""
        try:
            with urllib.request.urlopen("https://open.er-api.com/v6/latest/USD", timeout=5) as kq:
                data = json.loads(kq.read().decode("utf-8"))
            bien["ty_gia"] = data["rates"]["VND"]
            tai()
        except Exception:
            messagebox.showwarning("API", "Không lấy được tỷ giá (kiểm tra kết nối mạng).\n"
                                          "Báo cáo vẫn hiển thị bằng VND.")

    nhan_tong = tk.Label(tab, text="", justify="left", font=("Arial", 11))
    nhan_tong.pack(pady=10)
    tao_nut(tab, [("Làm mới", tai), ("Tỷ giá USD", lay_ty_gia)])
    tk.Label(tab, text="Doanh thu theo tháng (tính theo ngày nhận phòng)").pack()
    bang = tao_bang(tab, ["Tháng", "Số lượt đặt", "Doanh thu (VND)"])
    DS_TAI.append(tai)
    tai()


# ===== Bước 9: Cửa sổ chính (gom các tab) và chạy chương trình =====
def mo_chinh(ten, quyen):
    global ROLE
    ROLE = quyen
    root = tk.Tk()
    root.title(f"Quản lý đặt phòng khách sạn - {ten} ({quyen})")
    root.geometry("900x600")
    nb = ttk.Notebook(root)
    nb.pack(fill="both", expand=True)
    for tieu_de, ham in [("Phòng", tab_phong), ("Khách hàng", tab_khach),
                         ("Đặt phòng", tab_dat_phong), ("Báo cáo", tab_bao_cao)]:
        khung = tk.Frame(nb)
        nb.add(khung, text=tieu_de)
        ham(khung)
    nb.bind("<<NotebookTabChanged>>", lambda e: [f() for f in DS_TAI])   # đổi tab thì tải lại dữ liệu
    root.mainloop()


if __name__ == "__main__":
    nguoi_dung = dang_nhap()
    if nguoi_dung:
        mo_chinh(nguoi_dung[0], nguoi_dung[1])
