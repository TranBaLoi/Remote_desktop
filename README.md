<<<<<<< HEAD
# Remote_Desktop
Hệ thống điều khiển máy tính khác từ Server
=======
# BÀI TẬP LỚN: LẬP TRÌNH MẠNG  

## 🖥️ REMOTE CONTROL & MONITORING SYSTEM

> 📘 *Hệ thống điều khiển và giám sát máy tính từ xa với mã hóa TLS/SSL 1.3*

---

## 🧑‍💻 THÔNG TIN NHÓM

| STT | Họ và Tên | MSSV | Email | Đóng góp |
|-----|-----------|------|-------|----------|
| 1 | Nguyễn Thọ Đạt | B22DCCN198 | nguyenthodat15122002@gmail.com | 30% |
| 2 | Trần Bá Lợi | B22DCCN510 | tranbaloi789@gmail.com | 40% |
| 3 | Nguyễn Hải Nam | B22DCCN558 | nguyenhainam08012004@gmail.com | 30% |

**Tên nhóm:** Nhóm 18 – Lập trình mạng  
**Chủ đề đã đăng ký:** T30: Network Security Protocols - TLS/SSL Implementation  

---

## 🧠 MÔ TẢ HỆ THỐNG

### Tổng quan
Hệ thống **Remote Control & Monitoring** cho phép điều khiển và giám sát máy tính từ xa thông qua kết nối mạng được bảo mật bằng **TLS 1.3**. Server có thể quản lý nhiều client đồng thời, thực hiện các thao tác như:

- 🖱️ **Điều khiển chuột & bàn phím từ xa**
- 📹 **Live streaming màn hình** (real-time screen capture)
- ⌨️ **Keylogging** (ghi lại các phím nhấn)
- 📸 **Chụp màn hình** (screenshot on-demand)
- 📁 **Quản lý file** (upload, download, delete, list files)
- 🔒 **Xác thực bảo mật** với token và mã hóa TLS 1.3

### Kiến trúc hệ thống
```
┌─────────────────┐           TLS 1.3          ┌─────────────────┐
│   SERVER (GUI)  │◄──────────────────────────►│   CLIENT 1      │
│   - PyQt5 UI    │                             │   - Keylogger   │
│   - Controller  │                             │   - Screenshot  │
│   - TLS Wrapper │◄────────────────────┐      │   - File Ops    │
└─────────────────┘                     │       └─────────────────┘
         ▲                              │
         │                              │       ┌─────────────────┐
         │                              └──────►│   CLIENT 2      │
         │                                      │   - Streaming   │
         └──────────────────────────────────────│   - Remote Ctrl │
              Quản lý nhiều clients             └─────────────────┘
```

### Đặc điểm nổi bật
- ✅ **TLS 1.3 encryption** với self-signed certificate
- ✅ **Multi-client support** (server quản lý nhiều client)
- ✅ **Real-time streaming** với FPS & quality điều chỉnh được
- ✅ **GUI application** (PyQt5) cho server
- ✅ **Cross-platform** (Windows, Linux, macOS)
- ✅ **Modular architecture** (dễ mở rộng và maintain)

---

## ⚙️ CÔNG NGHỆ SỬ DỤNG

| Thành phần | Công nghệ | Ghi chú |
|------------|-----------|---------|
| **Ngôn ngữ** | Python 3.11+ | Core language |
| **GUI Server** | PyQt5 | Giao diện đồ họa server |
| **Network** | Socket + Threading | TCP/IP connection |
| **Security** | TLS 1.3 (ssl module) | Mã hóa kết nối |
| **Certificate** | cryptography | Tạo self-signed cert |
| **Screen Capture** | mss + Pillow | Streaming & screenshot |
| **Input Control** | pyautogui, pynput | Điều khiển chuột/phím |
| **System Info** | psutil | Thông tin hệ thống |
| **Protocol** | JSON over TCP | Message format |

### Thư viện chính

**Server:**
- `PyQt5` - GUI framework
- `ssl` - TLS wrapper
- `cryptography` - Certificate generation

**Client:**
- `pynput` - Keylogger
- `pyautogui` - Remote control (mouse/keyboard)
- `mss` - Fast screen capture
- `Pillow` - Image processing
- `psutil` - System information

---

## 🚀 HƯỚNG DẪN CHẠY DỰ ÁN

### Yêu cầu hệ thống
- Python 3.11 hoặc cao hơn
- Windows/Linux/macOS
- Kết nối mạng (LAN)

### 1. Clone repository
```bash
git clone https://github.com/jnp2018/mid-project-198510558.git
cd mid-project-198510558
```

### 2. Cài đặt dependencies
```bash
# Cài đặt tất cả thư viện cần thiết
pip install -r requirements.txt

# Hoặc cài riêng cho từng phần:
# Server
pip install -r source/server/requirements.txt

# Client  
pip install -r source/client/requirements.txt
```

### 3. Tạo TLS certificate (chạy 1 lần)
```bash
cd source
python tls/generate_cert.py
```
- Certificate sẽ được tạo tại `source/tls/certs/`
- Có hiệu lực 365 ngày

### 4. Chạy Server
```bash
cd source/server
python server_ui.py
```
- Server sẽ lắng nghe trên port **54321**
- Giao diện PyQt5 sẽ hiển thị
- Token mặc định: `secret123`

### 5. Chạy Client
```bash
cd source/client
python client_main.py
```
- Nhập địa chỉ server (mặc định: `127.0.0.1`)
- Nhập token xác thực: `secret123`
- Client sẽ tự động kết nối

### 6. Sử dụng hệ thống

**Trên Server GUI:**
1. Chọn client từ danh sách
2. Sử dụng các nút điều khiển:
   - `System Info` - Xem thông tin hệ thống
   - `Screenshot` - Chụp màn hình
   - `Start Keylog` - Bắt đầu ghi phím
   - `Start Streaming` - Stream màn hình realtime
   - `List Files` - Liệt kê file/folder
   - Upload/Download file

**Điều khiển từ xa:**
- Click chuột trực tiếp trên streaming window
- Gõ text vào input box và nhấn "Type Text"
- Nhấn phím đặc biệt (Enter, Ctrl, Alt, v.v.)

### 7. Kiểm tra logs
```bash
# Keylog được lưu tại
ls logs/keylog_*.txt

# Screenshot được lưu tại  
ls screenshots/screenshot_*.png
```

---

## 🔗 GIAO TIẾP (GIAO THỨC SỬ DỤNG)

### Protocol Overview
- **Transport Layer:** TCP/IP
- **Security:** TLS 1.3 (optional, tự động fallback về plain TCP)
- **Message Format:** JSON (newline-delimited)
- **Port:** 54321
- **Authentication:** Token-based

### Message Structure
```json
{
  "type": "COMMAND|DATA|RESPONSE|ERROR|AUTH|HEARTBEAT",
  "action": "ACTION_NAME",
  "data": { /* payload */ },
  "client_id": "unique_client_id",
  "timestamp": 1700000000.123
}
```

### Các loại message chính

| Type | Action | Direction | Mô tả |
|------|--------|-----------|-------|
| **AUTH** | `AUTH` | Client → Server | Xác thực với token |
| **COMMAND** | `SYSINFO` | Server → Client | Yêu cầu thông tin hệ thống |
| **COMMAND** | `SCREENSHOT` | Server → Client | Yêu cầu chụp màn hình |
| **COMMAND** | `KEYLOG_START` | Server → Client | Bắt đầu keylogger |
| **COMMAND** | `KEYLOG_STOP` | Server → Client | Dừng keylogger |
| **DATA** | `KEYLOG` | Client → Server | Gửi phím đã nhấn |
| **COMMAND** | `STREAM_START` | Server → Client | Bắt đầu streaming |
| **COMMAND** | `STREAM_STOP` | Server → Client | Dừng streaming |
| **DATA** | `STREAM_FRAME` | Client → Server | Gửi frame (base64) |
| **COMMAND** | `MOUSE_MOVE` | Server → Client | Di chuyển chuột |
| **COMMAND** | `MOUSE_CLICK` | Server → Client | Click chuột |
| **COMMAND** | `KEY_PRESS` | Server → Client | Nhấn phím |
| **COMMAND** | `KEY_TYPE` | Server → Client | Gõ text |
| **COMMAND** | `LIST_FILES` | Server → Client | Liệt kê file/folder |
| **COMMAND** | `DOWNLOAD_FILE` | Server → Client | Tải file từ client |
| **DATA** | `FILE_CHUNK` | Client → Server | Gửi chunk file (base64) |
| **COMMAND** | `UPLOAD_CHUNK` | Server → Client | Gửi chunk để upload |
| **COMMAND** | `DELETE_FILE` | Server → Client | Xóa file |
| **RESPONSE** | `*` | Client → Server | Phản hồi kết quả |
| **HEARTBEAT** | - | Client → Server | Keep-alive signal |

### Ví dụ message

**1. Authentication:**
```json
{
  "type": "AUTH",
  "action": "AUTH",
  "data": {"token": "secret123"},
  "client_id": "pc-001",
  "timestamp": 1700000000.0
}
```

**2. Keylog data:**
```json
{
  "type": "DATA",
  "action": "KEYLOG",
  "data": {"log": "a"},
  "client_id": "pc-001",
  "timestamp": 1700000001.5
}
```

**3. Mouse control:**
```json
{
  "type": "COMMAND",
  "action": "MOUSE_MOVE",
  "data": {"x": 100, "y": 200},
  "client_id": "pc-001",
  "timestamp": 1700000002.0
}
```

---

## 📊 KẾT QUẢ THỰC NGHIỆM
![Demo Result](./statics/result.png)


### Demo Keylogs

**Server GUI:**
- Hiển thị danh sách clients đang kết nối
- Live streaming window
- Control panel với các chức năng
- Log console

**Keylogger Output:**
```
[2025-11-16 10:30:15] h
[2025-11-16 10:30:15] e
[2025-11-16 10:30:16] l
[2025-11-16 10:30:16] l
[2025-11-16 10:30:16] o
[2025-11-16 10:30:17]  
[2025-11-16 10:30:17] w
[2025-11-16 10:30:18] o
[2025-11-16 10:30:18] r
[2025-11-16 10:30:18] l
[2025-11-16 10:30:19] d
```

**TLS Connection:**
```
[TLS] 127.0.0.1 connected | Version: TLSv1.3 | Cipher: TLS_AES_256_GCM_SHA384
[AUTH OK] pc-001
```

## 🧩 CẤU TRÚC DỰ ÁN
```
mid-project-198510558/
├── README.md                    # Tài liệu chính
├── INSTRUCTION.md               # Hướng dẫn bài tập
├── requirements.txt             # Dependencies tổng hợp
├── logs/                        # Keylog files (tự động tạo)
│   ├── keylog_pc-001.txt
│   └── keylog_pc-002.txt
├── screenshots/                 # Screenshot files (tự động tạo)
└── source/
    ├── client/                  # Client-side code
    │   ├── client_main.py       # Entry point
    │   ├── keylogger.py         # Keylogging module
    │   ├── remote_control.py    # Screen streaming & control
    │   ├── file_handler.py      # File operations
    │   ├── requirements.txt     # Client dependencies
    │   └── README.md            # Client documentation
    ├── server/                  # Server-side code
    │   ├── server_main.py       # Core server logic
    │   ├── server_ui.py         # PyQt5 GUI
    │   ├── server_controller.py # Business logic layer
    │   ├── requirements.txt     # Server dependencies
    │   └── README.md            # Server documentation
    ├── common/                  # Shared code
    │   ├── __init__.py
    │   └── protocol.py          # Message protocol
    └── tls/                     # TLS/SSL utilities
        ├── generate_cert.py     # Certificate generator
        ├── tls_wrapper.py       # TLS socket wrapper
        └── certs/               # Generated certificates (gitignored)
            ├── server.crt
            └── server.key
```

## 🧩 HƯỚNG PHÁT TRIỂN THÊM

### Đã hoàn thành ✅
- [x] TLS 1.3 encryption với self-signed certificate
- [x] Multi-client support
- [x] Keylogger real-time
- [x] Screen streaming với FPS & quality điều chỉnh
- [x] Remote mouse & keyboard control
- [x] File management (upload/download/delete/list)
- [x] PyQt5 GUI cho server
- [x] Screenshot on-demand
- [x] Heartbeat keep-alive

### Có thể mở rộng 🚀
- [ ] **Certificate Authority (CA)** - Sử dụng CA thay vì self-signed cert
- [ ] **User Authentication** - Multi-user với username/password
- [ ] **Encryption cho data** - Mã hóa payload (AES-256)
- [ ] **Clipboard sync** - Đồng bộ clipboard giữa server/client
- [ ] **Audio streaming** - Stream audio từ client
- [ ] **Webcam access** - Truy cập webcam từ xa
- [ ] **Multi-monitor support** - Hỗ trợ nhiều màn hình
- [ ] **Session recording** - Ghi lại toàn bộ session
- [ ] **Chat functionality** - Chat giữa server và client
- [ ] **Plugin system** - Hệ thống plugin mở rộng
- [ ] **Web-based dashboard** - Dashboard web thay vì PyQt5

---

## 📝 GHI CHÚ

### Lưu ý quan trọng
- ⚠️ **Chỉ sử dụng cho mục đích học tập và nghiên cứu**
- ⚠️ Keylogger và remote control có thể vi phạm quyền riêng tư nếu sử dụng sai mục đích
- ⚠️ Self-signed certificate không được tin cậy bởi browser/OS mặc định
- ⚠️ Cần có quyền admin/root cho một số chức năng (tùy OS)
- ⚠️ Tắt antivirus/firewall nếu bị chặn (chỉ trong môi trường test)


## 📚 TÀI LIỆU THAM KHẢO

### Tài liệu chính thức
1. **Python Socket Programming**  
   https://docs.python.org/3/library/socket.html


### Bài viết tham khảo
2. **TLS 1.3 Implementation in Python**  
    https://realpython.com/python-sockets/

3. **Remote Desktop Protocol Overview**  
    https://en.wikipedia.org/wiki/Remote_Desktop_Protocol

>>>>>>> 3466d9d (Initial commit)
