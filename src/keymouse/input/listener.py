"""Global keyboard listener for KeyMouse.

This module provides keyboard event listening functionality using pynput.
It captures keyboard events system-wide and invokes registered callbacks.

Examples:
    Setting up a keyboard listener::

        from keymouse.input.listener import InputListener

        def on_key(key_name: str) -> None:
            print(f"Key pressed: {key_name}")

        listener = InputListener()
        listener.set_key_callback(on_key)
        listener.start()
"""

from typing import Callable

from pynput import keyboard


class InputListener:
    """Global keyboard event listener.

    This class wraps pynput's keyboard listener to provide a simpler
    interface for KeyMouse's needs. It converts key events to string
    key names and invokes registered callbacks.

    On Linux, supports two modes:
    - Normal mode: Events are monitored but allowed to propagate
    - Suppress mode: ALL keyboard events are suppressed (grabbed)

    Attributes:
        key_callback: Callback function called when a key is pressed.

    Examples:
        >>> def my_handler(key: str) -> None:
        ...     print(f"Pressed: {key}")
        >>> listener = InputListener()
        >>> listener.set_key_callback(my_handler)
    """

    def __init__(self) -> None:
        """Initialize the input listener."""
        self.key_callback: Callable[[str], None] | None = None
        self._listener: keyboard.Listener | None = None
        self._suppress_mode: bool = False

    def set_key_callback(self, callback: Callable[[str], None]) -> None:
        """Set the callback function for key press events.

        Args:
            callback: Function to call when a key is pressed.
                     Receives key name as string.

        Examples:
            >>> listener = InputListener()
            >>> listener.set_key_callback(lambda key: print(key))
        """
        self.key_callback = callback

    def start(self) -> None:
        """Start listening for keyboard events in normal mode.

        Events are monitored but allowed to propagate to other apps.

        Raises:
            RuntimeError: If listener is already running

        Examples:
            >>> listener = InputListener()
            >>> listener.set_key_callback(lambda key: None)
            >>> listener.start()
            >>> listener.is_running()
            True
            >>> listener.stop()
        """
        if self._listener is not None and self._listener.is_alive():
            raise RuntimeError("Listener is already running")

        self._suppress_mode = False
        self._listener = keyboard.Listener(
            on_press=self._on_press, on_release=self._on_release
        )
        self._listener.start()

    def enable_suppress(self) -> None:
        """Enable suppress mode - grab ALL keyboard events.

        Stops the current listener and restarts with suppression enabled.
        On Linux, this grabs the keyboard exclusively.

        Examples:
            >>> listener = InputListener()
            >>> listener.set_key_callback(lambda key: None)
            >>> listener.start()
            >>> listener.enable_suppress()  # Now all keys are grabbed
        """
        was_running = self.is_running()
        if was_running:
            self.stop()

        self._suppress_mode = True
        self._listener = keyboard.Listener(
            on_press=self._on_press,
            on_release=self._on_release,
            suppress=True,
        )
        self._listener.start()

    def disable_suppress(self) -> None:
        """Disable suppress mode - allow keys to propagate normally.

        Stops the current listener and restarts without suppression.

        Examples:
            >>> listener = InputListener()
            >>> listener.set_key_callback(lambda key: None)
            >>> listener.start()
            >>> listener.enable_suppress()
            >>> listener.disable_suppress()  # Back to normal
        """
        was_running = self.is_running()
        if was_running:
            self.stop()

        self._suppress_mode = False
        self._listener = keyboard.Listener(
            on_press=self._on_press, on_release=self._on_release
        )
        self._listener.start()

    def stop(self) -> None:
        """Stop listening for keyboard events.

        Stops the background listener thread.

        Examples:
            >>> listener = InputListener()
            >>> listener.set_key_callback(lambda key: None)
            >>> listener.start()
            >>> listener.stop()
            >>> listener.is_running()
            False
        """
        if self._listener is not None:
            self._listener.stop()
            self._listener = None
        self._suppress_mode = False

    def is_running(self) -> bool:
        """Check if the listener is currently running.

        Returns:
            True if listener is running, False otherwise

        Examples:
            >>> listener = InputListener()
            >>> listener.is_running()
            False
        """
        return self._listener is not None and self._listener.is_alive()

    def _on_press(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        """Internal callback for key press events.

        Converts pynput key objects to string names and invokes
        the registered callback.

        Args:
            key: Pynput key object
        """
        if self.key_callback is None:
            return

        key_name = self._key_to_string(key)
        if key_name:
            self.key_callback(key_name)

    def _on_release(self, key: keyboard.Key | keyboard.KeyCode | None) -> None:
        """Internal callback for key release events.

        Currently not used, but needed for pynput listener interface.

        Args:
            key: Pynput key object
        """
        pass  # We only care about key presses for now

    def _key_to_string(self, key: keyboard.Key | keyboard.KeyCode | None) -> str | None:
        """Convert pynput key object to a string key name.

        Handles both special keys (Key enum) and character keys (KeyCode).

        Args:
            key: Pynput key object

        Returns:
            String key name (e.g., "a", "Return", "Super_L"), or None if key is unrecognized

        Examples:
            >>> listener = InputListener()
            >>> listener._key_to_string(keyboard.Key.enter)
            'Return'
            >>> listener._key_to_string(keyboard.KeyCode.from_char('a'))
            'a'
        """
        if key is None:
            return None

        # Handle special keys (Key enum)
        if hasattr(key, "name"):
            # Map pynput key names to X11 keysym names for consistency
            key_name_map = {
                "enter": "Return",
                "esc": "Escape",
                "cmd": "Super_L",  # macOS Command key
                "cmd_r": "Super_R",
                "ctrl": "Control_L",
                "ctrl_r": "Control_R",
                "alt": "Alt_L",
                "alt_r": "Alt_R",
                "alt_gr": "ISO_Level3_Shift",
                "shift": "Shift_L",
                "shift_r": "Shift_R",
                "caps_lock": "Caps_Lock",
                "tab": "Tab",
                "space": "space",
                "backspace": "BackSpace",
                "delete": "Delete",
                "up": "Up",
                "down": "Down",
                "left": "Left",
                "right": "Right",
                "home": "Home",
                "end": "End",
                "page_up": "Page_Up",
                "page_down": "Page_Down",
                "insert": "Insert",
                "f1": "F1",
                "f2": "F2",
                "f3": "F3",
                "f4": "F4",
                "f5": "F5",
                "f6": "F6",
                "f7": "F7",
                "f8": "F8",
                "f9": "F9",
                "f10": "F10",
                "f11": "F11",
                "f12": "F12",
            }
            return key_name_map.get(key.name, key.name)

        # Handle character keys (KeyCode)
        if hasattr(key, "char") and key.char is not None:
            return key.char

        # Fallback: try to get vk (virtual key code) representation
        if hasattr(key, "vk"):
            return f"vk_{key.vk}"

        return None
