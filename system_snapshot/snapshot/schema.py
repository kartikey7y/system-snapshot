"""Snapshot data structures."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class SystemInfo:
    """System information."""
    os: str
    hostname: str
    kernel_version: Optional[str] = None


@dataclass
class Signature:
    """Cryptographic signature."""
    public_key: str
    signature: str
    hash: str


@dataclass
class CpuInfo:
    """CPU information."""
    model: str
    cores: int
    threads: int
    frequency_mhz: Optional[int] = None
    vendor: str = "Unknown"


@dataclass
class MemoryModule:
    """Memory module information."""
    size_bytes: int
    slot: Optional[str] = None
    manufacturer: Optional[str] = None
    part_number: Optional[str] = None
    speed_mhz: Optional[int] = None
    serial: Optional[str] = None


@dataclass
class StorageDevice:
    """Storage device information."""
    device_path: str
    size_bytes: int
    device_type: str
    serial: Optional[str] = None
    model: Optional[str] = None


@dataclass
class GpuInfo:
    """GPU information."""
    model: str
    vendor: str
    memory_bytes: Optional[int] = None


@dataclass
class MotherboardInfo:
    """Motherboard information."""
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    serial: Optional[str] = None
    version: Optional[str] = None


@dataclass
class BatteryInfo:
    """Battery information."""
    capacity_percent: Optional[int] = None
    health_percent: Optional[int] = None
    serial: Optional[str] = None
    manufacturer: Optional[str] = None
    model: Optional[str] = None


@dataclass
class NetworkAdapter:
    """Network adapter information."""
    name: str
    adapter_type: str
    mac_address: Optional[str] = None
    manufacturer: Optional[str] = None


@dataclass
class UsbDevice:
    """USB device information."""
    vid: str
    pid: str
    product: str
    manufacturer: str
    fingerprint: str
    serial: Optional[str] = None


@dataclass
class HardwareSnapshot:
    """Complete hardware snapshot."""
    cpu: CpuInfo
    memory: List[MemoryModule]
    storage: List[StorageDevice]
    gpu: List[GpuInfo]
    motherboard: MotherboardInfo
    network_adapters: List[NetworkAdapter]
    usb_devices: List[UsbDevice]
    device_fingerprint: str
    battery: Optional[BatteryInfo] = None


@dataclass
class Snapshot:
    """Complete system snapshot."""
    version: str
    timestamp: datetime
    system: SystemInfo
    hardware: HardwareSnapshot
    signature: Optional[Signature] = None
    encrypted: bool = False
