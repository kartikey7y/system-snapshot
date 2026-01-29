# Example Snapshot Output

This document shows an example of what a snapshot file looks like.

## Example Snapshot JSON

```json
{
  "version": "1.0",
  "timestamp": "2026-01-29T14:30:00Z",
  "system": {
    "os": "Linux",
    "hostname": "laptop",
    "kernel_version": "6.14.0-27-generic"
  },
  "hardware": {
    "cpu": {
      "model": "Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz",
      "cores": 6,
      "threads": 12,
      "frequency_mhz": 2600,
      "vendor": "Intel"
    },
    "memory": [
      {
        "slot": "ChannelA-DIMM0",
        "size_bytes": 8589934592,
        "manufacturer": "Samsung",
        "part_number": "M471A1K43CB1-CTD",
        "speed_mhz": 2667,
        "serial": "12345678"
      },
      {
        "slot": "ChannelB-DIMM0",
        "size_bytes": 8589934592,
        "manufacturer": "Samsung",
        "part_number": "M471A1K43CB1-CTD",
        "speed_mhz": 2667,
        "serial": "87654321"
      }
    ],
    "storage": [
      {
        "device_path": "/dev/nvme0n1",
        "serial": "S3Z1NX0K123456",
        "model": "Samsung SSD 860 EVO 500GB",
        "size_bytes": 500107862016,
        "device_type": "SSD"
      }
    ],
    "gpu": [
      {
        "model": "NVIDIA GeForce GTX 1660 Ti",
        "vendor": "NVIDIA",
        "memory_bytes": 6442450944
      },
      {
        "model": "Intel UHD Graphics 630",
        "vendor": "Intel",
        "memory_bytes": null
      }
    ],
    "motherboard": {
      "manufacturer": "ASUS",
      "model": "ROG Strix G531GU",
      "serial": "G531GU123456789",
      "version": "1.0"
    },
    "battery": {
      "capacity_percent": 85,
      "health_percent": 92,
      "serial": "BAT123456",
      "manufacturer": "ASUS",
      "model": "ASUS Battery"
    },
    "network_adapters": [
      {
        "name": "wlan0",
        "mac_address": "aa:bb:cc:dd:ee:ff",
        "adapter_type": "Wireless",
        "manufacturer": "Intel"
      },
      {
        "name": "eth0",
        "mac_address": "11:22:33:44:55:66",
        "adapter_type": "Ethernet",
        "manufacturer": "Realtek"
      }
    ],
    "usb_devices": [
      {
        "vid": "0951",
        "pid": "1666",
        "serial": "001478544887",
        "product": "DataTraveler 3.0",
        "manufacturer": "Kingston",
        "fingerprint": "a1b2c3d4e5f6..."
      },
      {
        "vid": "046d",
        "pid": "c077",
        "serial": null,
        "product": "USB Optical Mouse",
        "manufacturer": "Logitech",
        "fingerprint": "f6e5d4c3b2a1..."
      }
    ],
    "device_fingerprint": "sha256_hash_of_all_hardware_identifiers"
  },
  "signature": {
    "public_key": "ed25519_public_key_hex",
    "signature": "ed25519_signature_hex",
    "hash": "sha256_hash_of_snapshot_content"
  },
  "encrypted": false
}
```

## Example Diff Output

```
Component          | Status     | Details
───────────────────┼────────────┼─────────────────────────
CPU                | UNCHANGED  | Intel Core i7-9750H (6 cores)
RAM Slot 1         | UNCHANGED  | 8 GB
RAM Slot 2         | CHANGED    | Was: 8 GB → Now: 16 GB
Storage            | UNCHANGED  | Samsung SSD 860 EVO (S/N: S3Z1NX0K123456)
GPU 1              | UNCHANGED  | NVIDIA GeForce GTX 1660 Ti
GPU 2              | UNCHANGED  | Intel UHD Graphics 630
Motherboard        | UNCHANGED  | ROG Strix G531GU
Battery            | UNCHANGED  | Capacity: 85%
Network Adapter    | UNCHANGED  | wlan0 (aa:bb:cc:dd:ee:ff)
Network Adapter    | UNCHANGED  | eth0 (11:22:33:44:55:66)
USB Device         | REMOVED    | VID:0951 PID:1666 Serial:001478544887
USB Device         | ADDED      | VID:0951 PID:1666 Serial:987654321000
USB Device         | UNCHANGED  | VID:046d PID:c077 Serial:N/A

Summary:
  Unchanged: 9
  Changed: 1
  Added: 1
  Removed: 1
```

## USB Device Change Detection Example

**Scenario**: Pendrive swapped with identical model

**Before Repair:**
- USB Device: VID:0951 PID:1666 Serial:001478544887 (Kingston DataTraveler 3.0)

**After Repair:**
- USB Device: VID:0951 PID:1666 Serial:987654321000 (Kingston DataTraveler 3.0)

**Detection Result:**
- Same VID/PID but different serial number
- Status: **CHANGED** (device swapped)

This allows detection even when an identical model pendrive is swapped in place of the original.
