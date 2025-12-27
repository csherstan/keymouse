"""Multi-monitor detection and management for KeyMouse.

This module provides functionality to detect monitors and their geometries,
useful for positioning overlays and handling multi-monitor setups.

Examples:
    Detecting monitors::

        from keymouse.overlay.monitor import MonitorManager

        manager = MonitorManager()
        monitors = manager.get_monitors()
        for mon in monitors:
            print(f"Monitor {mon.index}: {mon.geometry.width}x{mon.geometry.height}")
"""

import tkinter as tk
from keymouse.models import Monitor, Rectangle


class MonitorManager:
    """Manages monitor detection and geometry.

    This class uses Tkinter to detect monitor information and provides
    utilities for working with multi-monitor setups.

    Note:
        Tkinter has limited multi-monitor support. On complex setups,
        it may only report the primary monitor or virtual screen.

    Examples:
        >>> manager = MonitorManager()
        >>> monitors = manager.get_monitors()
        >>> len(monitors) >= 1
        True
    """

    def __init__(self) -> None:
        """Initialize the monitor manager."""
        # Create a temporary Tk root to query screen information
        # We don't display it, just use it for queries
        self._root: tk.Tk | None = None

    def get_monitors(self) -> list[Monitor]:
        """Get list of all available monitors.

        Returns:
            List of Monitor objects representing detected monitors

        Note:
            Uses xrandr to detect individual monitors on Linux.
            Falls back to full virtual screen if xrandr is unavailable.

        Examples:
            >>> manager = MonitorManager()
            >>> monitors = manager.get_monitors()
            >>> all(isinstance(m, Monitor) for m in monitors)
            True
        """
        # Try to use xrandr for proper multi-monitor detection
        monitors = self._detect_monitors_xrandr()
        if monitors:
            return monitors

        # Fallback to Tkinter's virtual screen
        root = self._get_root()
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        geometry = Rectangle(x=0, y=0, width=screen_width, height=screen_height)
        primary_monitor = Monitor(index=0, geometry=geometry, is_primary=True)
        return [primary_monitor]

    def _detect_monitors_xrandr(self) -> list[Monitor]:
        """Detect monitors using xrandr command.

        Returns:
            List of Monitor objects, or empty list if detection fails
        """
        import subprocess

        try:
            # Run xrandr to get monitor information
            result = subprocess.run(
                ["xrandr", "--query"],
                capture_output=True,
                text=True,
                timeout=2,
            )

            if result.returncode != 0:
                return []

            monitors: list[Monitor] = []
            lines = result.stdout.split("\n")

            for line in lines:
                # Look for lines like: "DP-4 connected primary 1920x1080+0+0 ..."
                # or: "HDMI-0 connected 1920x1080+1920+0 ..."
                if " connected" not in line:
                    continue

                parts = line.split()
                is_primary = "primary" in parts

                # Find the resolution+position part (e.g., "1920x1080+0+0")
                geometry_str = None
                for part in parts:
                    if "x" in part and "+" in part:
                        geometry_str = part
                        break

                if not geometry_str:
                    continue

                # Parse geometry: "WIDTHxHEIGHT+X+Y"
                try:
                    resolution, position = geometry_str.split("+", 1)
                    width_str, height_str = resolution.split("x")
                    x_str, y_str = position.split("+")

                    width = int(width_str)
                    height = int(height_str)
                    x = int(x_str)
                    y = int(y_str)

                    geometry = Rectangle(x=x, y=y, width=width, height=height)
                    monitor = Monitor(
                        index=len(monitors),
                        geometry=geometry,
                        is_primary=is_primary,
                    )
                    monitors.append(monitor)
                except (ValueError, IndexError):
                    continue

            # Sort monitors by x position (left to right)
            monitors.sort(key=lambda m: m.geometry.x)

            # Reassign indices after sorting
            for i, monitor in enumerate(monitors):
                monitors[i] = Monitor(
                    index=i,
                    geometry=monitor.geometry,
                    is_primary=monitor.is_primary,
                )

            return monitors

        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            # xrandr not available or failed
            return []

    def get_monitor_at_position(self, x: int, y: int) -> Monitor | None:
        """Get the monitor containing the specified position.

        Args:
            x: X-coordinate
            y: Y-coordinate

        Returns:
            Monitor containing the position, or None if position is out of bounds

        Examples:
            >>> manager = MonitorManager()
            >>> mon = manager.get_monitor_at_position(100, 100)
            >>> mon is not None
            True
        """
        monitors = self.get_monitors()
        for monitor in monitors:
            if monitor.geometry.contains_point(x, y):
                return monitor
        return None

    def get_primary_monitor(self) -> Monitor:
        """Get the primary monitor.

        Returns:
            Primary Monitor object

        Examples:
            >>> manager = MonitorManager()
            >>> mon = manager.get_primary_monitor()
            >>> mon.is_primary
            True
        """
        monitors = self.get_monitors()
        for monitor in monitors:
            if monitor.is_primary:
                return monitor

        # Fallback: return first monitor
        return monitors[0]

    def get_monitor_containing_mouse(self, mouse_x: int, mouse_y: int) -> Monitor:
        """Get the monitor containing the mouse cursor.

        Args:
            mouse_x: Current mouse x-coordinate
            mouse_y: Current mouse y-coordinate

        Returns:
            Monitor containing the mouse, or primary monitor if not found

        Examples:
            >>> manager = MonitorManager()
            >>> from keymouse.input.actions import MouseController
            >>> controller = MouseController()
            >>> x, y = controller.get_position()
            >>> mon = manager.get_monitor_containing_mouse(x, y)
            >>> isinstance(mon, Monitor)
            True
        """
        monitor = self.get_monitor_at_position(mouse_x, mouse_y)
        if monitor is not None:
            return monitor
        return self.get_primary_monitor()

    def get_next_monitor(self, current: Monitor, direction: int) -> Monitor:
        """Get the next monitor in the specified direction.

        Args:
            current: Current monitor
            direction: Direction to move (-1 for left, +1 for right)

        Returns:
            Next monitor in the direction, wrapping around if necessary

        Examples:
            >>> manager = MonitorManager()
            >>> mon = manager.get_primary_monitor()
            >>> next_mon = manager.get_next_monitor(mon, direction=1)
            >>> isinstance(next_mon, Monitor)
            True
        """
        monitors = self.get_monitors()
        if len(monitors) == 1:
            return current

        try:
            current_index = monitors.index(current)
        except ValueError:
            return monitors[0]

        next_index = (current_index + direction) % len(monitors)
        return monitors[next_index]

    def _get_root(self) -> tk.Tk:
        """Get or create Tk root for screen queries.

        Returns:
            Tk root instance

        Note:
            The root is kept hidden and only used for queries.
        """
        if self._root is None:
            self._root = tk.Tk()
            self._root.withdraw()  # Hide the window
        return self._root

    def cleanup(self) -> None:
        """Clean up resources.

        Destroys the Tk root if it was created.

        Examples:
            >>> manager = MonitorManager()
            >>> manager.get_monitors()
            [...]
            >>> manager.cleanup()
        """
        if self._root is not None:
            self._root.destroy()
            self._root = None
