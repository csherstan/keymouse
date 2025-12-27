#!/usr/bin/env python3
"""Test script to verify key suppression is working correctly.

This script tests the InputListener's ability to suppress key events.
Run this and try pressing keys - suppressed keys should not appear in other applications.
"""

from keymouse.input.listener import InputListener


def test_suppression():
    """Test key suppression mechanism."""
    print("Key Suppression Test")
    print("=" * 50)
    print()
    print("Instructions:")
    print("1. Open a text editor alongside this terminal")
    print("2. Press 'a' - it should be SUPPRESSED (won't appear in editor)")
    print("3. Press 'b' - it should be ALLOWED (will appear in editor)")
    print("4. Press 'q' to quit")
    print()
    print("Starting listener...")
    print()

    suppress_keys = {"a"}  # Only suppress 'a'
    should_quit = False

    def on_key(key_name: str) -> bool:
        """Handle key press.

        Args:
            key_name: Name of the pressed key

        Returns:
            True to suppress, False to allow propagation
        """
        nonlocal should_quit

        if key_name == "q":
            print(f"Pressed '{key_name}' - QUITTING")
            should_quit = True
            return True  # Suppress the 'q'
        elif key_name in suppress_keys:
            print(f"Pressed '{key_name}' - SUPPRESSED (should not appear in other apps)")
            return True  # Suppress
        else:
            print(f"Pressed '{key_name}' - ALLOWED (should appear in other apps)")
            return False  # Allow propagation

    listener = InputListener()
    listener.set_key_callback(on_key)
    listener.start()

    # Wait for quit signal
    import time
    try:
        while not should_quit:
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nInterrupted by Ctrl+C")

    listener.stop()
    print("\nListener stopped. Test complete!")


if __name__ == "__main__":
    test_suppression()
