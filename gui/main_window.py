
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QComboBox,
    QLabel,
    QMessageBox
)

from PySide6.QtCore import Qt

from core.device_manager import DeviceManager
from core.adb_controller import ADBController


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Emulator Automation")
        self.resize(800, 500)

        self.controller = None
        self.connected_device = None

        self.init_ui()
        self.refresh_devices()

    def init_ui(self):

        # Widget chính
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)

        # Thanh công cụ
        toolbar = QHBoxLayout()

        # Nút làm mới
        self.refresh_button = QPushButton("Làm mới")
        self.refresh_button.clicked.connect(
            self.refresh_devices
        )

        # Dropdown giả lập
        self.device_combo = QComboBox()
        self.device_combo.setMinimumWidth(300)
        self.device_combo.setPlaceholderText(
            "Chọn giả lập..."
        )

        # Nút kết nối
        self.connect_button = QPushButton("Kết nối")
        self.connect_button.clicked.connect(
            self.connect_device
        )

        toolbar.addWidget(self.refresh_button)
        toolbar.addWidget(self.device_combo, 1)
        toolbar.addWidget(self.connect_button)

        main_layout.addLayout(toolbar)

        # Trạng thái kết nối
        self.status_label = QLabel(
            "Chưa kết nối giả lập"
        )

        self.status_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 15px;
                padding: 15px;
                color: #888888;
            }
        """)

        main_layout.addWidget(self.status_label)

        main_layout.addStretch()

    # Làm mới danh sách giả lập
    def refresh_devices(self):

        self.device_combo.clear()

        devices = DeviceManager.get_devices()

        for device in devices:
            self.device_combo.addItem(device)

        if devices:
            self.status_label.setText(
                f"Tìm thấy {len(devices)} giả lập"
            )
        else:
            self.status_label.setText(
                "Không tìm thấy giả lập nào"
            )

        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 15px;
                padding: 15px;
                color: #888888;
            }
        """)

    # Kết nối giả lập
    def connect_device(self):

        serial = self.device_combo.currentText()

        if not serial:
            QMessageBox.warning(
                self,
                "Thông báo",
                "Vui lòng chọn một giả lập!"
            )
            return

        controller = ADBController(serial)

        if controller.connect():

            self.controller = controller
            self.connected_device = serial

            self.status_label.setText(
                f"Đã kết nối giả lập: {serial}"
            )

            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 15px;
                    padding: 15px;
                    color: #16a34a;
                    font-weight: bold;
                }
            """)

        else:

            self.controller = None
            self.connected_device = None

            QMessageBox.warning(
                self,
                "Lỗi kết nối",
                f"Không thể kết nối giả lập: {serial}"
            )


