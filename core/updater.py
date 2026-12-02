
import os
import sys
import re
import json
import hashlib
import tempfile
import urllib.request
import subprocess

from version import (
    APP_NAME,
    APP_VERSION,
    GITHUB_OWNER,
    GITHUB_REPO
)


def get_latest_release():
    """Lấy thông tin Release mới nhất từ GitHub."""

    url = (
        f"https://api.github.com/repos/"
        f"{GITHUB_OWNER}/{GITHUB_REPO}/releases/latest"
    )

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": APP_NAME,
            "Accept": "application/vnd.github+json"
        }
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def parse_version(version):
    """Chuyển version thành tuple số."""

    version = version.strip().lstrip("vV")

    if not re.fullmatch(r"\d+(?:\.\d+)*", version):
        raise ValueError("Version không hợp lệ")

    return tuple(int(x) for x in version.split("."))


def is_newer_version(latest, current):
    """So sánh hai phiên bản."""

    latest_parts = parse_version(latest)
    current_parts = parse_version(current)

    length = max(len(latest_parts), len(current_parts))

    latest_parts += (0,) * (length - len(latest_parts))
    current_parts += (0,) * (length - len(current_parts))

    return latest_parts > current_parts


def download_update(asset):
    """Tải EXE mới từ GitHub."""

    url = asset["browser_download_url"]

    fd, file_path = tempfile.mkstemp(
        prefix="AutoPlunderUpdate_",
        suffix=".exe"
    )

    os.close(fd)

    try:
        request = urllib.request.Request(
            url,
            headers={"User-Agent": APP_NAME}
        )

        digest = hashlib.sha256()

        with urllib.request.urlopen(
            request,
            timeout=60
        ) as response, open(file_path, "wb") as output:

            while True:
                chunk = response.read(1024 * 1024)

                if not chunk:
                    break

                output.write(chunk)
                digest.update(chunk)

        if os.path.getsize(file_path) == 0:
            raise RuntimeError("File cập nhật rỗng")

        expected_digest = asset.get("digest")

        if expected_digest:
            algorithm, expected_hash = expected_digest.split(":", 1)

            if algorithm.lower() != "sha256":
                raise RuntimeError("Không hỗ trợ thuật toán hash này")

            if digest.hexdigest().lower() != expected_hash.lower():
                raise RuntimeError("SHA-256 không khớp!")

        return file_path

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        raise


def launch_updater(new_exe):
    """Thay thế EXE sau khi ứng dụng hiện tại đóng."""

    if not getattr(sys, "frozen", False):
        raise RuntimeError(
            "Auto Update chỉ hoạt động trong bản EXE"
        )

    current_exe = os.path.abspath(sys.executable)

    def ps_quote(value):
        return "'" + value.replace("'", "''") + "'"

    script = f"""
$source = {ps_quote(os.path.abspath(new_exe))}
$target = {ps_quote(current_exe)}
$processId = {os.getpid()}

Wait-Process -Id $processId -ErrorAction SilentlyContinue

$updated = $false

for ($i = 0; $i -lt 20; $i++) {{
    try {{
        Copy-Item -LiteralPath $source -Destination $target -Force
        $updated = $true
        break
    }}
    catch {{
        Start-Sleep -Seconds 1
    }}
}}

if ($updated) {{
    Start-Process -FilePath $target
    Remove-Item -LiteralPath $source -Force -ErrorAction SilentlyContinue
}}
else {{
    Write-Output "Update failed"
}}
"""

    script_fd, script_path = tempfile.mkstemp(
        prefix="AutoPlunderUpdater_",
        suffix=".ps1"
    )

    with os.fdopen(script_fd, "w", encoding="utf-8") as file:
        file.write(script)

    flags = (
        subprocess.CREATE_NO_WINDOW
        | subprocess.DETACHED_PROCESS
    )

    subprocess.Popen(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            script_path
        ],
        creationflags=flags,
        close_fds=True
    )
