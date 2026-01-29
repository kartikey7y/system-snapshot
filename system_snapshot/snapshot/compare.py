"""Snapshot comparison logic."""
from typing import List
from .schema import HardwareSnapshot
from ..utils.output import DiffEntry, ChangeType


def compare_snapshots(old: HardwareSnapshot, current: HardwareSnapshot) -> List[DiffEntry]:
    """Compare two snapshots and return differences."""
    diffs = []
    
    # Compare CPU
    if old.cpu.model != current.cpu.model or old.cpu.cores != current.cpu.cores:
        diffs.append(DiffEntry(
            component="CPU",
            change_type=ChangeType.CHANGED,
            details=f"Was: {old.cpu.model} ({old.cpu.cores} cores) → Now: {current.cpu.model} ({current.cpu.cores} cores)",
        ))
    else:
        diffs.append(DiffEntry(
            component="CPU",
            change_type=ChangeType.UNCHANGED,
            details=f"{current.cpu.model} ({current.cpu.cores} cores)",
        ))
    
    # Compare Memory
    compare_memory(old.memory, current.memory, diffs)
    
    # Compare Storage
    compare_storage(old.storage, current.storage, diffs)
    
    # Compare GPU
    compare_gpu(old.gpu, current.gpu, diffs)
    
    # Compare Motherboard
    compare_motherboard(old.motherboard, current.motherboard, diffs)
    
    # Compare Battery
    compare_battery(old.battery, current.battery, diffs)
    
    # Compare Network Adapters
    compare_network(old.network_adapters, current.network_adapters, diffs)
    
    # Compare USB Devices
    compare_usb(old.usb_devices, current.usb_devices, diffs)
    
    # Compare device fingerprint
    if old.device_fingerprint != current.device_fingerprint:
        diffs.append(DiffEntry(
            component="Device Fingerprint",
            change_type=ChangeType.CHANGED,
            details="Hardware configuration changed",
        ))
    
    return diffs


def compare_memory(old, current, diffs):
    """Compare memory modules."""
    old_map = {i: m for i, m in enumerate(old)}
    current_map = {i: m for i, m in enumerate(current)}
    
    # Check removed modules
    for idx, mem in old_map.items():
        if idx not in current_map:
            diffs.append(DiffEntry(
                component=f"RAM Slot {idx + 1}",
                change_type=ChangeType.REMOVED,
                details=f"{mem.size_bytes // (1024**3)} GB",
            ))
    
    # Check added/changed modules
    for idx, mem in current_map.items():
        if idx not in old_map:
            diffs.append(DiffEntry(
                component=f"RAM Slot {idx + 1}",
                change_type=ChangeType.ADDED,
                details=f"{mem.size_bytes // (1024**3)} GB",
            ))
        else:
            old_mem = old_map[idx]
            if old_mem.size_bytes != mem.size_bytes or old_mem.serial != mem.serial:
                diffs.append(DiffEntry(
                    component=f"RAM Slot {idx + 1}",
                    change_type=ChangeType.CHANGED,
                    details=f"Was: {old_mem.size_bytes // (1024**3)} GB → Now: {mem.size_bytes // (1024**3)} GB",
                ))
            else:
                diffs.append(DiffEntry(
                    component=f"RAM Slot {idx + 1}",
                    change_type=ChangeType.UNCHANGED,
                    details=f"{mem.size_bytes // (1024**3)} GB",
                ))


def compare_storage(old, current, diffs):
    """Compare storage devices."""
    old_by_serial = {d.serial: d for d in old if d.serial}
    current_by_serial = {d.serial: d for d in current if d.serial}
    
    # Check removed storage
    for serial, disk in old_by_serial.items():
        if serial not in current_by_serial:
            diffs.append(DiffEntry(
                component="Storage",
                change_type=ChangeType.REMOVED,
                details=f"{disk.model or 'Unknown'} (S/N: {serial})",
            ))
    
    # Check added/changed storage
    for serial, disk in current_by_serial.items():
        if serial not in old_by_serial:
            diffs.append(DiffEntry(
                component="Storage",
                change_type=ChangeType.ADDED,
                details=f"{disk.model or 'Unknown'} (S/N: {serial})",
            ))
        else:
            old_disk = old_by_serial[serial]
            if old_disk.size_bytes != disk.size_bytes:
                diffs.append(DiffEntry(
                    component="Storage",
                    change_type=ChangeType.CHANGED,
                    details=f"{disk.model or 'Unknown'} (S/N: {serial}) - Size changed",
                ))
            else:
                diffs.append(DiffEntry(
                    component="Storage",
                    change_type=ChangeType.UNCHANGED,
                    details=f"{disk.model or 'Unknown'} (S/N: {serial})",
                ))


def compare_gpu(old, current, diffs):
    """Compare GPUs."""
    if len(old) != len(current):
        diffs.append(DiffEntry(
            component="GPU",
            change_type=ChangeType.CHANGED,
            details=f"Count changed: {len(old)} → {len(current)}",
        ))
        return
    
    for i, (old_gpu, current_gpu) in enumerate(zip(old, current)):
        if old_gpu.model != current_gpu.model:
            diffs.append(DiffEntry(
                component=f"GPU {i + 1}",
                change_type=ChangeType.CHANGED,
                details=f"Was: {old_gpu.model} → Now: {current_gpu.model}",
            ))
        else:
            diffs.append(DiffEntry(
                component=f"GPU {i + 1}",
                change_type=ChangeType.UNCHANGED,
                details=current_gpu.model,
            ))


def compare_motherboard(old, current, diffs):
    """Compare motherboards."""
    if old.model != current.model or old.serial != current.serial:
        diffs.append(DiffEntry(
            component="Motherboard",
            change_type=ChangeType.CHANGED,
            details="Model or serial changed",
        ))
    else:
        diffs.append(DiffEntry(
            component="Motherboard",
            change_type=ChangeType.UNCHANGED,
            details=current.model or "Unknown",
        ))


def compare_battery(old, current, diffs):
    """Compare batteries."""
    if old is None and current is None:
        diffs.append(DiffEntry(
            component="Battery",
            change_type=ChangeType.UNCHANGED,
            details="No battery",
        ))
    elif old is None:
        diffs.append(DiffEntry(
            component="Battery",
            change_type=ChangeType.ADDED,
            details="Battery added",
        ))
    elif current is None:
        diffs.append(DiffEntry(
            component="Battery",
            change_type=ChangeType.REMOVED,
            details="Battery removed",
        ))
    else:
        if old.serial != current.serial:
            diffs.append(DiffEntry(
                component="Battery",
                change_type=ChangeType.CHANGED,
                details="Battery serial changed",
            ))
        else:
            diffs.append(DiffEntry(
                component="Battery",
                change_type=ChangeType.UNCHANGED,
                details=f"Capacity: {current.capacity_percent or 0}%",
            ))


def compare_network(old, current, diffs):
    """Compare network adapters."""
    old_by_mac = {a.mac_address: a for a in old if a.mac_address}
    current_by_mac = {a.mac_address: a for a in current if a.mac_address}
    
    for mac, adapter in old_by_mac.items():
        if mac not in current_by_mac:
            diffs.append(DiffEntry(
                component="Network Adapter",
                change_type=ChangeType.REMOVED,
                details=f"{adapter.name} ({mac})",
            ))
    
    for mac, adapter in current_by_mac.items():
        if mac not in old_by_mac:
            diffs.append(DiffEntry(
                component="Network Adapter",
                change_type=ChangeType.ADDED,
                details=f"{adapter.name} ({mac})",
            ))
        else:
            diffs.append(DiffEntry(
                component="Network Adapter",
                change_type=ChangeType.UNCHANGED,
                details=f"{adapter.name} ({mac})",
            ))


def compare_usb(old, current, diffs):
    """Compare USB devices."""
    old_by_fingerprint = {u.fingerprint: u for u in old}
    current_by_fingerprint = {u.fingerprint: u for u in current}
    
    # Check removed USB devices
    for fingerprint, usb in old_by_fingerprint.items():
        if fingerprint not in current_by_fingerprint:
            diffs.append(DiffEntry(
                component="USB Device",
                change_type=ChangeType.REMOVED,
                details=f"VID:{usb.vid} PID:{usb.pid} Serial:{usb.serial or 'N/A'}",
            ))
    
    # Check added/changed USB devices
    for fingerprint, usb in current_by_fingerprint.items():
        if fingerprint not in old_by_fingerprint:
            diffs.append(DiffEntry(
                component="USB Device",
                change_type=ChangeType.ADDED,
                details=f"VID:{usb.vid} PID:{usb.pid} Serial:{usb.serial or 'N/A'}",
            ))
        else:
            old_usb = old_by_fingerprint[fingerprint]
            # Check if same VID/PID but different serial (swapped device)
            if old_usb.vid == usb.vid and old_usb.pid == usb.pid and old_usb.serial != usb.serial:
                diffs.append(DiffEntry(
                    component="USB Device",
                    change_type=ChangeType.CHANGED,
                    details=f"VID:{usb.vid} PID:{usb.pid} Serial changed: {old_usb.serial or 'N/A'} → {usb.serial or 'N/A'}",
                ))
            else:
                diffs.append(DiffEntry(
                    component="USB Device",
                    change_type=ChangeType.UNCHANGED,
                    details=f"VID:{usb.vid} PID:{usb.pid} Serial:{usb.serial or 'N/A'}",
                ))
