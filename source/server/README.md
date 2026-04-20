# MODULE SERVER - REMOTE ADMINISTRATION

> 📘 **Server điều khiển từ xa** - Nhận kết nối từ các client, xử lý command và hiển thị giao diện quản trị.

---

## 🎯 MỤC TIÊU

Server chịu trách nhiệm:
- **Lắng nghe và xác thực** kết nối TCP từ các client (hỗ trợ TLS 1.3)
- **Gửi lệnh điều khiển** tới client: chụp màn hình, keylogging, streaming, remote control (chuột/bàn phím), quản lý file
- **Nhận và lưu dữ liệu** từ client: keylog (lưu vào `logs/`), screenshot (lưu vào `screenshots/`), file tải về
- **Hiển thị giao diện quản trị** UI với live stream, remote control, file manager

---

## ⚙️ CÔNG NGHỆ SỬ DỤNG

| Thành phần | Công nghệ |
|------------|-----------|
| **Ngôn ngữ** | Python 3.11+ |
| **Giao diện** | PyQt5 |
| **Networking** | TCP server, multi-client |
| **Security** | TLS 1.3 (`ssl` module, custom wrapper) |
| **Protocol** | JSON messages qua TCP (newline-delimited) |


---

## 🚀 HƯỚNG DẪN CHẠY

### Yêu cầu hệ thống
- **Python 3.11+**
- **PyQt5**
- **Chứng chỉ TLS** (optional, tự động fallback về plain TCP nếu không có)

### Cài đặt dependencies
```powershell
# Cài đặt PyQt5
pip install PyQt5

# Nếu cần tạo chứng chỉ TLS (optional):
cd ..\tls
python generate_cert.py
```

### Khởi động server
```powershell
# Chạy từ thư mục server/
python server_ui.py
```

Server sẽ:
1. Lắng nghe tại `0.0.0.0:54321` (TLS 1.3 nếu có cert, plain TCP nếu không)
2. Mở cửa sổ giao diện PyQt5
3. Hiển thị danh sách client khi có kết nối
4. Log tất cả event vào console và UI log box

---

## 🔗 PROTOCOL & COMMANDS

### Message Format (JSON)
Tất cả message gửi/nhận theo format JSON kết thúc bằng `\n`:
```json
{
  "type": "COMMAND|DATA|RESPONSE|AUTH|HEARTBEAT|ERROR",
  "action": "SCREENSHOT|KEYLOG_START|STREAM_START|...",
  "data": {...},
  "client_id": "pc-001",
  "timestamp": 1700000000.0
}
```

### Các lệnh chính (từ server → client)

| Action | Type | Data | Mô tả |
|--------|------|------|-------|
| `SYSINFO` | COMMAND | `{}` | Yêu cầu thông tin hệ thống client |
| `SCREENSHOT` | COMMAND | `{}` | Chụp màn hình client |
| `KEYLOG_START` | COMMAND | `{}` | Bắt đầu keylogger trên client |
| `KEYLOG_STOP` | COMMAND | `{}` | Dừng keylogger |
| `STREAM_START` | COMMAND | `{"fps":3, "quality":40, "resolution":[800,600]}` | Bắt đầu streaming màn hình |
| `STREAM_STOP` | COMMAND | `{}` | Dừng streaming |
| `MOUSE_MOVE` | COMMAND | `{"x":100, "y":200}` | Di chuyển chuột |
| `MOUSE_CLICK` | COMMAND | `{"button":"left", "clicks":1}` | Click chuột |
| `KEY_PRESS` | COMMAND | `{"key":"enter"}` | Nhấn phím đơn |
| `KEY_TYPE` | COMMAND | `{"text":"hello", "interval":0.02}` | Gõ chuỗi text |
| `LIST_FILES` | COMMAND | `{"path":"C:\\"}` | Liệt kê file/folder |
| `DOWNLOAD_FILE` | COMMAND | `{"path":"C:\\file.txt"}` | Tải file từ client |
| `UPLOAD_CHUNK` | COMMAND | `{"path":"...", "chunk_id":0, "data":"base64"}` | Gửi chunk file lên client |
| `UPLOAD_FINALIZE` | COMMAND | `{"path":"..."}` | Hoàn tất upload |
| `DELETE_FILE` | COMMAND | `{"path":"..."}` | Xóa file trên client |

### Dữ liệu nhận từ client (DATA type)

| Action | Data | Lưu vào |
|--------|------|---------|
| `SYSINFO` | `{"os":"...", "hostname":"...", ...}` | Log (console/UI) |
| `SCREENSHOT` | `{"img":"base64..."}` | `screenshots/screenshot_{client_id}_{timestamp}.png` |
| `KEYLOG` | `{"log":"a"}` | `logs/keylog_{client_id}.txt` (append theo timestamp) |
| `STREAM_FRAME` | `{"frame":"base64...", "resolution":[w,h], "screen_size":[w,h]}` | Hiển thị live trên UI (không lưu đĩa) |
| `FILE_LIST` | `{"path":"...", "dirs":[...], "files":[...]}` | Log |
| `FILE_CHUNK` | `{"path":"...", "chunk_id":N, "data":"base64"}` | Ghép chunks → lưu file local khi `chunk_id == -1` |

---

## 📦 CẤU TRÚC MODULE

```
server/
├── README.md                  # File này
├── server_main.py             # Core TCP server + message handling
├── server_controller.py       # Business logic (Controller layer)
├── server_ui.py               # PyQt5 UI (View layer) + main entry point
└── __pycache__/               # Python cache
```

## 🧪 TEST & VALIDATION

### 1. Khởi động server
```powershell
python server_ui.py
```
Kiểm tra:
- Console hiện `[SERVER] Listening on 0.0.0.0:54321`
- Giao diện PyQt5 mở ra
- Log box hiển thị status

### 2. Kết nối client
Chạy client (từ `../client/client_main.py`) trên máy khác hoặc localhost:
```powershell
# Trên máy client
cd ..\client
python client_main.py
```
Kiểm tra:
- Server console hiện `[AUTH OK] {client_id}`
- Danh sách clients trong UI cập nhật (click "Refresh Clients")

### 3. Thử các tính năng
- **Screenshot**: chọn client → click "📷 Screenshot" → kiểm tra folder `screenshots/`
- **Keylog**: 
  - Click "⌨️ Start Keylog"
  - Gõ phím trên client
  - Click "⛔ Stop Keylog" → kiểm tra `logs/keylog_{client_id}.txt`
- **Streaming**:
  - Set FPS (1-10), Quality (10-100)
  - Click "▶️ Start Stream"
  - Xem live stream trong center panel
  - Tick "🖱️ Enable Click Control" → click vào stream để điều khiển chuột client
  - Gõ text trong text box → nhấn Enter → text xuất hiện trên client
- **File ops**:
  - Nhập path (ví dụ `C:\temp`)
  - Click "📂 List Files" → xem log
  - Nhập path file → "⬇️ Download File" → file tải về thư mục hiện tại
  - Click "⬆️ Upload File" → chọn file local → upload lên client

### 4. Kiểm tra logs
- **Console logs**: `server_main.py` in `[SERVER]`, `[AUTH OK]`, `[KEYLOG]`, etc.
- **UI logs**: log box bên phải hiển thị tất cả command + response
- **File logs**:
  - `logs/keylog_{client_id}.txt` — keylog theo timestamp
  - `screenshots/screenshot_{client_id}_{timestamp}.png` — screenshots

---

## 📝 GHI CHÚ & LƯU Ý

### Cấu hình
- **Port mặc định**: `54321` (có thể đổi trong `server_main.py`: `PORT = 54321`)
- **Token xác thực**: `VALID_TOKEN = "secret123"` (đổi trong `server_main.py` và `client_main.py` đồng bộ)
- **TLS cert path**: `../tls/certs/server.crt` và `server.key` (tạo bằng `../tls/generate_cert.py`)

### Hiệu năng & giới hạn
- **Streaming**: 
  - FPS cao (>5) + quality cao (>60) → băng thông lớn, có thể lag
  - Khuyến nghị: FPS=3, quality=40, resolution=800x600 cho mạng LAN
- **File transfer**: chunk size = 50KB, phù hợp cho file <100MB; file lớn hơn nên tăng chunk size
- **Multi-client**: server hỗ trợ nhiều client đồng thời (mỗi client 1 thread), nhưng UI chỉ hiển thị stream của 1 client được chọn

### Bảo mật
- **Token auth**: đơn giản, chỉ dùng cho demo; production cần JWT hoặc OAuth
- **TLS 1.3**: khuyến nghị bật (tạo cert) để mã hóa traffic
- **Không có rate limiting**: client có thể spam commands → nên thêm throttling

### Troubleshooting
- **"Client not connected"**: refresh danh sách clients, kiểm tra client còn kết nối không
- **Streaming không hiển thị**: kiểm tra client có cài `mss`, `Pillow` không; kiểm tra firewall
- **TLS error**: xóa cert cũ (`../tls/certs/`) và tạo lại bằng `generate_cert.py`
- **File path error (Windows)**: dùng raw string `r"C:\path"` hoặc double backslash `"C:\\path"`



