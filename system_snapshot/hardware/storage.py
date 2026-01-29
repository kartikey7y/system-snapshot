"""Storage device detection."""
import os
import sys
from pathlib import Path
from ..utils.platform import run_command, read_file


def detect_storage():
    """Detect storage devices."""
    if sys.platform == "linux":
        return detect_storage_linux()
    elif sys.platform == "win32":
        return detect_storage_windows()
    elif sys.platform == "darwin":
        return detect_storage_macos()
    else:
        return []


def detect_storage_linux():
    """Detect storage on Linux."""
    devices = []
    
    # Read /sys/block for block devices
    sys_block = Path("/sys/block")
    if sys_block.exists():
        for entry in sys_block.iterdir():
            name = entry.name
            if name.startswith(("sd", "nvme", "hd")):
                device_path = f"/dev/{name}"
                serial = read_storage_serial(name)
                model = read_storage_model(name)
                size = read_storage_size(name)
                device_type = detect_device_type(name, model)
                
                devices.append({
                    "device_path": device_path,
                    "serial": serial,
                    "model": model,
                    "size_bytes": size,
                    "device_type": device_type,
                })
    
    return devices


def read_storage_serial(device):
    """Read storage serial number."""
    # Try /sys/block/{device}/serial
    serial = read_file(f"/sys/block/{device}/serial")
    if serial:
        return serial
    
    # Try /dev/disk/by-id/ symlinks
    by_id = Path("/dev/disk/by-id")
    if by_id.exists():
        for link in by_id.iterdir():
            if device in link.name:
                # Extract serial from link name
                parts = link.name.split("_")
                if parts:
                    serial_part = parts[-1]
                    if len(serial_part) > 8:
                        return serial_part
    
    return None


def read_storage_model(device):
    """Read storage model."""
    model = read_file(f"/sys/block/{device}/device/model")
    return model if model else None


def read_storage_size(device):
    """Read storage size."""
    size_str = read_file(f"/sys/block/{device}/size")
    if size_str:
        try:
            sectors = int(size_str)
            return sectors * 512
        except ValueError:
            pass
    return 0


def detect_device_type(device, model):
    """Detect if device is SSD or HDD."""
    if device.startswith("nvme"):
        return "SSD"
    
    if model:
        model_lower = model.lower()
        if "ssd" in model_lower or "solid" in model_lower:
            return "SSD"
    
    # Check rotational flag
    rotational = read_file(f"/sys/block/{device}/queue/rotational")
    if rotational == "0":
        return "SSD"
    
    return "HDD"


def detect_storage_windows():
    """Detect storage on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        drives = c.Win32_DiskDrive()
        devices = []
        for drive in drives:
            media_type = drive.MediaType or ""
            device_type = "SSD" if "SSD" in media_type or "Fixed" in media_type else "HDD"
            devices.append({
                "device_path": drive.DeviceID or "Unknown",
                "serial": drive.SerialNumber,
                "model": drive.Model,
                "size_bytes": int(drive.Size) if drive.Size else 0,
                "device_type": device_type,
            })
        return devices
    except Exception:
        return []


def detect_storage_macos():
    """Detect storage on macOS."""
    devices = []
    
    output = run_command(["diskutil", "list"])
    if output:
        for line in output.split("\n"):
            if "/dev/disk" in line:
                parts = line.split()
                if parts:
                    device_path = parts[0]
                    info_output = run_command(["diskutil", "info", device_path])
                    if info_output:
                        serial = extract_macos_serial(info_output)
                        model = extract_macos_model(info_output)
                        size = extract_macos_size(info_output)
                        device_type = "SSD" if "Solid State" in info_output or "SSD" in info_output else "HDD"
                        
                        devices.append({
                            "device_path": device_path,
                            "serial": serial,
                            "model": model,
                            "size_bytes": size,
                            "device_type": device_type,
                        })
    
    return devices


def extract_macos_serial(info):
    """Extract serial from macOS diskutil info."""
    for line in info.split("\n"):
        if "Volume UUID:" in line or "Disk / Partition UUID:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                return parts[1].strip()
    return None


def extract_macos_model(info):
    """Extract model from macOS diskutil info."""
    for line in info.split("\n"):
        if "Device / Media Name:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                return parts[1].strip()
    return None


def extract_macos_size(info):
    """Extract size from macOS diskutil info."""
    for line in info.split("\n"):
        if "Disk Size:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                size_part = parts[1].strip()
                # Parse like "500.1 GB (500107862016 Bytes)"
                if "(" in size_part:
                    bytes_part = size_part.split("(")[1]
                    bytes_str = bytes_part.split()[0]
                    try:
                        return int(bytes_str)
                    except ValueError:
                        pass
    return 0
