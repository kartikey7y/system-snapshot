"""Hardware detection modules."""
from .cpu import detect_cpu
from .memory import detect_memory
from .storage import detect_storage
from .usb import detect_usb_devices
from .gpu import detect_gpu
from .motherboard import detect_motherboard
from .battery import detect_battery
from .network import detect_network_adapters

__all__ = [
    "detect_cpu",
    "detect_memory",
    "detect_storage",
    "detect_usb_devices",
    "detect_gpu",
    "detect_motherboard",
    "detect_battery",
    "detect_network_adapters",
]
