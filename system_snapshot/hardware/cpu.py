"""CPU detection."""
import platform
import psutil
import sys
from ..utils.platform import run_command, read_file


def detect_cpu():
    """Detect CPU information."""
    if sys.platform == "linux":
        return detect_cpu_linux()
    elif sys.platform == "win32":
        return detect_cpu_windows()
    elif sys.platform == "darwin":
        return detect_cpu_macos()
    else:
        # Fallback to psutil
        return {
            "model": platform.processor() or "Unknown",
            "cores": psutil.cpu_count(logical=False) or 1,
            "threads": psutil.cpu_count(logical=True) or 1,
            "frequency_mhz": None,
            "vendor": "Unknown",
        }


def detect_cpu_linux():
    """Detect CPU on Linux."""
    cpuinfo = read_file("/proc/cpuinfo")
    
    model = "Unknown"
    vendor = "Unknown"
    cores = 1
    threads = 0
    frequency_mhz = None
    
    for line in cpuinfo.split("\n"):
        if line.startswith("model name"):
            model = line.split(":", 1)[1].strip() if ":" in line else "Unknown"
        elif line.startswith("vendor_id"):
            vendor = line.split(":", 1)[1].strip() if ":" in line else "Unknown"
        elif line.startswith("cpu MHz"):
            try:
                freq_str = line.split(":", 1)[1].strip() if ":" in line else ""
                frequency_mhz = int(float(freq_str))
            except (ValueError, IndexError):
                pass
        elif line.startswith("processor"):
            threads += 1
    
    # Count physical cores
    nproc_output = run_command(["nproc"])
    if nproc_output:
        try:
            cores = int(nproc_output)
        except ValueError:
            cores = threads
    
    if cores == 0:
        cores = threads
    
    return {
        "model": model,
        "cores": cores,
        "threads": threads,
        "frequency_mhz": frequency_mhz,
        "vendor": vendor,
    }


def detect_cpu_windows():
    """Detect CPU on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        processors = c.Win32_Processor()
        if processors:
            proc = processors[0]
            return {
                "model": proc.Name or "Unknown",
                "cores": proc.NumberOfCores or 1,
                "threads": proc.NumberOfLogicalProcessors or 1,
                "frequency_mhz": proc.MaxClockSpeed,
                "vendor": extract_vendor(proc.Name or ""),
            }
    except Exception:
        pass
    
    # Fallback
    return {
        "model": platform.processor() or "Unknown",
        "cores": psutil.cpu_count(logical=False) or 1,
        "threads": psutil.cpu_count(logical=True) or 1,
        "frequency_mhz": None,
        "vendor": "Unknown",
    }


def detect_cpu_macos():
    """Detect CPU on macOS."""
    model = run_command(["sysctl", "-n", "machdep.cpu.brand_string"]) or "Unknown"
    
    cores_str = run_command(["sysctl", "-n", "hw.physicalcpu"])
    cores = int(cores_str) if cores_str.isdigit() else 1
    
    threads_str = run_command(["sysctl", "-n", "hw.logicalcpu"])
    threads = int(threads_str) if threads_str.isdigit() else cores
    
    freq_str = run_command(["sysctl", "-n", "hw.cpufrequency"])
    freq_mhz = None
    if freq_str.isdigit():
        freq_mhz = int(int(freq_str) / 1_000_000)
    
    return {
        "model": model,
        "cores": cores,
        "threads": threads,
        "frequency_mhz": freq_mhz,
        "vendor": extract_vendor(model),
    }


def extract_vendor(name):
    """Extract vendor from CPU name."""
    name_lower = name.lower()
    if "intel" in name_lower:
        return "Intel"
    elif "amd" in name_lower:
        return "AMD"
    elif "apple" in name_lower:
        return "Apple"
    else:
        return "Unknown"
