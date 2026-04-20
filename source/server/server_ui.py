# server/server_ui.py
"""
UI Layer - Chỉ chứa giao diện và event handling
Tất cả logic nghiệp vụ được xử lý bởi ServerController
"""

from PyQt5.QtCore import Qt, QByteArray, pyqtSignal, pyqtSlot, QTimer
from PyQt5.QtGui import QPixmap, QCursor
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QListWidget, QLabel, QTextEdit, QFrame,
    QLineEdit, QFileDialog, QMessageBox, QSpinBox, QGroupBox, QCheckBox
)
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from server_main import start_server, stream_frames
from server_controller import ServerController


class StreamViewer(QLabel):
    """Custom QLabel for displaying stream and handling click events"""
    
    clicked_at = pyqtSignal(int, int, str)  # x, y, button
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background-color: #2b2b2b; border: 2px solid #555;")
        self.setMinimumSize(800, 600)
        self.setScaledContents(False)
        
        self.client_screen_size = (1920, 1080)
        self.stream_resolution = (800, 600)
        self.control_enabled = False
        
        self.setMouseTracking(False)
        
    def set_screen_info(self, screen_size, resolution):
        """Update screen size info"""
        self.client_screen_size = tuple(screen_size)
        self.stream_resolution = tuple(resolution)
    
    def enable_control(self, enabled):
        """Enable/disable remote control"""
        self.control_enabled = enabled
        self.setCursor(QCursor(Qt.CrossCursor if enabled else Qt.ArrowCursor))
    
    def map_coordinates(self, x, y):
        """Map viewer coordinates to client screen coordinates"""
        if not hasattr(self, 'pixmap') or self.pixmap() is None:
            return x, y
        
        pixmap = self.pixmap()
        label_width = self.width()
        label_height = self.height()
        pixmap_width = pixmap.width()
        pixmap_height = pixmap.height()
        
        scale_w = label_width / pixmap_width
        scale_h = label_height / pixmap_height
        scale = min(scale_w, scale_h)
        
        scaled_width = int(pixmap_width * scale)
        scaled_height = int(pixmap_height * scale)
        
        offset_x = (label_width - scaled_width) / 2
        offset_y = (label_height - scaled_height) / 2
        
        adjusted_x = (x - offset_x) / scale
        adjusted_y = (y - offset_y) / scale
        
        client_x = int(adjusted_x * self.client_screen_size[0] / self.stream_resolution[0])
        client_y = int(adjusted_y * self.client_screen_size[1] / self.stream_resolution[1])
        
        client_x = max(0, min(client_x, self.client_screen_size[0] - 1))
        client_y = max(0, min(client_y, self.client_screen_size[1] - 1))
        
        return client_x, client_y
    
    def mousePressEvent(self, event):
        """Handle mouse click"""
        if not self.control_enabled:
            return
            
        x, y = self.map_coordinates(event.x(), event.y())
        
        if event.button() == Qt.LeftButton:
            button = 'left'
        elif event.button() == Qt.RightButton:
            button = 'right'
        elif event.button() == Qt.MiddleButton:
            button = 'middle'
        else:
            return
        
        self.clicked_at.emit(x, y, button)
    
    def mouseDoubleClickEvent(self, event):
        """Handle double click"""
        if not self.control_enabled:
            return
        x, y = self.map_coordinates(event.x(), event.y())
        self.clicked_at.emit(x, y, 'double')


class MainWindow(QMainWindow):
    """Main UI Window - Chỉ chứa giao diện"""
    
    # Signals
    log_signal = pyqtSignal(str)
    screenshot_signal = pyqtSignal(bytes)
    keylog_signal = pyqtSignal(str, str)
    stream_signal = pyqtSignal(str, bytes, list, list)

    def __init__(self):
        super().__init__()
        
        # Controller - Xử lý tất cả logic
        self.controller = ServerController()
        
        # UI State
        self.frame_count = 0
        self.last_frame_time = 0
        
        self.init_ui()
        self.setup_timers()
        self.connect_signals()
    
    def init_ui(self):
        """Khởi tạo giao diện"""
        self.setWindowTitle("Remote Admin")
        self.setGeometry(100, 100, 1400, 800)
        
        # === Main Layout ===
        main_layout = QHBoxLayout()
        
        # Left Panel
        main_layout.addWidget(self.create_left_panel())
        
        # Center Panel
        main_layout.addWidget(self.create_center_panel(), 1)
        
        # Right Panel
        main_layout.addWidget(self.create_right_panel())
        
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)
    
    def create_left_panel(self):
        """Tạo panel bên trái (danh sách clients)"""
        frame = QFrame()
        frame.setFixedWidth(220)
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Clients:"))
        
        self.client_list = QListWidget()
        self.client_list.setSelectionMode(QListWidget.SingleSelection)
        self.client_list.itemClicked.connect(self.on_client_selected)
        layout.addWidget(self.client_list)
        
        self.selected_client_label = QLabel("Selected: None")
        self.selected_client_label.setStyleSheet("font-weight: bold; color: #00ff00;")
        layout.addWidget(self.selected_client_label)
        
        frame.setLayout(layout)
        return frame
    
    def create_center_panel(self):
        """Tạo panel giữa (stream viewer + keylog)"""
        frame = QFrame()
        layout = QVBoxLayout()
        
        # Stream info
        self.stream_info_label = QLabel("Stream: Not active | FPS: 0")
        self.stream_info_label.setStyleSheet("background-color: #1e1e1e; color: #fff; padding: 5px;")
        layout.addWidget(self.stream_info_label)
        
        # Stream viewer
        self.stream_viewer = StreamViewer()
        self.stream_viewer.clicked_at.connect(self.on_stream_clicked)
        layout.addWidget(self.stream_viewer)
        
        # Keylog display
        layout.addWidget(QLabel("Keylogger Output:"))
        self.keylog_box = QTextEdit()
        self.keylog_box.setReadOnly(True)
        self.keylog_box.setMaximumHeight(120)
        layout.addWidget(self.keylog_box)
        
        frame.setLayout(layout)
        return frame
    
    def create_right_panel(self):
        """Tạo panel bên phải (controls)"""
        frame = QFrame()
        frame.setFixedWidth(350)
        layout = QVBoxLayout()
        
        # Basic controls
        layout.addWidget(self.create_basic_controls_group())
        
        # Streaming controls
        layout.addWidget(self.create_streaming_controls_group())
        
        # File operations
        layout.addWidget(self.create_file_operations_group())
        
        # Logs
        layout.addWidget(QLabel("Logs:"))
        self.log_box = QTextEdit()
        self.log_box.setReadOnly(True)
        self.log_box.setMaximumHeight(150)
        layout.addWidget(self.log_box)
        
        frame.setLayout(layout)
        return frame
    
    def create_basic_controls_group(self):
        """Tạo group Basic Controls"""
        group = QGroupBox("Basic Controls")
        layout = QVBoxLayout()
        
        self.check_btn = QPushButton("🔄 Refresh Clients")
        self.check_btn.clicked.connect(self.on_refresh_clients)
        
        self.screenshot_btn = QPushButton("📷 Screenshot")
        self.screenshot_btn.clicked.connect(self.on_take_screenshot)
        
        self.keylog_start_btn = QPushButton("⌨️ Start Keylog")
        self.keylog_start_btn.clicked.connect(self.on_start_keylog)
        
        self.keylog_stop_btn = QPushButton("⛔ Stop Keylog")
        self.keylog_stop_btn.clicked.connect(self.on_stop_keylog)
        
        layout.addWidget(self.check_btn)
        layout.addWidget(self.screenshot_btn)
        layout.addWidget(self.keylog_start_btn)
        layout.addWidget(self.keylog_stop_btn)
        
        group.setLayout(layout)
        return group
    
    def create_streaming_controls_group(self):
        """Tạo group Streaming Controls"""
        group = QGroupBox("🎥 Streaming & Remote Control")
        layout = QVBoxLayout()
        
        # FPS
        fps_layout = QHBoxLayout()
        fps_layout.addWidget(QLabel("FPS:"))
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 10)
        self.fps_spinbox.setValue(3)
        fps_layout.addWidget(self.fps_spinbox)
        layout.addLayout(fps_layout)
        
        # Quality
        quality_layout = QHBoxLayout()
        quality_layout.addWidget(QLabel("Quality:"))
        self.quality_spinbox = QSpinBox()
        self.quality_spinbox.setRange(10, 100)
        self.quality_spinbox.setValue(40)
        quality_layout.addWidget(self.quality_spinbox)
        layout.addLayout(quality_layout)
        
        # Stream buttons
        self.stream_start_btn = QPushButton("▶️ Start Stream")
        self.stream_start_btn.clicked.connect(self.on_start_stream)
        
        self.stream_stop_btn = QPushButton("⏹️ Stop Stream")
        self.stream_stop_btn.clicked.connect(self.on_stop_stream)
        self.stream_stop_btn.setEnabled(False)
        
        layout.addWidget(self.stream_start_btn)
        layout.addWidget(self.stream_stop_btn)
        
        # Control checkbox
        self.control_checkbox = QCheckBox("🖱️ Enable Click Control")
        self.control_checkbox.setToolTip("Click on stream to control")
        self.control_checkbox.stateChanged.connect(self.on_toggle_control)
        self.control_checkbox.setEnabled(False)
        layout.addWidget(self.control_checkbox)
        
        # Text input
        layout.addWidget(QLabel("💬 Type here:"))
        self.text_input = QLineEdit()
        self.text_input.setPlaceholderText("Type and press Enter")
        self.text_input.returnPressed.connect(self.on_send_text)
        self.text_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                font-size: 14px;
                border: 2px solid #4CAF50;
                border-radius: 4px;
            }
            QLineEdit:focus {
                border: 2px solid #00ff00;
                background-color: #f0f0f0;
            }
        """)
        layout.addWidget(self.text_input)
        
        # Quick buttons
        quick_layout = QHBoxLayout()
        
        self.click_btn = QPushButton("Click")
        self.click_btn.clicked.connect(self.on_quick_click)
        
        self.enter_btn = QPushButton("Enter")
        self.enter_btn.clicked.connect(lambda: self.on_press_key("enter"))
        
        self.backspace_btn = QPushButton("⌫")
        self.backspace_btn.clicked.connect(lambda: self.on_press_key("backspace"))
        
        self.tab_btn = QPushButton("Tab")
        self.tab_btn.clicked.connect(lambda: self.on_press_key("tab"))
        
        quick_layout.addWidget(self.click_btn)
        quick_layout.addWidget(self.enter_btn)
        quick_layout.addWidget(self.backspace_btn)
        quick_layout.addWidget(self.tab_btn)
        layout.addLayout(quick_layout)
        
        # Instructions
        instructions = QLabel(
            "📌 How to use:\n"
            "1. Start Stream\n"
            "2. Enable Click Control\n"
            "3. Click on stream\n"
            "4. Type in text box\n"
            "5. Press Enter"
        )
        instructions.setStyleSheet("color: #888; font-size: 11px; padding: 5px;")
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        group.setLayout(layout)
        return group
    
    def create_file_operations_group(self):
        """Tạo group File Operations"""
        group = QGroupBox("📁 File Operations")
        layout = QVBoxLayout()
        
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("Enter path (e.g., C:\\temp)")
        layout.addWidget(self.path_input)
        
        self.list_files_btn = QPushButton("📂 List Files")
        self.list_files_btn.clicked.connect(self.on_list_files)
        
        self.download_btn = QPushButton("⬇️ Download File")
        self.download_btn.clicked.connect(self.on_download_file)
        
        self.upload_btn = QPushButton("⬆️ Upload File")
        self.upload_btn.clicked.connect(self.on_upload_file)
        
        self.delete_btn = QPushButton("🗑️ Delete File")
        self.delete_btn.clicked.connect(self.on_delete_file)
        
        layout.addWidget(self.list_files_btn)
        layout.addWidget(self.download_btn)
        layout.addWidget(self.upload_btn)
        layout.addWidget(self.delete_btn)
        
        group.setLayout(layout)
        return group
    
    def setup_timers(self):
        """Setup các timers"""
        self.fps_timer = QTimer()
        self.fps_timer.timeout.connect(self.update_fps_display)
        self.fps_timer.start(1000)
    
    def connect_signals(self):
        """Kết nối các signals"""
        self.log_signal.connect(self._append_log)
        self.screenshot_signal.connect(self._display_screenshot)
        self.keylog_signal.connect(self._append_keylog)
        self.stream_signal.connect(self._display_stream_frame)
    
    # ==================== EVENT HANDLERS ====================
    
    def on_client_selected(self, item):
        """Khi chọn client"""
        success, message = self.controller.select_client(item.text())
        if success:
            self.selected_client_label.setText(f"Selected: {item.text()}")
            self.log_box.append(f"[INFO] {message}")
    
    def on_refresh_clients(self):
        """Refresh danh sách clients"""
        self.client_list.clear()
        clients = self.controller.get_connected_clients()
        self.client_list.addItems(clients)
        self.log_box.append(f"[INFO] Refreshed. {len(clients)} client(s) connected.")
    
    def on_take_screenshot(self):
        """Chụp màn hình"""
        success, message = self.controller.take_screenshot()
        self.log_box.append(f"[CMD] {message}")
    
    def on_start_keylog(self):
        """Bắt đầu keylogger"""
        success, message = self.controller.start_keylogger()
        self.log_box.append(f"[CMD] {message}")
    
    def on_stop_keylog(self):
        """Dừng keylogger"""
        success, message = self.controller.stop_keylogger()
        self.log_box.append(f"[CMD] {message}")
        self.refresh_keylog_display()
    
    def on_start_stream(self):
        """Bắt đầu streaming"""
        fps = self.fps_spinbox.value()
        quality = self.quality_spinbox.value()
        
        success, message = self.controller.start_streaming(fps, quality)
        if success:
            self.stream_start_btn.setEnabled(False)
            self.stream_stop_btn.setEnabled(True)
            self.control_checkbox.setEnabled(True)
            self.frame_count = 0
        
        self.log_box.append(f"[STREAM] {message}")
    
    def on_stop_stream(self):
        """Dừng streaming"""
        success, message = self.controller.stop_streaming()
        if success:
            self.stream_start_btn.setEnabled(True)
            self.stream_stop_btn.setEnabled(False)
            self.control_checkbox.setEnabled(False)
            self.control_checkbox.setChecked(False)
        
        self.log_box.append(f"[STREAM] {message}")
    
    def on_toggle_control(self, state):
        """Bật/tắt remote control"""
        enabled = state == Qt.Checked
        self.stream_viewer.enable_control(enabled)
        status = "ENABLED" if enabled else "DISABLED"
        self.log_box.append(f"[CONTROL] Remote control {status}")
    
    def on_stream_clicked(self, x, y, button):
        """Khi click vào stream"""
        success, message = self.controller.remote_click(x, y, button)
        self.log_box.append(f"[CONTROL] {message}")
    
    def on_send_text(self):
        """Gửi text"""
        text = self.text_input.text()
        success, message = self.controller.remote_type_text(text)
        if success:
            self.text_input.clear()
        self.log_box.append(f"[CONTROL] {message}")
    
    def on_press_key(self, key):
        """Nhấn phím"""
        success, message = self.controller.remote_press_key(key)
        self.log_box.append(f"[CONTROL] {message}")
    
    def on_quick_click(self):
        """Quick click"""
        success, message = self.controller.quick_click()
        self.log_box.append(f"[CONTROL] {message}")
    
    def on_list_files(self):
        """Liệt kê files"""
        path = self.path_input.text().strip() or "."
        success, message = self.controller.list_files(path)
        self.log_box.append(f"[CMD] {message}")
    
    def on_download_file(self):
        """Download file"""
        path = self.path_input.text().strip()
        success, message = self.controller.download_file(path)
        self.log_box.append(f"[CMD] {message}")
    
    def on_upload_file(self):
        """Upload file"""
        local_file, _ = QFileDialog.getOpenFileName(self, "Select file", "", "All Files (*)")
        if not local_file:
            return
        
        remote_dir = self.path_input.text().strip() or "."
        remote_path = os.path.join(remote_dir, os.path.basename(local_file)).replace("/", "\\")
        
        success, message = self.controller.upload_file(local_file, remote_path)
        self.log_box.append(f"[CMD] {message}")
    
    def on_delete_file(self):
        """Xóa file"""
        path = self.path_input.text().strip()
        if not path:
            self.log_box.append("[ERROR] Enter file path to delete")
            return
        
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Delete file '{path}'?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = self.controller.delete_file(path)
            self.log_box.append(f"[CMD] {message}")
    
    # ==================== SLOTS ====================
    
    @pyqtSlot(str)
    def _append_log(self, text):
        """Thêm log"""
        self.log_box.append(text)
        self.log_box.verticalScrollBar().setValue(
            self.log_box.verticalScrollBar().maximum()
        )
    
    @pyqtSlot(bytes)
    def _display_screenshot(self, img_bytes):
        """Hiển thị screenshot"""
        pixmap = QPixmap()
        pixmap.loadFromData(QByteArray(img_bytes))
        self.stream_viewer.setPixmap(pixmap.scaled(
            self.stream_viewer.width(),
            self.stream_viewer.height(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        ))
    
    @pyqtSlot(str, str)
    def _append_keylog(self, client_id, text):
        """Thêm keylog"""
        self.controller.append_keylog(client_id, text)
        self.refresh_keylog_display()
    
    @pyqtSlot(str, bytes, list, list)
    def _display_stream_frame(self, client_id, img_bytes, resolution, screen_size):
        """Hiển thị stream frame"""
        if client_id != self.controller.get_selected_client():
            return
        
        self.stream_viewer.set_screen_info(screen_size, resolution)
        
        pixmap = QPixmap()
        pixmap.loadFromData(QByteArray(img_bytes))
        self.stream_viewer.setPixmap(pixmap.scaled(
            self.stream_viewer.width(),
            self.stream_viewer.height(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        ))
        
        self.frame_count += 1
    
    def refresh_keylog_display(self):
        """Refresh keylog display"""
        html = ""
        for cid in self.controller.get_keylog_running_clients():
            buffer = self.controller.get_keylog_buffer()
            if cid in buffer:
                buf = buffer[cid]
                buf = buf.replace(" ", "·").replace("\n", "⏎\n")
                html += f"<b>{cid}:</b> {buf}<br>"
        self.keylog_box.setHtml(html)
    
    def update_fps_display(self):
        """Cập nhật FPS display"""
        if self.controller.is_streaming_active():
            fps = self.frame_count
            self.frame_count = 0
            
            client_id = self.controller.get_selected_client()
            if client_id and client_id in stream_frames:
                frame_info = stream_frames[client_id]
                resolution = frame_info.get('resolution', [0, 0])
                screen_size = frame_info.get('screen_size', [0, 0])
                self.stream_info_label.setText(
                    f"Stream: ACTIVE | FPS: {fps} | Res: {resolution[0]}x{resolution[1]} | Screen: {screen_size[0]}x{screen_size[1]}"
                )
            else:
                self.stream_info_label.setText(f"Stream: WAITING... | FPS: {fps}")
        else:
            self.stream_info_label.setText("Stream: Not active | FPS: 0")


# ==================== CALLBACKS ====================

def log_callback(text):
    window.log_signal.emit(text)

def screenshot_callback(img_bytes):
    window.screenshot_signal.emit(img_bytes)

def keylog_callback(client_id, text):
    window.keylog_signal.emit(client_id, text)

def stream_callback(client_id, img_bytes, resolution, screen_size):
    window.stream_signal.emit(client_id, img_bytes, resolution, screen_size)


# ==================== MAIN ====================

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = MainWindow()
    
    start_server(
        log_callback=log_callback,
        screenshot_callback=screenshot_callback,
        keylog_callback=keylog_callback,
        stream_callback=stream_callback
    )
    
    window.show()
    sys.exit(app.exec_())