# MODULE CLIENT

> 📘 **Client Agent** - Gửi dữ liệu hệ thống, ảnh chụp màn hình, keylog và thực hiện điều khiển từ xa.

---

## 🎯 MỤC TIÊU

Client chịu trách nhiệm:
- ✅ Gửi thông tin hệ thống (OS, CPU, RAM, Disk) đến server
- ✅ Chụp ảnh màn hình và gửi đến server
- ✅ Ghi lại các phím bấm (keylog) và gửi realtime
- ✅ Quản lý file: liệt kê, tải về, tải lên, xóa file trên máy
- ✅ Stream live desktop
- ✅ Nhận và thực thi lệnh từ server

---

## ⚙️ CÔNG NGHỆ SỬ DỤNG

| Thành phần | Công nghệ |
|------------|-----------|
| Ngôn ngữ | Python 3.11+ |
| Giao thức | TCP Socket + JSON (custom protocol) |
| Thư viện chính | `socket`, `threading`, `mss`, `PIL`, `pynput`, `psutil`, `pyautogui` |
| Xác thực | Token-based (secret token) |

---

## 📦 CẤU TRÚC

```
client/
├── README.md                    # Hướng dẫn sử dụng
├── requirements.txt             # Danh sách thư viện cần cài
├── client_main.py              # Main file - khởi động client agent
├── keylogger.py                # Module ghi lại phím bấm
├── file_handler.py             # Module quản lý file (list, read, write, delete)
├── remote_control.py           # Module điều khiển từ xa (streaming, mouse/keyboard)
└── __pycache__/                # Cache compiled Python
```

---

## 📥 CÀI ĐẶT

### 1. Cài đặt thư viện
```powershell
python -m pip install -r requirements.txt
```

**Danh sách thư viện:**
- `pyautogui` - Điều khiển chuột/bàn phím, stream desktop
- `pynput` - Lắng nghe bàn phím (keylogger)
- `psutil` - Lấy thông tin hệ thống (CPU, RAM, Disk)
- `mss` - Chụp ảnh màn hình nhanh
- `Pillow` - Xử lý ảnh (PIL)
- `keyboard` - Bàn phím supplementary (nếu cần)

### 2. Cấu hình Client
Mở file `client_main.py` và chỉnh sửa:

```python
SERVER_IP = "127.0.0.1"    # Thay bằng IP/hostname server
SERVER_PORT = 54321         # Cổng server
CLIENT_ID = "pc-002"        # ID định danh client (tùy chỉnh)
TOKEN = "secret123"         # Token xác thực (phải trùng server)
```

---

## 🚀 CHẠY CHƯƠNG TRÌNH

### Chạy từ thư mục `source`
```powershell
cd 'C:\path\to\source'
python client\client_main.py
```

### Chạy trực tiếp
```powershell
python 'C:\path\to\source\client\client_main.py'
```

**Output mong đợi:**
```
[CLIENT] Đang kết nối đến 127.0.0.1:54321...
[CLIENT] Đã kết nối đến server.
```

---

## 📊 GHI CHÚ & LƯU Ý

1. Token phải trùng với `VALID_TOKEN` trên server
2. Đảm bảo firewall cho phép kết nối TCP tới server
3. Ghi lại toàn bộ phím nhấn
4. Đảm bảo server đã chạy trước khi khởi động client


---

