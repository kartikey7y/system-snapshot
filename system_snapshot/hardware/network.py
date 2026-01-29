"""Network adapter detection."""
import sys
from pathlib import Path
from ..utils.platform import run_command, read_file


def detect_network_adapters():
    """Detect network adapters."""
    if sys.platform == "linux":
        return detect_network_linux()
    elif sys.platform == "win32":
        return detect_network_windows()
    elif sys.platform == "darwin":
        return detect_network_macos()
    else:
        return []


def detect_network_linux():
    """Detect network adapters on Linux."""
    adapters = []
    
    # Read /sys/class/net for network interfaces
    net_path = Path("/sys/class/net")
    if net_path.exists():
        for entry in net_path.iterdir():
            name = entry.name
            
            # Skip loopback
            if name == "lo":
                continue
            
            mac_address = read_file(f"/sys/class/net/{name}/address")
            adapter_type = detect_adapter_type(name)
            
            adapters.append({
                "name": name,
                "mac_address": mac_address if mac_address else None,
                "adapter_type": adapter_type,
                "manufacturer": None,
            })
    
    return adapters


def detect_adapter_type(name):
    """Detect adapter type from name."""
    if name.startswith(("eth", "enp", "ens")):
        return "Ethernet"
    elif name.startswith(("wlan", "wlp", "wifi")):
        return "Wireless"
    elif name.startswith(("wwan", "usb")):
        return "USB"
    else:
        return "Unknown"


def detect_network_windows():
    """Detect network adapters on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        adapters = c.Win32_NetworkAdapter(PhysicalAdapter=True)
        result = []
        for adapter in adapters:
            result.append({
                "name": adapter.Name or "Unknown",
                "mac_address": adapter.MACAddress,
                "adapter_type": adapter.AdapterType or "Unknown",
                "manufacturer": adapter.Manufacturer,
            })
        return result
    except Exception:
        return []


def detect_network_macos():
    """Detect network adapters on macOS."""
    adapters = []
    
    output = run_command(["networksetup", "-listallhardwareports"])
    if not output:
        return adapters
    
    current_adapter = None
    
    for line in output.split("\n"):
        line = line.strip()
        
        if line.startswith("Hardware Port:"):
            parts = line.split(":", 1)
            if len(parts) == 2:
                if current_adapter:
                    adapters.append(current_adapter)
                current_adapter = {
                    "name": parts[1].strip(),
                    "mac_address": None,
                    "adapter_type": "Unknown",
                    "manufacturer": None,
                }
        elif line.startswith("Device:"):
            parts = line.split(":", 1)
            if len(parts) == 2 and current_adapter:
                current_adapter["name"] = parts[1].strip()
        elif line.startswith("Ethernet Address:"):
            parts = line.split(":", 1)
            if len(parts) == 2 and current_adapter:
                current_adapter["mac_address"] = parts[1].strip()
    
    if current_adapter:
        adapters.append(current_adapter)
    
    return adapters
