import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QComboBox,
    QLabel,
    QMessageBox
)

from PySide6.QtCore import Qt, QTimer

from core.device_manager import DeviceManager
from core.adb_controller import ADBController

from version import APP_VERSION, APP_NAME
from core.updater import (
    get_latest_release,
    is_newer_version,
    download_update,
    launch_updater
)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Emulator Automation")
        self.resize(800, 500)

        self.controller = None
        self.connected_device = None

        self.init_ui()
        QTimer.singleShot(1500, self.check_for_updates)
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

    def check_for_updates(self):

        if not getattr(sys, "frozen", False):
            return

        try:
            release = get_latest_release()
            latest_version = release["tag_name"]

            if not is_newer_version(latest_version, APP_VERSION):
                return

            asset = next(
                (
                    item for item in release.get("assets", [])
                    if item["name"] == f"{APP_NAME}.exe"
                ),
                None
            )

            if asset is None:
                QMessageBox.warning(
                    self,
                    "Update Error",
                    "Không tìm thấy file EXE trong Release."
                )
                return

            notes = release.get("body") or "Không có ghi chú."

            answer = QMessageBox.question(
                self,
                "Có phiên bản mới!",
                f"Hiện tại: v{APP_VERSION}\n"
                f"Mới nhất: {latest_version}\n\n"
                f"Nội dung:\n{notes}\n\n"
                "Bạn có muốn cập nhật ngay không?",
                QMessageBox.StandardButton.Yes
                | QMessageBox.StandardButton.No
            )

            if answer != QMessageBox.StandardButton.Yes:
                return

            self.status_label.setText("Đang tải bản cập nhật...")

            new_exe = download_update(asset)

            launch_updater(new_exe)

            QApplication.quit()

        except Exception as error:
            QMessageBox.warning(
                self,
                "Update Error",
                f"Không thể cập nhật:\n{error}"
            )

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


