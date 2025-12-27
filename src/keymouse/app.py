"""Main application controller for KeyMouse.

This module orchestrates all components to provide the complete KeyMouse functionality.
It manages the event loop, coordinates state transitions, and handles user input.

Examples:
    Running the application::

        from keymouse.app import KeyMouseApp

        app = KeyMouseApp()
        app.run()
"""

import time
from pathlib import Path

from keymouse.config import AppConfig, ConfigManager
from keymouse.grid.navigator import GridNavigator
from keymouse.input.actions import MouseController
from keymouse.input.listener import InputListener
from keymouse.overlay.monitor import MonitorManager
from keymouse.overlay.window import OverlayWindow
from keymouse.state import StateManager


class KeyMouseApp:
    """Main KeyMouse application controller.

    Orchestrates all components and manages the main event loop.
    Handles keyboard events and coordinates state transitions between
    inactive, active (grid navigation), and dragging states.

    Args:
        config_path: Optional path to configuration file

    Attributes:
        config: Application configuration
        state_manager: State machine manager
        mouse_controller: Mouse action controller
        monitor_manager: Monitor detection and management
        navigator: Grid navigation state
        overlay: Overlay window for grid display
        listener: Keyboard event listener
        running: Whether the application is running

    Examples:
        >>> from pathlib import Path
        >>> app = KeyMouseApp(config_path=Path("/tmp/config.json"))
        >>> # app.run() would start the main loop
    """

    def __init__(self, config_path: Path | None = None) -> None:
        """Initialize the KeyMouse application.

        Args:
            config_path: Optional path to configuration file
        """
        # Load configuration
        config_manager = ConfigManager(config_path=config_path)
        self.config: AppConfig = config_manager.load()

        # Initialize components
        self.state_manager = StateManager()
        self.mouse_controller = MouseController()
        self.monitor_manager = MonitorManager()
        self.navigator = GridNavigator(
            self.config.grid_config, grid_keys=self.config.key_bindings.grid_keys
        )
        self.overlay = OverlayWindow(self.config.grid_config)
        self.listener = InputListener()

        # Application state
        self.running = False
        self.current_monitor_index = 0
        self._suppress_start_time: float | None = None
        self._max_suppress_duration = 30.0  # 30 seconds timeout

        # Set up keyboard listener callback
        self.listener.set_key_callback(self._on_key_press)

    def run(self) -> None:
        """Start the KeyMouse application.

        Enters the Tkinter event loop and processes keyboard events.
        Press Ctrl+C to exit.

        Examples:
            >>> app = KeyMouseApp()
            >>> # app.run() starts the event loop
        """
        import signal

        print("KeyMouse - Keyboard Mouse Control")
        print("=" * 50)
        print()
        print("Configuration:")
        print(f"  Trigger key: {self.config.key_bindings.trigger}")
        print(
            f"  Grid: {self.config.grid_config.rows}x"
            f"{self.config.grid_config.columns}"
        )
        print(f"  Grid keys: {', '.join(self.config.key_bindings.grid_keys)}")
        print()
        print("Controls:")
        print(f"  {self.config.key_bindings.trigger} - Activate overlay")
        print(
            f"  {', '.join(self.config.key_bindings.grid_keys)} "
            f"- Select grid cell"
        )
        print(
            f"  {self.config.key_bindings.confirm} "
            f"- Confirm and move mouse"
        )
        print(f"  {self.config.key_bindings.cancel} - Cancel")
        print(f"  {self.config.key_bindings.left_click} - Left click")
        print(f"  {self.config.key_bindings.right_click} - Right click")
        print(f"  {self.config.key_bindings.double_click} - Double click")
        print(f"  {self.config.key_bindings.drag_start} - Start drag")
        print(f"  {self.config.key_bindings.drag_end} - End drag")
        print(f"  {self.config.key_bindings.scroll_up} - Scroll up")
        print(f"  {self.config.key_bindings.scroll_down} - Scroll down")
        print(
            f"  {self.config.key_bindings.monitor_left} "
            f"- Switch to left monitor"
        )
        print(
            f"  {self.config.key_bindings.monitor_right} "
            f"- Switch to right monitor"
        )
        print()
        print("SAFETY FEATURES:")
        print("  • Press Ctrl+C to exit and release keyboard")
        print(
            f"  • Auto-release after {self._max_suppress_duration}s "
            f"of continuous use"
        )
        print("  • All exceptions automatically release keyboard")
        print()
        print("Press Ctrl+C to exit")
        print()

        # Set up signal handler for clean shutdown
        def signal_handler(sig: int, frame) -> None:
            print("\nShutting down...")
            # Emergency release of keyboard suppression
            try:
                if self.listener.is_running():
                    self.listener.disable_suppress()
            except Exception as e:
                print(f"Warning: Failed to disable suppression: {e}")
            self.shutdown()

        signal.signal(signal.SIGINT, signal_handler)

        # Start keyboard listener
        self.listener.start()
        self.running = True

        # Initialize a hidden Tkinter root window for the event loop
        self.overlay.initialize_hidden()

        # Set up periodic update check
        self._schedule_update()

        # Run Tkinter event loop
        self.overlay.run_mainloop()

        # Clean up after event loop exits
        self.listener.stop()
        self.monitor_manager.cleanup()
        print("Goodbye!")

    def _schedule_update(self) -> None:
        """Schedule periodic update checks.

        This method schedules itself to be called again after a short delay,
        creating a periodic update loop within Tkinter's event system.
        Also checks for timeout safety.
        """
        if not self.running:
            return

        # Safety check: Auto-release keyboard after timeout
        self._check_suppress_timeout()

        # Schedule the next check
        if self.overlay.root is not None:
            self.overlay.root.after(100, self._schedule_update)

    def _check_suppress_timeout(self) -> None:
        """Check if keyboard suppression has been active too long.

        Safety mechanism: Auto-release keyboard after max duration.
        """
        if self._suppress_start_time is None:
            return

        elapsed = time.time() - self._suppress_start_time
        if elapsed > self._max_suppress_duration:
            print(
                f"\nWARNING: Auto-releasing keyboard after "
                f"{self._max_suppress_duration}s timeout!"
            )
            print("This is a safety mechanism to prevent lockup.")
            self._emergency_release()

    def _emergency_release(self) -> None:
        """Emergency release of keyboard and overlay.

        This is called when safety timeout is triggered.
        """
        try:
            self.listener.disable_suppress()
        except Exception as e:
            print(f"Error disabling suppression: {e}")

        try:
            self.overlay.hide()
        except Exception as e:
            print(f"Error hiding overlay: {e}")

        try:
            self.navigator.reset()
            self.state_manager.deactivate()
        except Exception as e:
            print(f"Error resetting state: {e}")

        self._suppress_start_time = None
        print("Emergency release complete. Press trigger key to reactivate.")

    def shutdown(self) -> None:
        """Shut down the application and clean up resources.

        Examples:
            >>> app = KeyMouseApp()
            >>> app.listener.start()
            >>> app.shutdown()
            >>> app.listener.is_running()
            False
        """
        self.running = False

        # Emergency release keyboard if still suppressed
        try:
            if self._suppress_start_time is not None:
                self.listener.disable_suppress()
                self._suppress_start_time = None
        except Exception:
            pass

        self.overlay.hide()

        # Quit the Tkinter event loop
        if self.overlay.root is not None:
            self.overlay.root.quit()

    def _on_key_press(self, key: str) -> None:
        """Handle keyboard events.

        This is the main event handler that routes key presses to
        appropriate actions based on the current application state.

        Args:
            key: Key name that was pressed
        """
        try:
            # Handle state-independent keys
            if (
                key == self.config.key_bindings.trigger
                and self.state_manager.is_inactive()
            ):
                self._activate_overlay()
                return

            if (
                key == self.config.key_bindings.cancel
                and not self.state_manager.is_inactive()
            ):
                self._cancel()
                return

            # Handle active state keys
            if self.state_manager.is_active():
                self._handle_active_state_key(key)
            elif self.state_manager.is_dragging():
                self._handle_dragging_state_key(key)

        except Exception as e:
            # Safety: Any error in key handling releases keyboard
            print(f"\nERROR in key handler: {e}")
            print("Emergency releasing keyboard...")
            self._emergency_release()

    def _activate_overlay(self) -> None:
        """Activate the overlay on the monitor containing the mouse cursor."""
        # Get current mouse position
        mouse_x, mouse_y = self.mouse_controller.get_position()

        # Find monitor containing mouse
        monitors = self.monitor_manager.get_monitors()
        current_monitor = self.monitor_manager.get_monitor_containing_mouse(
            mouse_x, mouse_y
        )
        self.current_monitor_index = monitors.index(current_monitor)

        # Initialize overlay on that monitor
        if not self.overlay.is_initialized():
            self.overlay.initialize(current_monitor.geometry)
        else:
            self.overlay.set_geometry(current_monitor.geometry)

        # Initialize grid navigator
        self.navigator.initialize(current_monitor.geometry)

        # Update overlay with grid
        cells = self.navigator.get_current_cells()
        self.overlay.update_grid(cells)

        # Show overlay
        self.overlay.show()

        # Enable keyboard suppression - grab ALL keys
        self.listener.enable_suppress()
        self._suppress_start_time = time.time()  # Start safety timer

        # Transition state
        self.state_manager.activate()

        print(f"Overlay activated on monitor {current_monitor.index}")
        print(
            f"Safety: Keyboard will auto-release after "
            f"{self._max_suppress_duration}s"
        )

    def _cancel(self) -> None:
        """Cancel the current operation and return to inactive state."""
        self.overlay.hide()
        self.navigator.reset()
        self.state_manager.deactivate()

        # Disable keyboard suppression - allow keys to pass through
        self.listener.disable_suppress()
        self._suppress_start_time = None  # Clear safety timer

        print("Cancelled")

    def _handle_active_state_key(self, key: str) -> None:
        """Handle keyboard input when in ACTIVE state.

        Args:
            key: Key that was pressed
        """
        print(f"DEBUG: _handle_active_state_key called with key='{key}'")
        print(f"DEBUG:   monitor_left binding='{self.config.key_bindings.monitor_left}'")
        print(f"DEBUG:   monitor_right binding='{self.config.key_bindings.monitor_right}'")

        # Check for grid selection keys
        if key in self.config.key_bindings.grid_keys:
            print(f"DEBUG: Pressed grid key '{key}'")
            print("DEBUG: Current cells before selection:")
            for i, c in enumerate(self.navigator.get_current_cells()):
                print(f"  [{i}] key={c.key}, rect={c.rectangle}")

            cell = self.navigator.select_cell(key)
            if cell is not None:
                # Update overlay with new grid
                cells = self.navigator.get_current_cells()
                print("DEBUG: New cells after selection:")
                for i, c in enumerate(cells):
                    print(f"  [{i}] key={c.key}, rect={c.rectangle}")

                # Update window geometry to match the current selection
                current_rect = self.navigator.get_current_rectangle()
                if current_rect:
                    self.overlay.set_geometry(current_rect)

                self.overlay.update_grid(cells)
                print(f"Selected cell '{key}' -> {cell.rectangle}")
            else:
                print("DEBUG: select_cell returned None!")
            return

        # Check for confirm (move mouse to current selection)
        if key == self.config.key_bindings.confirm:
            current_rect = self.navigator.get_current_rectangle()
            if current_rect is not None:
                center_x, center_y = current_rect.center()
                self.mouse_controller.move_to(center_x, center_y)
                print(f"Moved mouse to ({center_x}, {center_y})")
            self._cancel()
            return

        # Check for mouse actions
        if key == self.config.key_bindings.left_click:
            self._perform_click_at_selection("left")
            return

        if key == self.config.key_bindings.right_click:
            self._perform_click_at_selection("right")
            return

        if key == self.config.key_bindings.double_click:
            self._perform_click_at_selection("double")
            return

        if key == self.config.key_bindings.drag_start:
            self._start_drag_operation()
            return

        if key == self.config.key_bindings.scroll_up:
            self.mouse_controller.scroll_up()
            print("Scrolled up")
            return

        if key == self.config.key_bindings.scroll_down:
            self.mouse_controller.scroll_down()
            print("Scrolled down")
            return

        # Check for monitor switching
        if key == self.config.key_bindings.monitor_left:
            print(f"DEBUG: Monitor left key pressed: '{key}'")
            self._switch_monitor(-1)
            return

        if key == self.config.key_bindings.monitor_right:
            print(f"DEBUG: Monitor right key pressed: '{key}'")
            self._switch_monitor(1)
            return

    def _handle_dragging_state_key(self, key: str) -> None:
        """Handle keyboard input when in DRAGGING state.

        Args:
            key: Key that was pressed
        """
        # In dragging state, we only handle grid navigation and confirm
        if key in self.config.key_bindings.grid_keys:
            cell = self.navigator.select_cell(key)
            if cell is not None:
                cells = self.navigator.get_current_cells()

                # Update window geometry to match the current selection
                current_rect = self.navigator.get_current_rectangle()
                if current_rect:
                    self.overlay.set_geometry(current_rect)

                self.overlay.update_grid(cells)
                print(f"Selected drag endpoint cell '{key}' -> {cell.rectangle}")
            return

        if (
            key == self.config.key_bindings.confirm
            or key == self.config.key_bindings.drag_end
        ):
            self._complete_drag_operation()
            return

    def _perform_click_at_selection(self, click_type: str) -> None:
        """Perform a click at the current selection center.

        Args:
            click_type: Type of click ("left", "right", or "double")
        """
        current_rect = self.navigator.get_current_rectangle()
        if current_rect is not None:
            center_x, center_y = current_rect.center()
            self.mouse_controller.move_to(center_x, center_y)

            # Hide overlay and disable suppression BEFORE clicking
            # This ensures the click can reach the underlying application
            self.overlay.hide()
            self.listener.disable_suppress()
            self._suppress_start_time = None

            # Small delay to ensure suppression is fully released
            time.sleep(0.05)

            if click_type == "left":
                self.mouse_controller.left_click()
                print(f"Left clicked at ({center_x}, {center_y})")
            elif click_type == "right":
                self.mouse_controller.right_click()
                print(f"Right clicked at ({center_x}, {center_y})")
            elif click_type == "double":
                self.mouse_controller.double_click()
                print(f"Double clicked at ({center_x}, {center_y})")

            # Clean up state
            self.navigator.reset()
            self.state_manager.deactivate()
        else:
            # If no valid rectangle, just cancel normally
            self._cancel()

    def _start_drag_operation(self) -> None:
        """Start a drag operation at the current selection center."""
        current_rect = self.navigator.get_current_rectangle()
        if current_rect is not None:
            center_x, center_y = current_rect.center()
            self.mouse_controller.start_drag(center_x, center_y)
            self.state_manager.start_drag(center_x, center_y)

            # Reset navigator for selecting drag endpoint
            monitors = self.monitor_manager.get_monitors()
            current_monitor = monitors[self.current_monitor_index]
            self.navigator.initialize(current_monitor.geometry)
            cells = self.navigator.get_current_cells()
            self.overlay.update_grid(cells)

            print(f"Started drag at ({center_x}, {center_y})")

    def _complete_drag_operation(self) -> None:
        """Complete a drag operation at the current selection center."""
        current_rect = self.navigator.get_current_rectangle()
        if current_rect is not None:
            center_x, center_y = current_rect.center()
            self.mouse_controller.end_drag(center_x, center_y)
            print(f"Completed drag to ({center_x}, {center_y})")

        self._cancel()

    def _switch_monitor(self, direction: int) -> None:
        """Switch the overlay to a different monitor.

        Args:
            direction: Direction to switch (-1 for left, 1 for right)
        """
        print(f"\nDEBUG: _switch_monitor called with direction={direction}")
        monitors = self.monitor_manager.get_monitors()
        print(f"DEBUG: Total monitors detected: {len(monitors)}")
        for i, mon in enumerate(monitors):
            print(f"DEBUG:   Monitor {i}: geometry={mon.geometry}, primary={mon.is_primary}")

        if len(monitors) == 1:
            print("Only one monitor detected")
            return

        # Calculate next monitor index
        old_index = self.current_monitor_index
        self.current_monitor_index = (self.current_monitor_index + direction) % len(monitors)
        next_monitor = monitors[self.current_monitor_index]
        print(f"DEBUG: Switching from monitor {old_index} to monitor {self.current_monitor_index}")
        print(f"DEBUG: New monitor geometry: {next_monitor.geometry}")

        # Update overlay geometry
        print(f"DEBUG: Calling overlay.set_geometry with {next_monitor.geometry}")
        self.overlay.set_geometry(next_monitor.geometry)

        # Reinitialize navigator for new monitor
        print(f"DEBUG: Reinitializing navigator for new monitor")
        self.navigator.initialize(next_monitor.geometry)
        cells = self.navigator.get_current_cells()
        self.overlay.update_grid(cells)

        print(f"Switched to monitor {next_monitor.index}")
