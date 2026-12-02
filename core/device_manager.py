
import subprocess


class DeviceManager:

    @staticmethod
    def get_devices():
        try:
            result = subprocess.run(
                ["adb", "devices"],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode != 0:
                return []

            devices = []

            for line in result.stdout.splitlines()[1:]:
                parts = line.split()

                if len(parts) >= 2:
                    serial, status = parts[:2]

                    # Chỉ lấy thiết bị đã sẵn sàng
                    if status == "device":
                        devices.append(serial)

            return devices

        except (FileNotFoundError, subprocess.TimeoutExpired):
            return []
