"""Memory detection."""
import sys
from ..utils.platform import run_command, read_file


def detect_memory():
    """Detect memory modules."""
    if sys.platform == "linux":
        return detect_memory_linux()
    elif sys.platform == "win32":
        return detect_memory_windows()
    elif sys.platform == "darwin":
        return detect_memory_macos()
    else:
        return []


def detect_memory_linux():
    """Detect memory on Linux."""
    # Try dmidecode first
    output = run_command(["dmidecode", "--type", "memory"])
    if output:
        return parse_dmidecode_memory(output)
    
    # Fallback to /proc/meminfo
    meminfo = read_file("/proc/meminfo")
    if meminfo:
        for line in meminfo.split("\n"):
            if line.startswith("MemTotal:"):
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        total_kb = int(parts[1])
                        return [{
                            "slot": None,
                            "size_bytes": total_kb * 1024,
                            "manufacturer": None,
                            "part_number": None,
                            "speed_mhz": None,
                            "serial": None,
                        }]
                    except ValueError:
                        pass
    
    return []


def parse_dmidecode_memory(output):
    """Parse dmidecode memory output."""
    modules = []
    current = {
        "slot": None,
        "size_bytes": 0,
        "manufacturer": None,
        "part_number": None,
        "speed_mhz": None,
        "serial": None,
    }
    
    for line in output.split("\n"):
        line = line.strip()
        if "Memory Device" in line and current["size_bytes"] > 0:
            modules.append(current.copy())
            current = {
                "slot": None,
                "size_bytes": 0,
                "manufacturer": None,
                "part_number": None,
                "speed_mhz": None,
                "serial": None,
            }
        elif "Size:" in line and "No Module" not in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                size_str = parts[1].strip()
                size_parts = size_str.split()
                if size_parts:
                    try:
                        mb = int(size_parts[0])
                        current["size_bytes"] = mb * 1024 * 1024
                    except ValueError:
                        pass
        elif "Locator:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["slot"] = parts[1].strip()
        elif "Manufacturer:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["manufacturer"] = parts[1].strip()
        elif "Part Number:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["part_number"] = parts[1].strip()
        elif "Speed:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                speed_str = parts[1].strip()
                speed_parts = speed_str.split()
                if speed_parts:
                    try:
                        current["speed_mhz"] = int(speed_parts[0])
                    except ValueError:
                        pass
        elif "Serial Number:" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                serial = parts[1].strip()
                if serial and serial != "Not Specified":
                    current["serial"] = serial
    
    if current["size_bytes"] > 0:
        modules.append(current)
    
    return modules


def detect_memory_windows():
    """Detect memory on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        memories = c.Win32_PhysicalMemory()
        return [{
            "slot": mem.DeviceLocator,
            "size_bytes": int(mem.Capacity) if mem.Capacity else 0,
            "manufacturer": mem.Manufacturer,
            "part_number": mem.PartNumber,
            "speed_mhz": int(mem.Speed) if mem.Speed else None,
            "serial": mem.SerialNumber,
        } for mem in memories]
    except Exception:
        return []


def detect_memory_macos():
    """Detect memory on macOS."""
    output = run_command(["system_profiler", "SPMemoryDataType"])
    if output:
        return parse_macos_memory(output)
    
    # Fallback
    memsize_str = run_command(["sysctl", "-n", "hw.memsize"])
    if memsize_str.isdigit():
        return [{
            "slot": None,
            "size_bytes": int(memsize_str),
            "manufacturer": None,
            "part_number": None,
            "speed_mhz": None,
            "serial": None,
        }]
    
    return []


def parse_macos_memory(output):
    """Parse macOS system_profiler memory output."""
    modules = []
    current = {
        "slot": None,
        "size_bytes": 0,
        "manufacturer": None,
        "part_number": None,
        "speed_mhz": None,
        "serial": None,
    }
    
    for line in output.split("\n"):
        line = line.strip()
        if line.startswith("Size:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                size_str = parts[1].strip()
                size_parts = size_str.split()
                if size_parts:
                    try:
                        gb = int(size_parts[0])
                        current["size_bytes"] = gb * 1024 * 1024 * 1024
                    except ValueError:
                        pass
        elif line.startswith("Manufacturer:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["manufacturer"] = parts[1].strip()
        elif line.startswith("Part Number:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["part_number"] = parts[1].strip()
        elif line.startswith("Speed:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                speed_str = parts[1].strip()
                speed_parts = speed_str.split()
                if speed_parts:
                    try:
                        current["speed_mhz"] = int(speed_parts[0])
                    except ValueError:
                        pass
        elif line.startswith("Serial Number:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                current["serial"] = parts[1].strip()
        elif "DIMM" in line and current["size_bytes"] > 0:
            modules.append(current.copy())
            current = {
                "slot": None,
                "size_bytes": 0,
                "manufacturer": None,
                "part_number": None,
                "speed_mhz": None,
                "serial": None,
            }
    
    if current["size_bytes"] > 0:
        modules.append(current)
    
    return modules
