"""Platform-specific utilities."""
import platform
import socket
import subprocess
import sys
from pathlib import Path


def get_os_name() -> str:
    """Get operating system name."""
    system = platform.system()
    if system == "Linux":
        return "Linux"
    elif system == "Windows":
        return "Windows"
    elif system == "Darwin":
        return "macOS"
    else:
        return "Unknown"


def get_hostname() -> str:
    """Get system hostname."""
    try:
        return socket.gethostname()
    except Exception:
        return "unknown"


def get_kernel_version() -> str:
    """Get kernel/OS version."""
    try:
        if sys.platform == "linux":
            with open("/proc/version", "r") as f:
                return f.read().split()[2]
        elif sys.platform == "win32":
            result = subprocess.run(
                ["cmd", "/C", "ver"],
                capture_output=True,
                text=True,
                check=False
            )
            if result.returncode == 0:
                return result.stdout.strip()
        elif sys.platform == "darwin":
            result = subprocess.run(
                ["uname", "-r"],
                capture_output=True,
                text=True,
                check=False
            )
            if result.returncode == 0:
                return result.stdout.strip()
    except Exception:
        pass
    return platform.release()


def run_command(cmd: list, check: bool = False) -> str:
    """Run a command and return stdout."""
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=check
        )
        if result.returncode == 0:
            return result.stdout.strip()
    except Exception:
        pass
    return ""


def read_file(path: str) -> str:
    """Read a file and return its contents."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().strip()
    except Exception:
        return ""
