"""Mouse action execution for KeyMouse.

This module provides functionality to control the mouse cursor and execute
various mouse actions like clicking, dragging, and scrolling.

Examples:
    Moving the mouse and clicking::

        from keymouse.input.actions import MouseController

        controller = MouseController()
        controller.move_to(100, 200)
        controller.left_click()
"""

from pynput.mouse import Button, Controller


class MouseController:
    """Controls mouse cursor and performs mouse actions.

    This class wraps pynput's mouse controller to provide a clean interface
    for mouse operations needed by KeyMouse.

    Examples:
        >>> controller = MouseController()
        >>> controller.move_to(500, 300)
        >>> controller.left_click()
    """

    def __init__(self) -> None:
        """Initialize the mouse controller."""
        self._controller = Controller()

    def move_to(self, x: int, y: int) -> None:
        """Move mouse cursor to absolute screen coordinates.

        Args:
            x: Target x-coordinate in pixels from left edge
            y: Target y-coordinate in pixels from top edge

        Examples:
            >>> controller = MouseController()
            >>> controller.move_to(100, 200)
        """
        self._controller.position = (x, y)

    def get_position(self) -> tuple[int, int]:
        """Get current mouse cursor position.

        Returns:
            Tuple of (x, y) coordinates

        Examples:
            >>> controller = MouseController()
            >>> x, y = controller.get_position()
            >>> isinstance(x, int) and isinstance(y, int)
            True
        """
        x, y = self._controller.position
        return (int(x), int(y))

    def left_click(self) -> None:
        """Perform a single left mouse button click.

        Examples:
            >>> controller = MouseController()
            >>> controller.left_click()
        """
        self._controller.click(Button.left, 1)

    def right_click(self) -> None:
        """Perform a single right mouse button click.

        Examples:
            >>> controller = MouseController()
            >>> controller.right_click()
        """
        self._controller.click(Button.right, 1)

    def double_click(self) -> None:
        """Perform a double left mouse button click.

        Examples:
            >>> controller = MouseController()
            >>> controller.double_click()
        """
        self._controller.click(Button.left, 2)

    def start_drag(self, x: int, y: int) -> None:
        """Start a drag operation by moving to position and pressing left button.

        Args:
            x: Starting x-coordinate
            y: Starting y-coordinate

        Examples:
            >>> controller = MouseController()
            >>> controller.start_drag(100, 100)
        """
        self.move_to(x, y)
        self._controller.press(Button.left)

    def end_drag(self, x: int, y: int) -> None:
        """End a drag operation by moving to position and releasing left button.

        Args:
            x: Ending x-coordinate
            y: Ending y-coordinate

        Examples:
            >>> controller = MouseController()
            >>> controller.start_drag(100, 100)
            >>> controller.end_drag(200, 200)
        """
        self.move_to(x, y)
        self._controller.release(Button.left)

    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        """Perform a complete drag operation from start to end.

        This is a convenience method that combines start_drag and end_drag.

        Args:
            start_x: Starting x-coordinate
            start_y: Starting y-coordinate
            end_x: Ending x-coordinate
            end_y: Ending y-coordinate

        Examples:
            >>> controller = MouseController()
            >>> controller.drag(100, 100, 200, 200)
        """
        self.start_drag(start_x, start_y)
        self.end_drag(end_x, end_y)

    def scroll(self, delta: int) -> None:
        """Perform a scroll action.

        Args:
            delta: Scroll amount and direction. Positive values scroll up, negative scroll down.
                   Typical values are in the range [-10, 10].

        Examples:
            >>> controller = MouseController()
            >>> controller.scroll(5)  # Scroll up
            >>> controller.scroll(-5)  # Scroll down
        """
        self._controller.scroll(0, delta)

    def scroll_up(self, amount: int = 5) -> None:
        """Scroll up by a specified amount.

        Args:
            amount: Amount to scroll up (must be positive)

        Examples:
            >>> controller = MouseController()
            >>> controller.scroll_up()
            >>> controller.scroll_up(amount=10)
        """
        self.scroll(abs(amount))

    def scroll_down(self, amount: int = 5) -> None:
        """Scroll down by a specified amount.

        Args:
            amount: Amount to scroll down (must be positive)

        Examples:
            >>> controller = MouseController()
            >>> controller.scroll_down()
            >>> controller.scroll_down(amount=10)
        """
        self.scroll(-abs(amount))
