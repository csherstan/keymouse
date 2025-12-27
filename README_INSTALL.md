# KeyMouse Installation Guide

## System Requirements

- Ubuntu 22.04 or later
- Python 3.13 or later
- X11 display server (Wayland support coming later)

## System Dependencies

The following system packages are required:

```bash
# For PyGObject and GTK support (if using GTK backend):
sudo apt-get update
sudo apt-get install -y \
    libgirepository1.0-dev \
    libcairo2-dev \
    pkg-config \
    python3-dev \
    gir1.2-gtk-3.0 \
    python3-gi \
    python3-gi-cairo

# For X11 support:
sudo apt-get install -y \
    python3-tk \
    python3-xlib
```

## Python Dependencies

Install using uv:

```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment with system site packages
cd /path/to/keymouse
uv venv --system-site-packages .venv
source .venv/bin/activate

# Install dependencies
uv sync
```

## Permissions

For global keyboard listening, you may need to add your user to the `input` group:

```bash
sudo usermod -a -G input $USER
```

**Note**: You'll need to log out and log back in for group changes to take effect.

## Installation

```bash
# Development installation
uv pip install -e .

# Verify installation
keymouse --help
```

## Running

```bash
# Start the keyboard mouse controller
keymouse run

# Open configuration GUI
keymouse configure
```

## Troubleshooting

### PyGObject Installation Issues

If you encounter issues with PyGObject:

1. **Python 3.13 Compatibility**: PyGObject may have limited support for Python 3.13. Consider using Python 3.10 or 3.11:
   ```bash
   uv venv --python 3.11 .venv
   ```

2. **GTK Version Mismatch**: The latest PyGObject requires GTK 4 (`girepository-2.0`), but Ubuntu 22.04 ships with GTK 3. You can:
   - Install GTK 4 development libraries (if available)
   - Use the system-installed PyGObject by ensuring `--system-site-packages` is set
   - Switch to Tkinter backend (fallback option)

### Keyboard Listener Not Working

If the keyboard listener doesn't capture keys:

1. Check that you're in the `input` group: `groups | grep input`
2. Log out and back in after adding yourself to the group
3. On Wayland, switch to X11 session (limited Wayland support currently)

### Display Issues

If the overlay doesn't appear:

1. Ensure X11 is running: `echo $DISPLAY`
2. Check compositor compatibility
3. Try disabling compositor temporarily for testing
