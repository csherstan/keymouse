"""Linux-specific keyboard listener using evdev for proper event suppression.

This module provides keyboard event listening functionality using python-evdev.
It uses device grabbing and uinput to enable selective event suppression on Linux.

Examples:
    Setting up a keyboard listener::

        from keymouse.input.evdev_listener import EvdevKeyboardListener

        def on_key(key_name: str) -> bool:
            print(f"Key pressed: {key_name}")
            return True  # Suppress this key

        listener = EvdevKeyboardListener()
        listener.set_key_callback(on_key)
        listener.start()
"""

import threading
from pathlib import Path
from typing import Callable

import evdev
from evdev import InputDevice, UInput, ecodes


class EvdevKeyboardListener:
    """Linux keyboard event listener using evdev.

    This class uses python-evdev to capture keyboard events at a low level
    and provides proper selective event suppression through device grabbing
    and uinput re-injection.

    Attributes:
        key_callback: Callback function called when a key is pressed.
                     Should return True to suppress the key, False to allow propagation.

    Examples:
        >>> def my_handler(key: str) -> bool:
        ...     print(f"Pressed: {key}")
        ...     return True  # Suppress
        >>> listener = EvdevKeyboardListener()
        >>> listener.set_key_callback(my_handler)
        >>> listener.start()
    """

    def __init__(self) -> None:
        """Initialize the evdev keyboard listener."""
        self.key_callback: Callable[[str], bool] | None = None
        self._device: InputDevice | None = None
        self._uinput: UInput | None = None
        self._thread: threading.Thread | None = None
        self._running = False

    def set_key_callback(self, callback: Callable[[str], bool]) -> None:
        """Set the callback function for key press events.

        Args:
            callback: Function to call when a key is pressed. Receives key name as string.
                     Should return True to suppress the key event, False to allow it to propagate.

        Examples:
            >>> listener = EvdevKeyboardListener()
            >>> listener.set_key_callback(lambda key: True)  # Suppress all keys
        """
        self.key_callback = callback

    def start(self) -> None:
        """Start listening for keyboard events.

        This finds a keyboard device, grabs it exclusively, and starts
        a background thread that processes events.

        Raises:
            RuntimeError: If listener is already running
            RuntimeError: If no keyboard device is found
            PermissionError: If insufficient permissions to access input devices

        Examples:
            >>> listener = EvdevKeyboardListener()
            >>> listener.set_key_callback(lambda key: False)
            >>> listener.start()
            >>> listener.is_running()
            True
            >>> listener.stop()
        """
        if self._running:
            raise RuntimeError("Listener is already running")

        # Find a keyboard device
        self._device = self._find_keyboard_device()
        if self._device is None:
            raise RuntimeError("No keyboard device found")

        # Create uinput device for re-injecting events
        self._uinput = UInput.from_device(self._device, name="keymouse-virtual-keyboard")

        # Start background thread
        self._running = True
        self._thread = threading.Thread(target=self._event_loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop listening for keyboard events.

        Stops the background thread and releases the grabbed device.

        Examples:
            >>> listener = EvdevKeyboardListener()
            >>> listener.set_key_callback(lambda key: False)
            >>> listener.start()
            >>> listener.stop()
            >>> listener.is_running()
            False
        """
        if not self._running:
            return

        self._running = False

        # Wait for thread to finish
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None

        # Clean up uinput
        if self._uinput is not None:
            self._uinput.close()
            self._uinput = None

        # Release device (ungrab happens automatically when closed)
        if self._device is not None:
            self._device.close()
            self._device = None

    def is_running(self) -> bool:
        """Check if the listener is currently running.

        Returns:
            True if listener is running, False otherwise

        Examples:
            >>> listener = EvdevKeyboardListener()
            >>> listener.is_running()
            False
        """
        return self._running and self._thread is not None and self._thread.is_alive()

    def _find_keyboard_device(self) -> InputDevice | None:
        """Find the first keyboard input device.

        Returns:
            InputDevice for keyboard, or None if not found
        """
        devices = [InputDevice(path) for path in evdev.list_devices()]

        for device in devices:
            # Check if device has key capabilities (is a keyboard)
            capabilities = device.capabilities(verbose=False)
            if ecodes.EV_KEY in capabilities:
                # Check if it has typical keyboard keys (not just mouse buttons)
                keys = capabilities[ecodes.EV_KEY]
                # Look for letter keys or common keyboard keys
                if ecodes.KEY_A in keys or ecodes.KEY_ENTER in keys:
                    print(f"Found keyboard device: {device.name} at {device.path}")
                    return device

        return None

    def _event_loop(self) -> None:
        """Main event loop that processes keyboard events.

        Runs in a background thread. Grabs the device exclusively,
        reads events, and re-injects them selectively based on callback.
        """
        if self._device is None or self._uinput is None:
            return

        try:
            # Grab device exclusively to suppress all events
            self._device.grab()
            print(f"Grabbed device: {self._device.name}")

            # Process events
            for event in self._device.read_loop():
                if not self._running:
                    break

                # Only handle key events
                if event.type != ecodes.EV_KEY:
                    # Pass through non-key events (sync, etc.)
                    self._uinput.write_event(event)
                    continue

                # Handle key press events (value 1 = press, 0 = release, 2 = repeat)
                if event.value == 1:  # Key press
                    key_name = self._keycode_to_string(event.code)
                    if key_name and self.key_callback:
                        suppress = self.key_callback(key_name)
                        if suppress:
                            # Don't re-inject = suppress
                            # Still need to sync
                            self._uinput.syn()
                            continue

                # Re-inject event (either not suppressed, or release/repeat)
                self._uinput.write_event(event)
                if event.type == ecodes.EV_KEY:
                    self._uinput.syn()

        except OSError as e:
            if self._running:  # Only print error if we're supposed to be running
                print(f"Error in event loop: {e}")
        finally:
            # Ungrab device
            if self._device is not None:
                try:
                    self._device.ungrab()
                    print(f"Ungrabbed device: {self._device.name}")
                except Exception:
                    pass  # Device may already be closed

    def _keycode_to_string(self, keycode: int) -> str | None:
        """Convert evdev keycode to X11-style key name.

        Args:
            keycode: evdev key code constant

        Returns:
            String key name (e.g., "a", "Return", "Super_L"), or None if unrecognized
        """
        # Map evdev keycodes to X11 keysym names for consistency with pynput
        keycode_map = {
            ecodes.KEY_ENTER: "Return",
            ecodes.KEY_ESC: "Escape",
            ecodes.KEY_LEFTMETA: "Super_L",
            ecodes.KEY_RIGHTMETA: "Super_R",
            ecodes.KEY_LEFTCTRL: "Control_L",
            ecodes.KEY_RIGHTCTRL: "Control_R",
            ecodes.KEY_LEFTALT: "Alt_L",
            ecodes.KEY_RIGHTALT: "Alt_R",
            ecodes.KEY_LEFTSHIFT: "Shift_L",
            ecodes.KEY_RIGHTSHIFT: "Shift_R",
            ecodes.KEY_CAPSLOCK: "Caps_Lock",
            ecodes.KEY_TAB: "Tab",
            ecodes.KEY_SPACE: "space",
            ecodes.KEY_BACKSPACE: "BackSpace",
            ecodes.KEY_DELETE: "Delete",
            ecodes.KEY_UP: "Up",
            ecodes.KEY_DOWN: "Down",
            ecodes.KEY_LEFT: "Left",
            ecodes.KEY_RIGHT: "Right",
            ecodes.KEY_HOME: "Home",
            ecodes.KEY_END: "End",
            ecodes.KEY_PAGEUP: "Page_Up",
            ecodes.KEY_PAGEDOWN: "Page_Down",
            ecodes.KEY_INSERT: "Insert",
            ecodes.KEY_F1: "F1",
            ecodes.KEY_F2: "F2",
            ecodes.KEY_F3: "F3",
            ecodes.KEY_F4: "F4",
            ecodes.KEY_F5: "F5",
            ecodes.KEY_F6: "F6",
            ecodes.KEY_F7: "F7",
            ecodes.KEY_F8: "F8",
            ecodes.KEY_F9: "F9",
            ecodes.KEY_F10: "F10",
            ecodes.KEY_F11: "F11",
            ecodes.KEY_F12: "F12",
        }

        # Check special keys first
        if keycode in keycode_map:
            return keycode_map[keycode]

        # Handle character keys (a-z, 0-9, punctuation)
        try:
            key_name = ecodes.KEY[keycode]
            # KEY_A -> "a", KEY_1 -> "1", etc.
            if key_name.startswith("KEY_"):
                char = key_name[4:].lower()
                # Single character keys
                if len(char) == 1:
                    return char
                # Handle special punctuation
                punctuation_map = {
                    "comma": ",",
                    "dot": ".",
                    "semicolon": ";",
                    "slash": "/",
                    "backslash": "\\",
                    "minus": "-",
                    "equal": "=",
                    "leftbrace": "[",
                    "rightbrace": "]",
                    "apostrophe": "'",
                    "grave": "`",
                }
                if char in punctuation_map:
                    return punctuation_map[char]

        except (KeyError, ValueError):
            pass

        return None
