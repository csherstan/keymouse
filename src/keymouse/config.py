"""Configuration management for KeyMouse application.

This module defines configuration dataclasses and handles persistence to/from JSON files.
Configuration includes key bindings, grid settings, and visual styling.

Examples:
    Loading and saving configuration::

        manager = ConfigManager()
        config = manager.load()
        config.key_bindings.trigger = "Alt_L"
        manager.save(config)

    Creating custom configuration::

        bindings = KeyBindings(trigger="Control_L", grid_keys=["a", "s", "d", "f"])
        grid_config = GridConfig(rows=2, cols=2)
        config = AppConfig(key_bindings=bindings, grid_config=grid_config)
"""

import json
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass
class KeyBindings:
    """Key bindings configuration for all application controls.

    All keys use X11 keysym names (e.g., "Return", "Escape", "Super_L").
    See https://www.x.org/releases/X11R7.7/doc/libX11/keys.html for valid names.

    Args:
        trigger: Key to activate the overlay (default: "Alt_R" - right Alt key)
        grid_keys: Keys mapped to grid cells in row-major order (default: HJKL vim keys for 2x2 grid)
        confirm: Key to confirm selection and move mouse (default: "Return")
        cancel: Key to cancel and hide overlay (default: "Escape")
        left_click: Key to perform left mouse click (default: "f")
        right_click: Key to perform right mouse click (default: "d")
        double_click: Key to perform double-click (default: "g")
        drag_start: Key to start drag operation (default: "s")
        drag_end: Key to end drag operation (default: "a")
        scroll_up: Key to scroll up (default: "w")
        scroll_down: Key to scroll down (default: "x")
        monitor_left: Key to move overlay to left monitor (default: ",")
        monitor_right: Key to move overlay to right monitor (default: ".")

    Examples:
        >>> bindings = KeyBindings()
        >>> bindings.trigger
        'Alt_R'
        >>> bindings.grid_keys
        ['j', 'k', 'l', ';']
    """

    trigger: str = "Alt_R"
    grid_keys: list[str] = field(default_factory=lambda: ["j", "k", "l", ";"])
    confirm: str = "Return"
    cancel: str = "Escape"
    left_click: str = "f"
    right_click: str = "d"
    double_click: str = "g"
    drag_start: str = "s"
    drag_end: str = "a"
    scroll_up: str = "w"
    scroll_down: str = "x"
    monitor_left: str = ","
    monitor_right: str = "."

    def validate(self) -> list[str]:
        """Validate key bindings for conflicts.

        Returns:
            List of error messages describing conflicts, empty if valid

        Examples:
            >>> bindings = KeyBindings()
            >>> bindings.validate()
            []
            >>> bindings.left_click = "h"  # Conflict with grid key
            >>> errors = bindings.validate()
            >>> len(errors) > 0
            True
        """
        errors: list[str] = []

        # Check grid_keys match grid dimensions
        if len(self.grid_keys) == 0:
            errors.append("grid_keys cannot be empty")

        # Collect all non-grid action keys
        action_keys = {
            "trigger": self.trigger,
            "confirm": self.confirm,
            "cancel": self.cancel,
            "left_click": self.left_click,
            "right_click": self.right_click,
            "double_click": self.double_click,
            "drag_start": self.drag_start,
            "drag_end": self.drag_end,
            "scroll_up": self.scroll_up,
            "scroll_down": self.scroll_down,
            "monitor_left": self.monitor_left,
            "monitor_right": self.monitor_right,
        }

        # Check for conflicts between action keys
        seen: dict[str, str] = {}
        for name, key in action_keys.items():
            if key in seen:
                errors.append(f"Key '{key}' is bound to both '{seen[key]}' and '{name}'")
            else:
                seen[key] = name

        # Check for conflicts between grid keys and action keys
        for grid_key in self.grid_keys:
            if grid_key in action_keys.values():
                action_name = [k for k, v in action_keys.items() if v == grid_key][0]
                errors.append(f"Grid key '{grid_key}' conflicts with action key '{action_name}'")

        # Check for duplicate grid keys
        if len(self.grid_keys) != len(set(self.grid_keys)):
            errors.append("grid_keys contains duplicates")

        return errors


@dataclass
class GridConfig:
    """Grid subdivision configuration.

    Args:
        rows: Number of rows in the grid (must be >= 1)
        columns: Number of columns in the grid (must be >= 1)
        min_width: Minimum cell width in pixels before stopping subdivision (must be >= 0, 0 = unlimited)
        min_height: Minimum cell height in pixels before stopping subdivision (must be >= 0, 0 = unlimited)
        line_color: Color for grid lines in hex format (e.g., "#FF0000" for red)
        line_width: Width of grid lines in pixels (must be > 0)
        label_color: Color for key labels in hex format
        label_size: Font size for key labels in points (must be > 0)
        background_alpha: Transparency of grid overlay background (0.0 = fully transparent, 1.0 = opaque, range: 0.0-1.0)
        dot_threshold: Minimum cell size (width or height) to show labels; below this shows dots (must be >= 0, 0 = always show labels)
        dot_radius: Radius of dots shown when cells are small, in pixels (must be > 0)

    Examples:
        >>> grid = GridConfig()
        >>> grid.rows
        2
        >>> grid.min_width
        50
    """

    rows: int = 2
    columns: int = 2
    min_width: int = 0
    min_height: int = 0
    line_color: str = "#FF0000"
    line_width: int = 2
    label_color: str = "#FFFFFF"
    label_size: int = 24
    background_alpha: float = 0.3
    dot_threshold: int = 80
    dot_radius: int = 4

    def validate(self) -> list[str]:
        """Validate grid configuration.

        Returns:
            List of error messages, empty if valid

        Examples:
            >>> grid = GridConfig()
            >>> grid.validate()
            []
            >>> grid.rows = 0
            >>> errors = grid.validate()
            >>> len(errors) > 0
            True
        """
        errors: list[str] = []

        if self.rows < 1:
            errors.append(f"rows must be >= 1, got {self.rows}")
        if self.columns < 1:
            errors.append(f"columns must be >= 1, got {self.columns}")
        if self.min_width < 0:
            errors.append(f"min_width must be >= 0, got {self.min_width}")
        if self.min_height < 0:
            errors.append(f"min_height must be >= 0, got {self.min_height}")
        if self.line_width <= 0:
            errors.append(f"line_width must be > 0, got {self.line_width}")
        if self.label_size <= 0:
            errors.append(f"label_size must be > 0, got {self.label_size}")
        if not (0.0 <= self.background_alpha <= 1.0):
            errors.append(f"background_alpha must be in range [0.0, 1.0], got {self.background_alpha}")
        if self.dot_threshold < 0:
            errors.append(f"dot_threshold must be >= 0, got {self.dot_threshold}")
        if self.dot_radius <= 0:
            errors.append(f"dot_radius must be > 0, got {self.dot_radius}")

        # Validate hex color format
        for color_name, color_value in [("line_color", self.line_color), ("label_color", self.label_color)]:
            if not (isinstance(color_value, str) and len(color_value) == 7 and color_value.startswith("#")):
                errors.append(f"{color_name} must be in format '#RRGGBB', got '{color_value}'")

        return errors


@dataclass
class AppConfig:
    """Main application configuration container.

    Args:
        key_bindings: Key binding configuration
        grid_config: Grid subdivision configuration

    Examples:
        >>> config = AppConfig()
        >>> config.key_bindings.trigger
        'Super_L'
        >>> config.grid_config.rows
        2
    """

    key_bindings: KeyBindings = field(default_factory=KeyBindings)
    grid_config: GridConfig = field(default_factory=GridConfig)

    def validate(self) -> list[str]:
        """Validate entire configuration.

        Returns:
            List of all validation errors, empty if valid

        Examples:
            >>> config = AppConfig()
            >>> config.validate()
            []
        """
        errors: list[str] = []
        errors.extend(self.key_bindings.validate())
        errors.extend(self.grid_config.validate())

        # Cross-validation: check grid_keys length matches grid dimensions
        expected_keys = self.grid_config.rows * self.grid_config.columns
        actual_keys = len(self.key_bindings.grid_keys)
        if expected_keys != actual_keys:
            errors.append(
                f"grid_keys length ({actual_keys}) must match grid dimensions "
                f"({self.grid_config.rows} × {self.grid_config.columns} = {expected_keys})"
            )

        return errors


class ConfigManager:
    """Manages loading and saving configuration to JSON files.

    The configuration file is stored in the user's config directory:
    ~/.config/keymouse/config.json

    Examples:
        >>> manager = ConfigManager()
        >>> config = manager.load()  # Loads from default location
        >>> config.key_bindings.trigger = "Alt_L"
        >>> manager.save(config)  # Saves back to default location
    """

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize configuration manager.

        Args:
            config_path: Path to config file. If None, uses default ~/.config/keymouse/config.json
        """
        if config_path is None:
            config_dir = Path.home() / ".config" / "keymouse"
            config_dir.mkdir(parents=True, exist_ok=True)
            self.config_path = config_dir / "config.json"
        else:
            self.config_path = config_path

    def load(self) -> AppConfig:
        """Load configuration from JSON file.

        If the file doesn't exist, returns default configuration.
        If the file is invalid, raises an exception.

        Returns:
            Loaded or default AppConfig

        Raises:
            ValueError: If configuration file is invalid or fails validation

        Examples:
            >>> manager = ConfigManager()
            >>> config = manager.load()
            >>> isinstance(config, AppConfig)
            True
        """
        if not self.config_path.exists():
            return AppConfig()

        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                data: dict[str, Any] = json.load(f)

            # Reconstruct nested dataclasses
            key_bindings_data = data.get("key_bindings", {})
            grid_config_data = data.get("grid_config", {})

            key_bindings = KeyBindings(**key_bindings_data)
            grid_config = GridConfig(**grid_config_data)
            config = AppConfig(key_bindings=key_bindings, grid_config=grid_config)

            # Validate loaded configuration
            errors = config.validate()
            if errors:
                raise ValueError("Invalid configuration:\n" + "\n".join(f"  - {e}" for e in errors))

            return config

        except (json.JSONDecodeError, TypeError) as e:
            raise ValueError(f"Failed to parse configuration file {self.config_path}: {e}") from e

    def save(self, config: AppConfig) -> None:
        """Save configuration to JSON file.

        Args:
            config: Configuration to save

        Raises:
            ValueError: If configuration is invalid

        Examples:
            >>> manager = ConfigManager()
            >>> config = AppConfig()
            >>> manager.save(config)
        """
        # Validate before saving
        errors = config.validate()
        if errors:
            raise ValueError("Cannot save invalid configuration:\n" + "\n".join(f"  - {e}" for e in errors))

        # Ensure directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        # Convert to dict and save
        data = asdict(config)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, sort_keys=True)
