"""Grid navigation state management for KeyMouse application.

This module manages the state of grid navigation, including the current grid,
selection history, and key-to-cell mappings.

Examples:
    Navigating through a grid::

        from keymouse.models import Rectangle
        from keymouse.grid.navigator import GridNavigator
        from keymouse.config import GridConfig

        navigator = GridNavigator(GridConfig())
        monitor_rect = Rectangle(x=0, y=0, width=1920, height=1080)
        navigator.initialize(monitor_rect)

        # User presses "h" to select top-left quadrant
        cell = navigator.select_cell("h")
        if cell:
            print(f"Selected region: {cell.rectangle}")
"""

from keymouse.config import GridConfig
from keymouse.grid.subdivider import GridSubdivider
from keymouse.models import GridCell, Rectangle


class GridNavigator:
    """Manages grid navigation state and selection history.

    The navigator maintains a stack of selected regions, allowing for recursive
    subdivision as the user narrows down their target location.

    Args:
        grid_config: Grid configuration specifying rows, columns, and minimum sizes

    Attributes:
        grid_config: Grid configuration
        subdivider: GridSubdivider instance for creating grids
        selection_stack: Stack of rectangles representing selection history
        current_cells: Current grid cells being displayed

    Examples:
        >>> from keymouse.config import GridConfig
        >>> from keymouse.models import Rectangle
        >>> config = GridConfig(rows=2, columns=2)
        >>> navigator = GridNavigator(config)
        >>> rect = Rectangle(x=0, y=0, width=1920, height=1080)
        >>> navigator.initialize(rect)
        >>> len(navigator.get_current_cells())
        4
    """

    def __init__(self, grid_config: GridConfig, grid_keys: list[str] | None = None) -> None:
        """Initialize the grid navigator.

        Args:
            grid_config: Configuration for grid dimensions and appearance
            grid_keys: Keys to use for grid cells. If None, generates default keys.
        """
        self.grid_config = grid_config
        self.subdivider = GridSubdivider()
        self.selection_stack: list[Rectangle] = []
        self.current_cells: list[GridCell] = []
        self._grid_keys = grid_keys

    def initialize(self, monitor_rect: Rectangle) -> None:
        """Initialize navigation with a starting rectangle (typically a monitor).

        This clears any existing state and creates the initial grid.

        Args:
            monitor_rect: Rectangle representing the full navigation area (e.g., monitor bounds)

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig())
            >>> rect = Rectangle(x=0, y=0, width=1920, height=1080)
            >>> navigator.initialize(rect)
            >>> navigator.is_active()
            True
        """
        self.selection_stack = [monitor_rect]
        self._update_current_grid()

    def select_cell(self, key: str) -> GridCell | None:
        """Select a cell by its key and subdivide if possible.

        If the selected cell can be subdivided (meets minimum size requirements),
        it becomes the new current grid. Otherwise, returns the cell without subdividing.

        Args:
            key: Key corresponding to the cell to select

        Returns:
            The selected GridCell if key is valid, None otherwise

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig(rows=2, columns=2))
            >>> rect = Rectangle(x=0, y=0, width=200, height=200)
            >>> navigator.initialize(rect)
            >>> cell = navigator.select_cell("h")
            >>> cell is not None
            True
            >>> cell.rectangle.width
            100
        """
        # Find the cell with the matching key
        matching_cell = None
        for cell in self.current_cells:
            if cell.key == key:
                matching_cell = cell
                break

        if matching_cell is None:
            return None

        # Check if we can subdivide further
        can_subdivide = self.subdivider.can_subdivide(
            matching_cell.rectangle,
            rows=self.grid_config.rows,
            cols=self.grid_config.columns,
            min_width=self.grid_config.min_width,
            min_height=self.grid_config.min_height,
        )

        if can_subdivide:
            # Push selected rectangle onto stack and subdivide
            self.selection_stack.append(matching_cell.rectangle)
            self._update_current_grid()

        return matching_cell

    def get_current_cells(self) -> list[GridCell]:
        """Get the current grid cells being displayed.

        Returns:
            List of GridCell objects representing the current grid

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig(rows=2, columns=2))
            >>> navigator.initialize(Rectangle(0, 0, 100, 100))
            >>> cells = navigator.get_current_cells()
            >>> len(cells)
            4
        """
        return self.current_cells

    def get_current_rectangle(self) -> Rectangle | None:
        """Get the current selection rectangle.

        Returns:
            The current rectangle at the top of the selection stack, or None if inactive

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig())
            >>> navigator.get_current_rectangle() is None
            True
            >>> rect = Rectangle(0, 0, 100, 100)
            >>> navigator.initialize(rect)
            >>> navigator.get_current_rectangle() == rect
            True
        """
        if not self.selection_stack:
            return None
        return self.selection_stack[-1]

    def go_back(self) -> bool:
        """Go back to the previous grid level.

        Pops the current selection from the stack and returns to the parent grid.

        Returns:
            True if successfully went back, False if already at root level

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig())
            >>> rect = Rectangle(0, 0, 1000, 1000)
            >>> navigator.initialize(rect)
            >>> navigator.select_cell("h")  # Select first cell
            GridCell(...)
            >>> navigator.go_back()  # Go back to root
            True
            >>> navigator.go_back()  # Can't go back further
            False
        """
        if len(self.selection_stack) <= 1:
            return False

        self.selection_stack.pop()
        self._update_current_grid()
        return True

    def reset(self) -> None:
        """Reset the navigator to inactive state.

        Clears all selection history and current cells.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> navigator = GridNavigator(GridConfig())
            >>> navigator.initialize(Rectangle(0, 0, 100, 100))
            >>> navigator.is_active()
            True
            >>> navigator.reset()
            >>> navigator.is_active()
            False
        """
        self.selection_stack.clear()
        self.current_cells.clear()

    def is_active(self) -> bool:
        """Check if the navigator is currently active.

        Returns:
            True if navigation is active (has a selection stack), False otherwise

        Examples:
            >>> from keymouse.config import GridConfig
            >>> navigator = GridNavigator(GridConfig())
            >>> navigator.is_active()
            False
            >>> navigator.initialize(Rectangle(0, 0, 100, 100))
            >>> navigator.is_active()
            True
        """
        return len(self.selection_stack) > 0

    def can_subdivide_current(self) -> bool:
        """Check if the current rectangle can be subdivided further.

        Returns:
            True if current rectangle can be subdivided, False otherwise

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> config = GridConfig(min_width=50, min_height=50)
            >>> navigator = GridNavigator(config)
            >>> navigator.initialize(Rectangle(0, 0, 1920, 1080))
            >>> navigator.can_subdivide_current()
            True
        """
        current_rect = self.get_current_rectangle()
        if current_rect is None:
            return False

        return self.subdivider.can_subdivide(
            current_rect,
            rows=self.grid_config.rows,
            cols=self.grid_config.columns,
            min_width=self.grid_config.min_width,
            min_height=self.grid_config.min_height,
        )

    def _update_current_grid(self) -> None:
        """Update the current grid cells based on the top of the selection stack.

        This is an internal method called after stack changes.
        """
        if not self.selection_stack:
            self.current_cells = []
            return

        current_rect = self.selection_stack[-1]
        self.current_cells = self.subdivider.create_grid(
            current_rect, rows=self.grid_config.rows, cols=self.grid_config.columns, keys=self.grid_config_keys
        )

    @property
    def grid_config_keys(self) -> list[str]:
        """Get the grid keys from the configuration.

        Returns:
            List of keys for grid cells
        """
        # Use provided grid keys if available
        if self._grid_keys is not None:
            return self._grid_keys

        # Otherwise generate default keys
        num_keys = self.grid_config.rows * self.grid_config.columns
        default_keys = ["h", "j", "k", "l"]

        # Repeat or truncate to match grid size
        if num_keys == 4:
            return default_keys
        elif num_keys < 4:
            return default_keys[:num_keys]
        else:
            # For larger grids, generate keys
            return [chr(ord("a") + i) for i in range(num_keys)]
