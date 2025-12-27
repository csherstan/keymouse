"""Grid subdivision logic for KeyMouse application.

This module provides functionality to subdivide rectangular regions into grids
and check whether further subdivision is possible based on minimum size constraints.

Examples:
    Creating a grid from a rectangle::

        from keymouse.models import Rectangle
        from keymouse.grid.subdivider import GridSubdivider

        subdivider = GridSubdivider()
        rect = Rectangle(x=0, y=0, width=1920, height=1080)
        cells = subdivider.create_grid(rect, rows=2, cols=2, keys=["h", "j", "k", "l"])
        assert len(cells) == 4
        assert cells[0].key == "h"
"""

from keymouse.models import GridCell, Rectangle


class GridSubdivider:
    """Handles grid subdivision operations.

    This class provides methods to create grids from rectangles and check
    if rectangles can be subdivided based on minimum size constraints.

    Examples:
        >>> subdivider = GridSubdivider()
        >>> rect = Rectangle(x=0, y=0, width=100, height=100)
        >>> cells = subdivider.create_grid(rect, rows=2, cols=2, keys=["h", "j", "k", "l"])
        >>> len(cells)
        4
        >>> cells[0].key
        'h'
        >>> cells[0].rectangle.width
        50
    """

    def create_grid(self, rect: Rectangle, rows: int, cols: int, keys: list[str]) -> list[GridCell]:
        """Create a grid of cells from a rectangle.

        Subdivides the given rectangle into a grid with the specified dimensions
        and assigns keys to each cell in row-major order (left-to-right, top-to-bottom).

        Args:
            rect: Rectangle to subdivide
            rows: Number of rows in the grid (must be > 0)
            cols: Number of columns in the grid (must be > 0)
            keys: List of keys to assign to cells (length must equal rows * cols)

        Returns:
            List of GridCell objects in row-major order

        Raises:
            ValueError: If rows/cols are invalid or keys length doesn't match grid size

        Examples:
            >>> subdivider = GridSubdivider()
            >>> rect = Rectangle(x=0, y=0, width=200, height=100)
            >>> cells = subdivider.create_grid(rect, rows=1, cols=2, keys=["a", "b"])
            >>> cells[0].rectangle
            Rectangle(x=0, y=0, width=100, height=100)
            >>> cells[1].rectangle
            Rectangle(x=100, y=0, width=100, height=100)
        """
        expected_keys = rows * cols
        if len(keys) != expected_keys:
            raise ValueError(f"Expected {expected_keys} keys for {rows}x{cols} grid, got {len(keys)}")

        # Use Rectangle's subdivide method to get the grid rectangles
        rectangles = rect.subdivide(rows=rows, cols=cols)

        # Combine rectangles with keys to create GridCells
        return [GridCell(key=key, rectangle=rect_i) for key, rect_i in zip(keys, rectangles)]

    def can_subdivide(self, rect: Rectangle, rows: int, cols: int, min_width: int, min_height: int) -> bool:
        """Check if a rectangle can be subdivided without violating minimum sizes.

        Args:
            rect: Rectangle to potentially subdivide
            rows: Desired number of rows
            cols: Desired number of columns
            min_width: Minimum allowed cell width in pixels (must be >= 0, 0 = unlimited)
            min_height: Minimum allowed cell height in pixels (must be >= 0, 0 = unlimited)

        Returns:
            True if subdivision would result in cells meeting minimum size requirements

        Raises:
            ValueError: If rows, cols, min_width, or min_height are invalid

        Examples:
            >>> subdivider = GridSubdivider()
            >>> rect = Rectangle(x=0, y=0, width=100, height=100)
            >>> subdivider.can_subdivide(rect, rows=2, cols=2, min_width=40, min_height=40)
            True
            >>> subdivider.can_subdivide(rect, rows=2, cols=2, min_width=60, min_height=60)
            False
        """
        if rows <= 0 or cols <= 0:
            raise ValueError(f"rows and cols must be positive: rows={rows}, cols={cols}")
        if min_width < 0 or min_height < 0:
            raise ValueError(f"min_width and min_height must be non-negative: min_width={min_width}, min_height={min_height}")

        # Calculate resulting cell dimensions
        cell_width = rect.width // cols
        cell_height = rect.height // rows

        # Check if resulting cells would meet minimum size requirements
        return cell_width >= min_width and cell_height >= min_height

    def subdivide_cell(self, cell: GridCell, rows: int, cols: int, keys: list[str]) -> list[GridCell]:
        """Subdivide a single grid cell into smaller cells.

        This is a convenience method that subdivides the rectangle of a GridCell.

        Args:
            cell: GridCell to subdivide
            rows: Number of rows in the subdivision
            cols: Number of columns in the subdivision
            keys: Keys to assign to the new cells

        Returns:
            List of new GridCell objects from subdividing the original cell

        Raises:
            ValueError: If keys length doesn't match rows * cols

        Examples:
            >>> subdivider = GridSubdivider()
            >>> rect = Rectangle(x=0, y=0, width=100, height=100)
            >>> parent_cell = GridCell(key="h", rectangle=rect)
            >>> child_cells = subdivider.subdivide_cell(parent_cell, rows=2, cols=2, keys=["a", "b", "c", "d"])
            >>> len(child_cells)
            4
            >>> child_cells[0].rectangle.width
            50
        """
        return self.create_grid(cell.rectangle, rows=rows, cols=cols, keys=keys)
