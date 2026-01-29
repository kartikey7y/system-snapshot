"""Snapshot capture logic."""
import hashlib
from datetime import datetime, timezone
from .schema import (
    Snapshot, HardwareSnapshot, SystemInfo,
    CpuInfo, MemoryModule, StorageDevice, GpuInfo,
    MotherboardInfo, BatteryInfo, NetworkAdapter, UsbDevice
)
from ..hardware import (
    detect_cpu, detect_memory, detect_storage, detect_gpu,
    detect_motherboard, detect_battery, detect_network_adapters,
    detect_usb_devices
)
from ..utils.platform import get_os_name, get_hostname, get_kernel_version


def capture_snapshot():
    """Capture current hardware snapshot."""
    cpu_data = detect_cpu()
    memory_data = detect_memory()
    storage_data = detect_storage()
    gpu_data = detect_gpu()
    motherboard_data = detect_motherboard()
    battery_data = detect_battery()
    network_data = detect_network_adapters()
    usb_data = detect_usb_devices()
    
    # Convert to schema objects
    cpu = CpuInfo(**cpu_data)
    memory = [MemoryModule(**m) for m in memory_data]
    storage = [StorageDevice(**s) for s in storage_data]
    gpu = [GpuInfo(**g) for g in gpu_data]
    motherboard = MotherboardInfo(**motherboard_data)
    battery = BatteryInfo(**battery_data) if battery_data else None
    network_adapters = [NetworkAdapter(**n) for n in network_data]
    usb_devices = [UsbDevice(**u) for u in usb_data]
    
    # Generate device fingerprint
    device_fingerprint = generate_device_fingerprint(
        cpu, memory, storage, gpu, motherboard,
        battery, network_adapters, usb_devices
    )
    
    return HardwareSnapshot(
        cpu=cpu,
        memory=memory,
        storage=storage,
        gpu=gpu,
        motherboard=motherboard,
        battery=battery,
        network_adapters=network_adapters,
        usb_devices=usb_devices,
        device_fingerprint=device_fingerprint,
    )


def create_full_snapshot():
    """Create complete snapshot with system info."""
    hardware = capture_snapshot()
    
    system = SystemInfo(
        os=get_os_name(),
        hostname=get_hostname(),
        kernel_version=get_kernel_version(),
    )
    
    return Snapshot(
        version="1.0",
        timestamp=datetime.now(timezone.utc),
        system=system,
        hardware=hardware,
        signature=None,
        encrypted=False,
    )


def generate_device_fingerprint(
    cpu, memory, storage, gpu, motherboard,
    battery, network_adapters, usb_devices
):
    """Generate device fingerprint from all hardware IDs."""
    hasher = hashlib.sha256()
    
    # CPU
    hasher.update(cpu.model.encode())
    hasher.update(cpu.vendor.encode())
    hasher.update(cpu.cores.to_bytes(4, 'little'))
    
    # Memory
    for mem in memory:
        hasher.update(mem.size_bytes.to_bytes(8, 'little'))
        if mem.serial:
            hasher.update(mem.serial.encode())
        if mem.part_number:
            hasher.update(mem.part_number.encode())
    
    # Storage
    for disk in storage:
        if disk.serial:
            hasher.update(disk.serial.encode())
        hasher.update(disk.device_path.encode())
    
    # GPU
    for g in gpu:
        hasher.update(g.model.encode())
        hasher.update(g.vendor.encode())
    
    # Motherboard
    if motherboard.manufacturer:
        hasher.update(motherboard.manufacturer.encode())
    if motherboard.model:
        hasher.update(motherboard.model.encode())
    if motherboard.serial:
        hasher.update(motherboard.serial.encode())
    
    # Battery
    if battery and battery.serial:
        hasher.update(battery.serial.encode())
    
    # Network adapters (MAC addresses)
    for adapter in network_adapters:
        if adapter.mac_address:
            hasher.update(adapter.mac_address.encode())
    
    # USB devices (fingerprints)
    for usb in usb_devices:
        hasher.update(usb.fingerprint.encode())
    
    return hasher.hexdigest()
