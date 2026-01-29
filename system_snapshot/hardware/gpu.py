"""GPU detection."""
import sys
from pathlib import Path
from ..utils.platform import run_command, read_file


def detect_gpu():
    """Detect GPU information."""
    if sys.platform == "linux":
        return detect_gpu_linux()
    elif sys.platform == "win32":
        return detect_gpu_windows()
    elif sys.platform == "darwin":
        return detect_gpu_macos()
    else:
        return []


def detect_gpu_linux():
    """Detect GPU on Linux."""
    gpus = []
    
    # Try lspci first
    output = run_command(["lspci"])
    if output:
        for line in output.split("\n"):
            if any(keyword in line.lower() for keyword in ["vga", "3d", "display"]):
                parts = line.split(":", 1)
                if len(parts) == 2:
                    model = parts[1].strip()
                    vendor = extract_gpu_vendor(model)
                    gpus.append({
                        "model": model,
                        "vendor": vendor,
                        "memory_bytes": None,
                    })
    
    # Try nvidia-smi if available
    output = run_command(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    if output:
        for line in output.split("\n"):
            parts = line.split(",")
            if len(parts) >= 2:
                model = parts[0].strip()
                memory_str = parts[1].strip()
                memory_bytes = parse_memory_string(memory_str)
                gpus.append({
                    "model": model,
                    "vendor": "NVIDIA",
                    "memory_bytes": memory_bytes,
                })
    
    if not gpus:
        # Fallback: check /sys/class/drm
        drm_path = Path("/sys/class/drm")
        if drm_path.exists():
            for entry in drm_path.iterdir():
                name = entry.name
                if name.startswith("card") and "-" not in name:
                    uevent = read_file(f"/sys/class/drm/{name}/device/uevent")
                    if uevent:
                        for line in uevent.split("\n"):
                            if line.startswith("DRIVER="):
                                driver = line.split("=", 1)[1] if "=" in line else ""
                                gpus.append({
                                    "model": f"GPU ({driver})",
                                    "vendor": "Unknown",
                                    "memory_bytes": None,
                                })
                                break
    
    return gpus


def detect_gpu_macos():
    """Detect GPU on macOS."""
    gpus = []
    
    output = run_command(["system_profiler", "SPDisplaysDataType"])
    if not output:
        return gpus
    
    current_gpu = None
    
    for line in output.split("\n"):
        line = line.strip()
        
        if line.startswith("Chipset Model:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                if current_gpu:
                    gpus.append(current_gpu)
                current_gpu = {
                    "model": parts[1].strip(),
                    "vendor": "Unknown",
                    "memory_bytes": None,
                }
        elif line.startswith("VRAM") and current_gpu:
            parts = line.split(":", 1)
            if len(parts) == 2:
                memory_str = parts[1].strip()
                current_gpu["memory_bytes"] = parse_memory_string(memory_str)
    
    if current_gpu:
        gpus.append(current_gpu)
    
    return gpus


def detect_gpu_windows():
    """Detect GPU on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        controllers = c.Win32_VideoController()
        gpus = []
        for controller in controllers:
            name = controller.Name or "Unknown"
            memory = int(controller.AdapterRAM) if controller.AdapterRAM else None
            gpus.append({
                "model": name,
                "vendor": extract_gpu_vendor(name),
                "memory_bytes": memory,
            })
        return gpus
    except Exception:
        return []


def extract_gpu_vendor(model):
    """Extract GPU vendor from model name."""
    model_lower = model.lower()
    if "nvidia" in model_lower:
        return "NVIDIA"
    elif "amd" in model_lower or "radeon" in model_lower:
        return "AMD"
    elif "intel" in model_lower:
        return "Intel"
    elif "apple" in model_lower:
        return "Apple"
    else:
        return "Unknown"


def parse_memory_string(memory_str):
    """Parse memory string to bytes."""
    memory_str = memory_str.strip()
    parts = memory_str.split()
    if parts:
        try:
            num = float(parts[0])
            if "gb" in memory_str.lower() or "gib" in memory_str.lower():
                return int(num * 1024 * 1024 * 1024)
            elif "mb" in memory_str.lower() or "mib" in memory_str.lower():
                return int(num * 1024 * 1024)
            elif "kb" in memory_str.lower() or "kib" in memory_str.lower():
                return int(num * 1024)
            else:
                return int(num)
        except ValueError:
            pass
    return None
