# KeyMouse

A keyboard-based mouse control application for Ubuntu that uses recursive grid subdivision to navigate the screen and control the mouse pointer entirely via keyboard.

## Features

- **Grid-based Navigation**: Divide the screen into a grid and recursively subdivide to pinpoint exact cursor locations
- **Full Mouse Control**: Move cursor, click (left/right/double), drag, and scroll - all from the keyboard
- **Multi-Monitor Support**: Automatically detects monitors and allows switching between them
- **Configurable**: Customize grid size, key bindings, colors, and visual appearance
- **State Machine**: Clean state management for navigation, dragging, and inactive modes
- **Transparent Overlay**: Non-intrusive visual feedback with configurable transparency

## How It Works

1. Press the trigger key (default: `Super_L` / Windows key) to activate the overlay
2. The screen is divided into a grid (default: 2×2)
3. Press a grid key (`h`, `j`, `k`, `l` for 2×2) to select a quadrant
4. The selected quadrant is subdivided into the same grid
5. Continue subdividing until you reach your target location
6. Press `Return` to move the cursor, or use action keys for clicks/drag/scroll
7. Press `Escape` to cancel at any time

### Multi-Monitor Support

- The overlay appears on the monitor containing the mouse cursor
- Press `,` to switch to the left monitor
- Press `.` to switch to the right monitor

### Mouse Actions

While the overlay is active:
- `f` - Left click at current selection
- `d` - Right click at current selection
- `g` - Double click at current selection
- `s` - Start drag operation at current selection
- `a` - End drag operation (after selecting endpoint)
- `w` - Scroll up
- `x` - Scroll down

## Installation

### System Requirements

- Ubuntu 22.04 or later
- Python 3.13+
- X11 display server (Wayland support coming later)

### System Dependencies

```bash
sudo apt-get install python3-tk python3-xlib
```

### Python Dependencies

This project uses [uv](https://github.com/astral-sh/uv) for dependency management:

```bash
# Install uv if you don't have it
curl -LsSf https://astral.sh/uv/install.sh | sh

# Clone the repository
cd ~/work
git clone <repository-url> keymouse
cd keymouse

# Install dependencies
uv sync
```

## Usage

### Running the Application

```bash
keymouse run
```

Or with a custom config file:

```bash
keymouse run --config-path /path/to/config.json
```

### Configuration

The configuration file is stored at `~/.config/keymouse/config.json`.

You can edit it manually or use the configuration GUI (coming soon):

```bash
keymouse configure
```

#### Default Configuration

```json
{
  "grid_config": {
    "rows": 2,
    "columns": 2,
    "min_width": 50,
    "min_height": 50,
    "line_color": "#FF0000",
    "line_width": 2,
    "label_color": "#FFFFFF",
    "label_size": 24,
    "background_alpha": 0.3
  },
  "key_bindings": {
    "trigger": "Super_L",
    "grid_keys": ["h", "j", "k", "l"],
    "confirm": "Return",
    "cancel": "Escape",
    "left_click": "f",
    "right_click": "d",
    "double_click": "g",
    "drag_start": "s",
    "drag_end": "a",
    "scroll_up": "w",
    "scroll_down": "x",
    "monitor_left": "comma",
    "monitor_right": "period"
  }
}
```

## Architecture

KeyMouse is built with a clean separation of concerns:

- **Models** ([models.py](src/keymouse/models.py)): Core data structures (Rectangle, GridCell, Monitor)
- **Configuration** ([config.py](src/keymouse/config.py)): JSON-based configuration with validation
- **State Management** ([state.py](src/keymouse/state.py)): State machine for app states
- **Grid Logic** ([grid/](src/keymouse/grid/)): Grid subdivision and navigation
- **Input** ([input/](src/keymouse/input/)): Keyboard listening and mouse control
- **Overlay** ([overlay/](src/keymouse/overlay/)): Visual feedback with Tkinter
- **Application** ([app.py](src/keymouse/app.py)): Main controller orchestrating all components

See [STATUS.md](STATUS.md) for detailed implementation status.

## Development

### Running Tests

```bash
# Run basic functionality tests
uv run python test_basic.py

# Run linter
uv run ruff check src/keymouse/

# Run type checker (when configured)
uv run mypy src/keymouse/
```

### Code Style

- Line length: 120 characters
- Type hints required for all functions
- Sphinx-style docstrings with examples
- `snake_case` for functions/variables, `CamelCase` for classes
- Prefer dataclasses over TypedDict/NamedTuple

## Roadmap

### ✅ Completed (v0.1)
- Core grid subdivision logic
- State management
- Mouse control (move, click, drag, scroll)
- Keyboard event listening
- Monitor detection
- Transparent overlay window
- Full application integration
- CLI interface

### 🚧 In Progress
- Testing on actual Ubuntu system with X11
- Web-based configuration GUI
- Better multi-monitor support (xrandr)

### 📋 Planned
- Unit and integration tests
- Wayland support
- Visual feedback improvements
- Performance optimizations
- Documentation and tutorials

## Known Limitations

1. **X11 Only**: Currently requires X11. Wayland support is planned.
2. **Basic Multi-Monitor**: Uses Tkinter for monitor detection, which has limitations. Will upgrade to xrandr.
3. **Permissions**: May require running with proper input permissions for global keyboard listening.

## Contributing

Contributions welcome! Please see [STATUS.md](STATUS.md) for current implementation status and TODO items.

## License

[Add your license here]

## Credits

Developed by Craig Sherstan
