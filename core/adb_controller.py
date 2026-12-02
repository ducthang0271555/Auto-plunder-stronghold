
import subprocess


class ADBController:

    def __init__(self, serial):
        self.serial = serial

    def connect(self):
        try:
            result = subprocess.run(
                ["adb", "-s", self.serial, "get-state"],
                capture_output=True,
                text=True,
                timeout=10
            )

            return (
                result.returncode == 0
                and result.stdout.strip() == "device"
            )

        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False
