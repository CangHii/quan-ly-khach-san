@echo off
REM Buoc 1: cai thu vien
pip install -r requirements.txt

REM Buoc 2: dong goi thanh file .exe (nam trong thu muc dist)
pyinstaller --onefile --windowed --name QuanLyKhachSan --collect-all mysql.connector main.py

echo.
echo Xong! File chay: dist\QuanLyKhachSan.exe
echo Buoc tiep theo: mo setup.iss bang Inno Setup roi bam Compile de tao bo cai dat.
pause
