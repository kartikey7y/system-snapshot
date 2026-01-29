"""Motherboard detection."""
import sys
from ..utils.platform import run_command, read_file


def detect_motherboard():
    """Detect motherboard information."""
    if sys.platform == "linux":
        return detect_motherboard_linux()
    elif sys.platform == "win32":
        return detect_motherboard_windows()
    elif sys.platform == "darwin":
        return detect_motherboard_macos()
    else:
        return {
            "manufacturer": None,
            "model": None,
            "serial": None,
            "version": None,
        }


def detect_motherboard_linux():
    """Detect motherboard on Linux."""
    # Try dmidecode first
    output = run_command(["dmidecode", "--type", "baseboard"])
    if output:
        return parse_dmidecode_baseboard(output)
    
    # Fallback: try /sys/class/dmi/id/
    manufacturer = read_file("/sys/class/dmi/id/board_vendor")
    model = read_file("/sys/class/dmi/id/board_name")
    serial = read_file("/sys/class/dmi/id/board_serial")
    version = read_file("/sys/class/dmi/id/board_version")
    
    return {
        "manufacturer": manufacturer if manufacturer else None,
        "model": model if model else None,
        "serial": serial if serial and serial != "Not Specified" else None,
        "version": version if version else None,
    }


def parse_dmidecode_baseboard(output):
    """Parse dmidecode baseboard output."""
    info = {
        "manufacturer": None,
        "model": None,
        "serial": None,
        "version": None,
    }
    
    for line in output.split("\n"):
        if "Manufacturer:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                value = parts[1].strip()
                if value and value != "Not Specified":
                    info["manufacturer"] = value
        elif "Product Name:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                value = parts[1].strip()
                if value:
                    info["model"] = value
        elif "Serial Number:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                value = parts[1].strip()
                if value and value != "Not Specified":
                    info["serial"] = value
        elif "Version:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                value = parts[1].strip()
                if value and value != "Not Specified":
                    info["version"] = value
    
    return info


def detect_motherboard_windows():
    """Detect motherboard on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        boards = c.Win32_BaseBoard()
        if boards:
            board = boards[0]
            return {
                "manufacturer": board.Manufacturer,
                "model": board.Product,
                "serial": board.SerialNumber,
                "version": board.Version,
            }
    except Exception:
        pass
    
    return {
        "manufacturer": None,
        "model": None,
        "serial": None,
        "version": None,
    }


def detect_motherboard_macos():
    """Detect motherboard on macOS."""
    output = run_command(["system_profiler", "SPHardwareDataType"])
    if output:
        info = {
            "manufacturer": "Apple",
            "model": None,
            "serial": None,
            "version": None,
        }
        
        for line in output.split("\n"):
            line = line.strip()
            if line.startswith("Model Identifier:"):
                parts = line.split(":", 1)
                if len(parts) == 2:
                    info["model"] = parts[1].strip()
            elif line.startswith("Hardware UUID:"):
                parts = line.split(":", 1)
                if len(parts) == 2:
                    info["serial"] = parts[1].strip()
        
        return info
    
    return {
        "manufacturer": "Apple",
        "model": None,
        "serial": None,
        "version": None,
    }
