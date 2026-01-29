"""USB device detection."""
import hashlib
import sys
from pathlib import Path
from ..utils.platform import run_command, read_file


def detect_usb_devices():
    """Detect USB devices."""
    if sys.platform == "linux":
        return detect_usb_linux()
    elif sys.platform == "win32":
        return detect_usb_windows()
    elif sys.platform == "darwin":
        return detect_usb_macos()
    else:
        return []


def detect_usb_linux():
    """Detect USB devices on Linux."""
    devices = []
    
    # Parse /sys/bus/usb/devices/
    usb_devices_path = Path("/sys/bus/usb/devices")
    if usb_devices_path.exists():
        for entry in usb_devices_path.iterdir():
            device_name = entry.name
            # Skip if not a USB device directory
            if "-" not in device_name and not device_name.startswith("usb"):
                continue
            
            device_dir = entry
            vid = read_usb_file(device_dir, "idVendor")
            pid = read_usb_file(device_dir, "idProduct")
            serial = read_usb_file(device_dir, "serial")
            product = read_usb_file(device_dir, "product") or "Unknown"
            manufacturer = read_usb_file(device_dir, "manufacturer") or "Unknown"
            
            if vid and pid:
                fingerprint = generate_usb_fingerprint(vid, pid, serial, product)
                devices.append({
                    "vid": vid,
                    "pid": pid,
                    "serial": serial,
                    "product": product,
                    "manufacturer": manufacturer,
                    "fingerprint": fingerprint,
                })
    
    return devices


def read_usb_file(device_dir, filename):
    """Read a USB device file."""
    file_path = device_dir / filename
    if file_path.exists():
        content = read_file(str(file_path))
        return content if content else None
    return None


def detect_usb_macos():
    """Detect USB devices on macOS."""
    devices = []
    
    output = run_command(["system_profiler", "SPUSBDataType"])
    if not output:
        return devices
    
    current_device = None
    
    for line in output.split("\n"):
        line = line.strip()
        
        if line.startswith("Product ID:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                pid = parts[1].strip()
                if current_device:
                    devices.append(current_device)
                current_device = {
                    "vid": "Unknown",
                    "pid": pid,
                    "serial": None,
                    "product": "Unknown",
                    "manufacturer": "Unknown",
                    "fingerprint": "",
                }
        elif line.startswith("Vendor ID:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                vid = parts[1].strip()
                if current_device:
                    current_device["vid"] = vid
                else:
                    current_device = {
                        "vid": vid,
                        "pid": "Unknown",
                        "serial": None,
                        "product": "Unknown",
                        "manufacturer": "Unknown",
                        "fingerprint": "",
                    }
        elif line.startswith("Serial Number:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                serial = parts[1].strip()
                if current_device:
                    current_device["serial"] = serial
        elif line.startswith("Product Name:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                product = parts[1].strip()
                if current_device:
                    current_device["product"] = product
        elif line.startswith("Manufacturer:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                manufacturer = parts[1].strip()
                if current_device:
                    current_device["manufacturer"] = manufacturer
        elif not line and current_device:
            if current_device["vid"] != "Unknown" and current_device["pid"] != "Unknown":
                current_device["fingerprint"] = generate_usb_fingerprint(
                    current_device["vid"],
                    current_device["pid"],
                    current_device["serial"],
                    current_device["product"]
                )
                devices.append(current_device)
                current_device = None
    
    # Push last device if exists
    if current_device and current_device["vid"] != "Unknown" and current_device["pid"] != "Unknown":
        current_device["fingerprint"] = generate_usb_fingerprint(
            current_device["vid"],
            current_device["pid"],
            current_device["serial"],
            current_device["product"]
        )
        devices.append(current_device)
    
    return devices


def detect_usb_windows():
    """Detect USB devices on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        entities = c.Win32_PnPEntity(PNPClass="USB")
        devices = []
        
        for entity in entities:
            pnp_id = entity.PNPDeviceID or ""
            
            # Extract VID and PID from PNPDeviceID
            vid = None
            pid = None
            
            for part in pnp_id.split("\\"):
                if part.startswith("VID_"):
                    vid = part[4:]
                elif part.startswith("PID_"):
                    pid = part[4:]
            
            if vid and pid:
                product = entity.Name or "Unknown"
                manufacturer = entity.Manufacturer or "Unknown"
                fingerprint = generate_usb_fingerprint(vid, pid, None, product)
                
                devices.append({
                    "vid": vid,
                    "pid": pid,
                    "serial": None,  # WMI doesn't always provide serial
                    "product": product,
                    "manufacturer": manufacturer,
                    "fingerprint": fingerprint,
                })
        
        return devices
    except Exception:
        return []


def generate_usb_fingerprint(vid, pid, serial, product):
    """Generate unique fingerprint for USB device."""
    serial_str = serial or ""
    input_str = f"{vid}:{pid}:{serial_str}:{product}"
    return hashlib.sha256(input_str.encode()).hexdigest()
