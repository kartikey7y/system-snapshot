"""Battery detection."""
import sys
from pathlib import Path
from ..utils.platform import run_command, read_file


def detect_battery():
    """Detect battery information."""
    if sys.platform == "linux":
        return detect_battery_linux()
    elif sys.platform == "win32":
        return detect_battery_windows()
    elif sys.platform == "darwin":
        return detect_battery_macos()
    else:
        return None


def detect_battery_linux():
    """Detect battery on Linux."""
    power_supply = Path("/sys/class/power_supply")
    if not power_supply.exists():
        return None
    
    for entry in power_supply.iterdir():
        name = entry.name
        if name.startswith("BAT"):
            capacity = read_file(f"/sys/class/power_supply/{name}/capacity")
            capacity_full = read_file(f"/sys/class/power_supply/{name}/energy_full")
            capacity_now = read_file(f"/sys/class/power_supply/{name}/energy_now")
            health = read_file(f"/sys/class/power_supply/{name}/health")
            serial = read_file(f"/sys/class/power_supply/{name}/serial_number")
            manufacturer = read_file(f"/sys/class/power_supply/{name}/manufacturer")
            model = read_file(f"/sys/class/power_supply/{name}/model_name")
            
            capacity_percent = None
            if capacity:
                try:
                    capacity_percent = int(capacity)
                except ValueError:
                    pass
            
            health_percent = None
            if health:
                health_map = {
                    "Good": 100,
                    "Fair": 75,
                    "Poor": 50,
                }
                health_percent = health_map.get(health, None)
            
            # Calculate health from capacity if not available
            if health_percent is None:
                if capacity_full and capacity_now:
                    try:
                        full = int(capacity_full)
                        now = int(capacity_now)
                        if full > 0:
                            health_percent = int((now * 100) / full)
                    except ValueError:
                        pass
            
            return {
                "capacity_percent": capacity_percent,
                "health_percent": health_percent,
                "serial": serial if serial else None,
                "manufacturer": manufacturer if manufacturer else None,
                "model": model if model else None,
            }
    
    return None


def detect_battery_windows():
    """Detect battery on Windows."""
    try:
        import wmi
        c = wmi.WMI()
        batteries = c.Win32_Battery()
        if batteries:
            battery = batteries[0]
            capacity = int(battery.EstimatedChargeRemaining) if battery.EstimatedChargeRemaining else None
            design_capacity = int(battery.DesignCapacity) if battery.DesignCapacity else None
            full_charge = int(battery.FullChargeCapacity) if battery.FullChargeCapacity else None
            
            health = None
            if design_capacity and full_charge and design_capacity > 0:
                health = int((full_charge * 100) / design_capacity)
            
            return {
                "capacity_percent": capacity,
                "health_percent": health,
                "serial": None,
                "manufacturer": None,
                "model": battery.Name,
            }
    except Exception:
        pass
    
    return None


def detect_battery_macos():
    """Detect battery on macOS."""
    output = run_command(["ioreg", "-rn", "AppleSmartBattery"])
    if output:
        info = {
            "capacity_percent": None,
            "health_percent": None,
            "serial": None,
            "manufacturer": "Apple",
            "model": None,
        }
        
        for line in output.split("\n"):
            line = line.strip()
            if '"Serial"' in line:
                parts = line.split("=")
                if len(parts) == 2:
                    serial = parts[1].strip().strip('"')
                    if serial:
                        info["serial"] = serial
        
        return info
    
    return None
