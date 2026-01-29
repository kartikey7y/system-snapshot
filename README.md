# System Snapshot CLI Tool

A cross-platform command-line tool for creating forensic hardware snapshots and detecting hardware changes. Designed for anti-theft protection when sending devices for repair.

## Features

- **Comprehensive Hardware Detection**: Captures CPU, RAM, storage devices, GPU, motherboard, battery, network adapters, and USB devices
- **USB/Pendrive Tracking**: Detects USB device changes using VID/PID/serial number fingerprints
- **Cryptographic Security**: Ed25519 signatures for tamper detection and optional AES-256-GCM encryption
- **Cross-Platform**: Supports Linux, Windows, and macOS
- **Read-Only Operations**: All operations are non-destructive and read-only
- **Offline Operation**: Works completely offline after initial setup

## Language Choice: Python

This tool is implemented in Python for the following reasons:

- **Cross-Platform**: Excellent cross-platform support with standard library and platform-specific libraries
- **Rich Ecosystem**: Libraries like `psutil`, `cryptography`, `click` for hardware detection, security, and CLI
- **Easy Deployment**: Simple installation with pip, no compilation required
- **Rapid Development**: Fast iteration and easy maintenance
- **Security Libraries**: Mature cryptography libraries (`cryptography` package) for Ed25519 and AES-GCM
- **System Access**: `psutil` for cross-platform system info, `wmi` for Windows, platform-specific tools for Linux/macOS
- **CLI Framework**: `click` provides excellent CLI interface with automatic help generation

## Installation

### Prerequisites

1. Python 3.8 or higher
2. [uv](https://github.com/astral-sh/uv) - Fast Python package installer
3. System tools (optional but recommended):
   - **Linux**: `dmidecode` (for detailed memory info), `lspci` (for GPU detection)
   - **Windows**: Administrator privileges for WMI queries
   - **macOS**: Standard system tools (no additional requirements)

### Install uv

```bash
# Linux/macOS
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Or with pip
pip install uv
```

### Install from Source

```bash
# Clone or download the repository
cd system_snapshot

# Sync dependencies (creates virtual environment and installs package)
uv sync

# Or install with platform-specific dependencies
uv sync --extra windows  # For Windows
uv sync --extra linux    # For Linux
```

### Development Setup

```bash
# Sync with dev dependencies (creates .venv automatically)
uv sync --dev

# This will:
# - Create a virtual environment in .venv/
# - Install all dependencies from pyproject.toml
# - Install dev dependencies
# - Install the package in editable mode
```

### Using uv Commands

```bash
# Sync dependencies (recommended way)
uv sync

# Generate/update lock file
uv lock

# Run commands in the virtual environment
uv run system_snapshot create
uv run pytest tests/

# Add a new dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name

# Remove a dependency
uv remove package-name

# Show dependency tree
uv tree

# Update all dependencies
uv lock --upgrade
```

## Usage

### Create a Snapshot

Before sending your device for repair, create a snapshot:

```bash
# Basic snapshot (auto-generated filename)
system_snapshot create

# Specify output file
system_snapshot create --output laptop_before_repair.json

# Create encrypted snapshot
system_snapshot create --output laptop_before_repair.json --password
```

The snapshot will be automatically signed with an Ed25519 key pair (generated on first run and stored in `~/.system_snapshot/keys/`).

### Verify Snapshot

After getting your device back, verify against the snapshot:

```bash
# Verify snapshot (exits with code 0 if no changes, 1 if changes detected)
system_snapshot verify laptop_before_repair.json

# Verify encrypted snapshot
system_snapshot verify laptop_before_repair.json --password <password>
```

**Exit Codes:**
- `0`: No hardware changes detected
- `1`: Hardware changes detected
- `2`: Error occurred

### Show Detailed Differences

Get a human-readable diff of all changes:

```bash
# Show detailed diff
system_snapshot diff laptop_before_repair.json

# Diff encrypted snapshot
system_snapshot diff laptop_before_repair.json --password <password>
```

Example output:

```
Component          | Status     | Details
───────────────────┼────────────┼─────────────────────────
CPU                | UNCHANGED  | Intel Core i7-9750H (6 cores)
RAM Slot 1         | CHANGED    | Was: 8 GB → Now: 16 GB
USB Device         | ADDED      | VID:1234 PID:5678 Serial:ABC123
USB Device         | REMOVED    | VID:ABCD PID:EF01 Serial:XYZ789
Storage            | UNCHANGED  | Samsung SSD 860 EVO (S/N: S3Z1NX0K123456)
```

## USB/Pendrive Change Detection

The tool uses a sophisticated fingerprinting system to detect USB device changes:

1. **Unique Fingerprint**: Each USB device gets a fingerprint: `SHA256(VID:PID:Serial:ProductName)`
2. **Change Detection**:
   - **Removed**: Device in snapshot but not in current system
   - **Added**: Device in current system but not in snapshot
   - **Changed**: Same VID/PID but different serial number (device swapped)

**Example Scenario:**
- **Before**: Pendrive A with `VID:1234 PID:5678 Serial:ABC123`
- **After**: Pendrive B with `VID:1234 PID:5678 Serial:XYZ789` (same model, different device)
- **Detection**: Same VID/PID but different serial → **CHANGED**

This allows detection even if a pendrive is swapped with an identical model.

## Security Features

### Ed25519 Signing

- Automatic key pair generation on first run
- Keys stored in `~/.system_snapshot/keys/` with 600 permissions (owner read/write only)
- Signatures prevent tampering with snapshot data
- Public key embedded in snapshot for verification

### Optional Encryption

- AES-256-GCM encryption with PBKDF2 key derivation (100,000 iterations)
- Password-protected snapshots
- Salt and nonce stored with encrypted data

### Tamper Detection

- SHA256 hash of snapshot content
- Ed25519 signature verification
- Device fingerprint comparison

## Permissions

### Linux

- **Standard user**: Can read `/proc`, `/sys` for most hardware info
- **Root/sudo**: Required for `dmidecode` to get detailed memory slot information
- **Recommendation**: Run with `sudo` for complete hardware detection

### Windows

- **Administrator**: Required for WMI queries to access hardware information
- **Standard user**: Limited hardware detection

### macOS

- **Standard user**: Full access to hardware information via system tools

## Snapshot File Format

Snapshots are stored as JSON files with the following structure:

```json
{
  "version": "1.0",
  "timestamp": "2026-01-29T12:00:00Z",
  "system": {
    "os": "Linux",
    "hostname": "laptop",
    "kernel_version": "6.14.0"
  },
  "hardware": {
    "cpu": { ... },
    "memory": [ ... ],
    "storage": [ ... ],
    "gpu": [ ... ],
    "motherboard": { ... },
    "battery": { ... },
    "network_adapters": [ ... ],
    "usb_devices": [ ... ],
    "device_fingerprint": "sha256_hash_of_all_hardware_ids"
  },
  "signature": {
    "public_key": "...",
    "signature": "...",
    "hash": "..."
  },
  "encrypted": false
}
```

## Troubleshooting

### Linux: Missing Memory Information

If memory slot information is not available, install `dmidecode`:

```bash
sudo apt-get install dmidecode  # Debian/Ubuntu
sudo yum install dmidecode      # RHEL/CentOS
```

Then run with sudo:

```bash
sudo system_snapshot create
```

### Windows: WMI Permission Errors

Run the tool as Administrator:

1. Right-click Command Prompt or PowerShell
2. Select "Run as Administrator"
3. Execute the command

### macOS: Missing GPU Information

GPU detection relies on `system_profiler`. Ensure you're running on a Mac with a GPU.

### Python Import Errors

If you get import errors, ensure all dependencies are installed:

```bash
# With uv (recommended)
uv sync

# This will:
# - Create virtual environment if needed
# - Install all dependencies
# - Install the package in editable mode
```

### Using uv for Development

```bash
# Sync dependencies (creates .venv automatically if needed)
uv sync --dev

# Run commands without activating venv
uv run system_snapshot create
uv run pytest tests/
uv run black system_snapshot/

# Or activate the virtual environment manually
source .venv/bin/activate  # Linux/macOS
# or
.venv\Scripts\activate  # Windows

# Then run commands normally
system_snapshot create
pytest tests/
```

## Security Considerations

- **Read-Only**: All operations are read-only (no writes to system)
- **Key Storage**: Private keys stored with 600 permissions (owner read/write only)
- **Password Handling**: Passwords are not echoed to terminal
- **Signature Verification**: Always verify signatures before trusting snapshot data
- **Cryptography**: Uses the `cryptography` library, a well-maintained Python cryptography library

## Example Workflow

```bash
# 1. Before repair: Create snapshot
system_snapshot create --output before_repair.json --password

# 2. Store snapshot securely (backup to cloud, external drive, etc.)

# 3. After repair: Verify
system_snapshot verify before_repair.json --password <password>

# 4. If changes detected, view details
system_snapshot diff before_repair.json --password <password>
```

## Development

### Running Tests

```bash
# Sync dev dependencies
uv sync --dev

# Run tests
uv run pytest tests/

# Or with coverage
uv run pytest --cov=system_snapshot tests/
```

### Using uv for Dependency Management

```bash
# Generate lock file (recommended for reproducible builds)
uv lock

# Sync dependencies from lock file (installs everything)
uv sync

# Sync with dev dependencies
uv sync --dev

# Add a new dependency (updates pyproject.toml and lock file)
uv add click

# Add a dev dependency
uv add --dev pytest

# Remove a dependency
uv remove package-name

# Show dependency tree
uv tree

# Update all dependencies to latest compatible versions
uv lock --upgrade
```

### Project Structure

```
system_snapshot/
├── system_snapshot/
│   ├── hardware/      # Hardware detection modules
│   ├── snapshot/      # Snapshot capture and comparison
│   ├── security/      # Cryptography (signing, encryption)
│   ├── cli/          # CLI interface
│   └── utils/        # Utility functions
├── tests/            # Test files
├── pyproject.toml    # Python package configuration and dependencies
├── uv.lock          # Dependency lock file (generated by uv lock)
├── Makefile         # Convenience commands
└── README.md        # This file
```

### Quick Start with uv

```bash
# 1. Install uv (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone repository
cd system_snapshot

# 3. Sync dependencies (creates venv and installs everything)
uv sync

# 4. Use the tool
uv run system_snapshot create

# Or activate venv and use directly
source .venv/bin/activate  # Linux/macOS
system_snapshot create
```

## License

MIT License - See LICENSE file for details.

## Contributing

This is a security-critical tool. Please ensure all changes maintain:
- Read-only operations
- Proper error handling
- Cross-platform compatibility
- Security best practices
