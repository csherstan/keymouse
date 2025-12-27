"""Core domain models for KeyMouse application.

This module defines the fundamental data structures used throughout the application,
including geometric primitives and action types.

Examples:
    Creating a rectangle and checking if a point is inside::

        rect = Rectangle(x=0, y=0, width=100, height=100)
        assert rect.contains_point(50, 50)
        assert not rect.contains_point(150, 150)

    Subdividing a rectangle into a grid::

        cells = rect.subdivide(rows=2, cols=2)
        assert len(cells) == 4
"""

from dataclasses import dataclass
from enum import Enum, auto


class MouseAction(Enum):
    """Types of mouse actions that can be performed.

    Attributes:
        MOVE: Move mouse cursor to a position
        LEFT_CLICK: Single left mouse button click
        RIGHT_CLICK: Single right mouse button click
        DOUBLE_CLICK: Double left mouse button click
        DRAG_START: Start a drag operation (press and hold left button)
        DRAG_END: End a drag operation (release left button)
        SCROLL_UP: Scroll up (positive delta)
        SCROLL_DOWN: Scroll down (negative delta)
    """

    MOVE = auto()
    LEFT_CLICK = auto()
    RIGHT_CLICK = auto()
    DOUBLE_CLICK = auto()
    DRAG_START = auto()
    DRAG_END = auto()
    SCROLL_UP = auto()
    SCROLL_DOWN = auto()


@dataclass(frozen=True)
class Rectangle:
    """Represents a rectangular region on the screen.

    This is an immutable value object representing a screen region with integer coordinates.
    All coordinates are in pixels from the top-left corner of the screen.

    Args:
        x: Left edge x-coordinate (pixels from left edge of screen)
        y: Top edge y-coordinate (pixels from top edge of screen)
        width: Width in pixels (must be positive)
        height: Height in pixels (must be positive)

    Examples:
        >>> rect = Rectangle(x=10, y=20, width=100, height=50)
        >>> rect.center()
        (60, 45)
        >>> rect.area()
        5000
    """

    x: int
    y: int
    width: int
    height: int

    def __post_init__(self) -> None:
        """Validate rectangle dimensions.

        Raises:
            ValueError: If width or height is non-positive
        """
        if self.width <= 0 or self.height <= 0:
            raise ValueError(f"Rectangle dimensions must be positive: width={self.width}, height={self.height}")

    def contains_point(self, px: int, py: int) -> bool:
        """Check if a point is inside this rectangle.

        Args:
            px: Point x-coordinate
            py: Point y-coordinate

        Returns:
            True if point (px, py) is inside this rectangle (inclusive), False otherwise

        Examples:
            >>> rect = Rectangle(x=0, y=0, width=100, height=100)
            >>> rect.contains_point(50, 50)
            True
            >>> rect.contains_point(100, 100)
            True
            >>> rect.contains_point(101, 50)
            False
        """
        return self.x <= px <= self.x + self.width and self.y <= py <= self.y + self.height

    def center(self) -> tuple[int, int]:
        """Calculate the center point of this rectangle.

        Returns:
            Tuple of (center_x, center_y) coordinates

        Examples:
            >>> rect = Rectangle(x=10, y=20, width=100, height=60)
            >>> rect.center()
            (60, 50)
        """
        return (self.x + self.width // 2, self.y + self.height // 2)

    def area(self) -> int:
        """Calculate the area of this rectangle.

        Returns:
            Area in square pixels

        Examples:
            >>> rect = Rectangle(x=0, y=0, width=100, height=50)
            >>> rect.area()
            5000
        """
        return self.width * self.height

    def subdivide(self, rows: int, cols: int) -> list["Rectangle"]:
        """Subdivide this rectangle into a grid of smaller rectangles.

        The subdivision creates a grid with the specified number of rows and columns.
        Each cell is a Rectangle with dimensions (width//cols) by (height//rows).
        Cells are ordered left-to-right, top-to-bottom (row-major order).

        Args:
            rows: Number of rows in the grid (must be positive)
            cols: Number of columns in the grid (must be positive)

        Returns:
            List of Rectangle objects representing the grid cells, in row-major order

        Raises:
            ValueError: If rows or cols is non-positive

        Examples:
            >>> rect = Rectangle(x=0, y=0, width=100, height=100)
            >>> cells = rect.subdivide(rows=2, cols=2)
            >>> len(cells)
            4
            >>> cells[0]
            Rectangle(x=0, y=0, width=50, height=50)
            >>> cells[3]
            Rectangle(x=50, y=50, width=50, height=50)
        """
        if rows <= 0 or cols <= 0:
            raise ValueError(f"Grid dimensions must be positive: rows={rows}, cols={cols}")

        cell_width = self.width // cols
        cell_height = self.height // rows

        cells: list[Rectangle] = []
        for row in range(rows):
            for col in range(cols):
                cell_x = self.x + col * cell_width
                cell_y = self.y + row * cell_height
                cells.append(Rectangle(x=cell_x, y=cell_y, width=cell_width, height=cell_height))

        return cells


@dataclass(frozen=True)
class GridCell:
    """Represents a single cell in a subdivision grid.

    A grid cell combines a rectangular region with an associated key binding
    that the user presses to select this cell.

    Args:
        key: The keyboard key mapped to this cell (e.g., "h", "j", "k", "l")
        rectangle: The rectangular screen region for this cell

    Examples:
        >>> rect = Rectangle(x=0, y=0, width=100, height=100)
        >>> cell = GridCell(key="h", rectangle=rect)
        >>> cell.key
        'h'
        >>> cell.rectangle.center()
        (50, 50)
    """

    key: str
    rectangle: Rectangle


@dataclass(frozen=True)
class Monitor:
    """Represents a physical monitor/display.

    Monitors are identified by their index and have a geometry defining their
    position and size in the virtual screen space.

    Args:
        index: Monitor index (0-based, where 0 is typically the primary monitor)
        geometry: Rectangle defining the monitor's position and size in screen coordinates
        is_primary: Whether this is the primary/main monitor

    Examples:
        >>> mon = Monitor(index=0, geometry=Rectangle(0, 0, 1920, 1080), is_primary=True)
        >>> mon.is_primary
        True
        >>> mon.geometry.width
        1920
    """

    index: int
    geometry: Rectangle
    is_primary: bool
