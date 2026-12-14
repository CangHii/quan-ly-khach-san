; setup.iss - Script Inno Setup tao bo cai dat (CaiDat_QuanLyKhachSan.exe)
; Cach dung: cai Inno Setup, mo file nay, bam Build > Compile.
; Dieu kien: da chay build.bat de co file dist\QuanLyKhachSan.exe

[Setup]
AppName=Quan Ly Khach San
AppVersion=1.0
DefaultDirName={autopf}\QuanLyKhachSan
DefaultGroupName=Quan Ly Khach San
OutputDir=output
OutputBaseFilename=CaiDat_QuanLyKhachSan
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\QuanLyKhachSan.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "schema.sql"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Quan Ly Khach San"; Filename: "{app}\QuanLyKhachSan.exe"
Name: "{autodesktop}\Quan Ly Khach San"; Filename: "{app}\QuanLyKhachSan.exe"

[Run]
Filename: "{app}\QuanLyKhachSan.exe"; Description: "Chay ung dung ngay"; Flags: nowait postinstall skipifsilent
