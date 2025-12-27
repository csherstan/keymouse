"""Grid overlay rendering for KeyMouse application.

This module handles drawing the grid lines and key labels on a Tkinter canvas.

Examples:
    Rendering a grid on a canvas::

        import tkinter as tk
        from keymouse.overlay.renderer import GridRenderer
        from keymouse.config import GridConfig
        from keymouse.models import Rectangle, GridCell

        root = tk.Tk()
        canvas = tk.Canvas(root, width=800, height=600)
        canvas.pack()

        renderer = GridRenderer(GridConfig())
        cells = [
            GridCell(key="h", rectangle=Rectangle(0, 0, 400, 300)),
            GridCell(key="j", rectangle=Rectangle(400, 0, 400, 300)),
            GridCell(key="k", rectangle=Rectangle(0, 300, 400, 300)),
            GridCell(key="l", rectangle=Rectangle(400, 300, 400, 300)),
        ]
        renderer.render(canvas, cells)
        root.mainloop()
"""

import tkinter as tk
from keymouse.config import GridConfig
from keymouse.models import GridCell


class GridRenderer:
    """Renders grid overlays on a Tkinter canvas.

    The renderer draws grid lines dividing cells and displays key labels
    at the center of each cell.

    Args:
        grid_config: Configuration for grid appearance (colors, line width, fonts)

    Examples:
        >>> import tkinter as tk
        >>> from keymouse.config import GridConfig
        >>> renderer = GridRenderer(GridConfig())
        >>> root = tk.Tk()
        >>> canvas = tk.Canvas(root)
        >>> # renderer.render(canvas, cells) would draw the grid
    """

    def __init__(self, grid_config: GridConfig) -> None:
        """Initialize the grid renderer.

        Args:
            grid_config: Configuration specifying visual appearance
        """
        self.grid_config = grid_config

    def render(self, canvas: tk.Canvas, cells: list[GridCell]) -> None:
        """Render grid cells on the canvas.

        Clears the canvas and draws:
        1. Grid lines dividing the cells
        2. Key labels at the center of each cell

        Args:
            canvas: Tkinter canvas to draw on
            cells: List of grid cells to render

        Examples:
            >>> import tkinter as tk
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle, GridCell
            >>> renderer = GridRenderer(GridConfig())
            >>> root = tk.Tk()
            >>> canvas = tk.Canvas(root, width=100, height=100)
            >>> cells = [GridCell(key="h", rectangle=Rectangle(0, 0, 50, 50))]
            >>> renderer.render(canvas, cells)
        """
        # Clear existing drawings
        canvas.delete("all")

        if not cells:
            return

        # Draw grid lines
        self._draw_grid_lines(canvas, cells)

        # Draw key labels
        self._draw_labels(canvas, cells)

    def _draw_grid_lines(self, canvas: tk.Canvas, cells: list[GridCell]) -> None:
        """Draw grid lines separating cells.

        Args:
            canvas: Canvas to draw on
            cells: Grid cells defining the grid structure
        """
        # Collect unique horizontal and vertical line positions
        x_positions: set[int] = set()
        y_positions: set[int] = set()

        for cell in cells:
            rect = cell.rectangle
            x_positions.add(rect.x)
            x_positions.add(rect.x + rect.width)
            y_positions.add(rect.y)
            y_positions.add(rect.y + rect.height)

        # Determine overall bounds
        if not cells:
            return

        min_x = min(cell.rectangle.x for cell in cells)
        max_x = max(cell.rectangle.x + cell.rectangle.width for cell in cells)
        min_y = min(cell.rectangle.y for cell in cells)
        max_y = max(cell.rectangle.y + cell.rectangle.height for cell in cells)

        # Convert to canvas-relative coordinates
        # The canvas is positioned at (min_x, min_y) in screen coordinates,
        # so we need to subtract the offset to get canvas coordinates
        offset_x = min_x
        offset_y = min_y

        # Draw vertical lines
        for x in sorted(x_positions):
            canvas.create_line(
                x - offset_x,
                0,
                x - offset_x,
                max_y - min_y,
                fill=self.grid_config.line_color,
                width=self.grid_config.line_width,
                tags="grid_line",
            )

        # Draw horizontal lines
        for y in sorted(y_positions):
            canvas.create_line(
                0,
                y - offset_y,
                max_x - min_x,
                y - offset_y,
                fill=self.grid_config.line_color,
                width=self.grid_config.line_width,
                tags="grid_line",
            )

    def _draw_labels(self, canvas: tk.Canvas, cells: list[GridCell]) -> None:
        """Draw key labels or dots at the center of each cell.

        For cells larger than dot_threshold, draws text labels.
        For smaller cells, draws dots to indicate clickable areas.

        Args:
            canvas: Canvas to draw on
            cells: Grid cells with keys to label
        """
        if not cells:
            return

        # Calculate offset for canvas-relative coordinates
        min_x = min(cell.rectangle.x for cell in cells)
        min_y = min(cell.rectangle.y for cell in cells)

        for cell in cells:
            center_x, center_y = cell.rectangle.center()

            # Convert to canvas-relative coordinates
            canvas_x = center_x - min_x
            canvas_y = center_y - min_y

            # Determine if cell is small enough to show dot instead of label
            is_small_cell = (
                self.grid_config.dot_threshold > 0
                and (cell.rectangle.width < self.grid_config.dot_threshold
                     or cell.rectangle.height < self.grid_config.dot_threshold)
            )

            if is_small_cell:
                # Draw a dot at the center
                radius = self.grid_config.dot_radius
                canvas.create_oval(
                    canvas_x - radius,
                    canvas_y - radius,
                    canvas_x + radius,
                    canvas_y + radius,
                    fill=self.grid_config.label_color,
                    outline=self.grid_config.label_color,
                    tags="label",
                )
            else:
                # Create text label
                canvas.create_text(
                    canvas_x,
                    canvas_y,
                    text=cell.key.upper(),
                    fill=self.grid_config.label_color,
                    font=("Arial", self.grid_config.label_size, "bold"),
                    tags="label",
                )

    def clear(self, canvas: tk.Canvas) -> None:
        """Clear all rendered content from the canvas.

        Args:
            canvas: Canvas to clear

        Examples:
            >>> import tkinter as tk
            >>> from keymouse.config import GridConfig
            >>> renderer = GridRenderer(GridConfig())
            >>> root = tk.Tk()
            >>> canvas = tk.Canvas(root)
            >>> renderer.clear(canvas)
        """
        canvas.delete("all")
