"""Main CLI entry point."""
import click
import json
import sys
from pathlib import Path
from datetime import datetime
from getpass import getpass

from ..snapshot import create_full_snapshot, capture_snapshot, compare_snapshots
from ..snapshot.schema import Snapshot
from ..security import load_or_generate_keypair, add_signature_to_snapshot, verify_snapshot
from ..security.encryption import encrypt_snapshot_json, decrypt_snapshot_json
from ..utils.output import format_diff_table, ChangeType


@click.group()
def cli():
    """Cross-platform CLI tool for forensic hardware snapshotting and comparison."""
    pass


@cli.command()
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option("--password", "-p", is_flag=True, help="Encrypt snapshot with password")
@click.option("--key-path", type=click.Path(), help="Path to signing key directory")
def create(output, password, key_path):
    """Create a new hardware snapshot."""
    click.echo("Capturing hardware snapshot...")
    
    # Create snapshot
    snapshot = create_full_snapshot()
    
    # Sign snapshot
    click.echo("Signing snapshot...")
    signing_key, _ = load_or_generate_keypair()
    snapshot = add_signature_to_snapshot(snapshot, signing_key)
    
    # Serialize to JSON
    snapshot_dict = snapshot_to_dict(snapshot)
    json_str = json.dumps(snapshot_dict, indent=2, default=str)
    
    # Encrypt if password provided
    if password:
        click.echo("Encrypting snapshot...")
        pwd = getpass("Enter password for encryption: ")
        snapshot.encrypted = True
        json_str = encrypt_snapshot_json(json_str, pwd)
    
    # Determine output path
    if not output:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = f"system_snapshot_{timestamp}.json"
    
    # Write to file
    output_path = Path(output)
    output_path.write_text(json_str)
    click.echo(f"Snapshot saved to: {output_path}")


@cli.command()
@click.argument("snapshot_file", type=click.Path(exists=True))
@click.option("--password", "-p", help="Password for encrypted snapshots")
def verify(snapshot_file, password):
    """Verify snapshot against current hardware."""
    click.echo(f"Loading snapshot from: {snapshot_file}")
    
    # Read file
    file_content = Path(snapshot_file).read_text()
    
    # Decrypt if needed
    json_str = decrypt_if_needed(file_content, password)
    
    # Parse snapshot
    snapshot_dict = json.loads(json_str)
    snapshot = dict_to_snapshot(snapshot_dict)
    
    # Verify signature
    if snapshot.signature:
        click.echo("Verifying signature...")
        try:
            verify_snapshot(snapshot, snapshot.signature)
            click.echo("✓ Signature verified")
        except Exception as e:
            click.echo(f"✗ Signature verification failed: {e}", err=True)
            sys.exit(2)
    else:
        click.echo("⚠ No signature found in snapshot")
    
    # Compare with current hardware
    click.echo("Comparing with current hardware...")
    current_hardware = capture_snapshot()
    diffs = compare_snapshots(snapshot.hardware, current_hardware)
    
    has_changes = any(d.change_type != ChangeType.UNCHANGED for d in diffs)
    
    if has_changes:
        click.echo("\n✗ Hardware changes detected!")
        for diff in diffs:
            if diff.change_type != ChangeType.UNCHANGED:
                click.echo(f"  {diff.component}: {diff.details}")
        sys.exit(1)
    else:
        click.echo("\n✓ No hardware changes detected")
        sys.exit(0)


@cli.command()
@click.argument("snapshot_file", type=click.Path(exists=True))
@click.option("--password", "-p", help="Password for encrypted snapshots")
def diff(snapshot_file, password):
    """Show detailed differences between snapshot and current hardware."""
    click.echo(f"Loading snapshot from: {snapshot_file}")
    
    # Read file
    file_content = Path(snapshot_file).read_text()
    
    # Decrypt if needed
    json_str = decrypt_if_needed(file_content, password)
    
    # Parse snapshot
    snapshot_dict = json.loads(json_str)
    snapshot = dict_to_snapshot(snapshot_dict)
    
    # Compare with current hardware
    click.echo("Comparing with current hardware...\n")
    current_hardware = capture_snapshot()
    diffs = compare_snapshots(snapshot.hardware, current_hardware)
    
    # Display diff table
    click.echo(format_diff_table(diffs))
    
    # Summary
    unchanged_count = sum(1 for d in diffs if d.change_type == ChangeType.UNCHANGED)
    changed_count = sum(1 for d in diffs if d.change_type == ChangeType.CHANGED)
    added_count = sum(1 for d in diffs if d.change_type == ChangeType.ADDED)
    removed_count = sum(1 for d in diffs if d.change_type == ChangeType.REMOVED)
    
    click.echo("\nSummary:")
    click.echo(f"  Unchanged: {unchanged_count}")
    click.echo(f"  Changed: {changed_count}")
    click.echo(f"  Added: {added_count}")
    click.echo(f"  Removed: {removed_count}")


def decrypt_if_needed(file_content, password):
    """Decrypt file content if needed."""
    # Try to parse as regular JSON first
    try:
        data = json.loads(file_content)
        if isinstance(data, dict) and "ciphertext" in data:
            # Encrypted format
            if not password:
                password = getpass("Enter password to decrypt snapshot: ")
            return decrypt_snapshot_json(file_content, password)
        elif isinstance(data, dict) and data.get("encrypted"):
            # Snapshot with encrypted flag
            if not password:
                password = getpass("Enter password to decrypt snapshot: ")
            return decrypt_snapshot_json(file_content, password)
        else:
            # Regular JSON
            return file_content
    except json.JSONDecodeError:
        # Might be encrypted JSON
        if not password:
            password = getpass("Enter password to decrypt snapshot: ")
        return decrypt_snapshot_json(file_content, password)


def snapshot_to_dict(snapshot):
    """Convert snapshot to dictionary."""
    from dataclasses import asdict
    return asdict(snapshot)


def dict_to_snapshot(data):
    """Convert dictionary to snapshot."""
    from ..snapshot.schema import (
        Snapshot, HardwareSnapshot, SystemInfo, Signature,
        CpuInfo, MemoryModule, StorageDevice, GpuInfo,
        MotherboardInfo, BatteryInfo, NetworkAdapter, UsbDevice
    )
    
    # Convert nested dictionaries to objects
    system = SystemInfo(**data["system"])
    
    cpu_data = data["hardware"]["cpu"]
    cpu = CpuInfo(**cpu_data)
    
    memory = [MemoryModule(**m) for m in data["hardware"]["memory"]]
    storage = [StorageDevice(**s) for s in data["hardware"]["storage"]]
    gpu = [GpuInfo(**g) for g in data["hardware"]["gpu"]]
    motherboard = MotherboardInfo(**data["hardware"]["motherboard"])
    battery = BatteryInfo(**data["hardware"]["battery"]) if data["hardware"].get("battery") else None
    network_adapters = [NetworkAdapter(**n) for n in data["hardware"]["network_adapters"]]
    usb_devices = [UsbDevice(**u) for u in data["hardware"]["usb_devices"]]
    
    hardware = HardwareSnapshot(
        cpu=cpu,
        memory=memory,
        storage=storage,
        gpu=gpu,
        motherboard=motherboard,
        battery=battery,
        network_adapters=network_adapters,
        usb_devices=usb_devices,
        device_fingerprint=data["hardware"]["device_fingerprint"],
    )
    
    signature = None
    if data.get("signature"):
        signature = Signature(**data["signature"])
    
    # Parse timestamp
    timestamp_str = data["timestamp"]
    if isinstance(timestamp_str, str):
        from dateutil.parser import parse as parse_date
        timestamp = parse_date(timestamp_str)
    else:
        timestamp = timestamp_str
    
    return Snapshot(
        version=data["version"],
        timestamp=timestamp,
        system=system,
        hardware=hardware,
        signature=signature,
        encrypted=data.get("encrypted", False),
    )


def main():
    """Main entry point."""
    cli()


if __name__ == "__main__":
    main()
