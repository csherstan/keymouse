"""Transparent overlay window for KeyMouse grid display.

This module provides a transparent, always-on-top window that displays
the grid overlay on top of all other applications.

Examples:
    Creating and showing an overlay window::

        from keymouse.overlay.window import OverlayWindow
        from keymouse.overlay.renderer import GridRenderer
        from keymouse.config import GridConfig
        from keymouse.models import Rectangle, GridCell

        config = GridConfig()
        window = OverlayWindow(config)
        monitor_rect = Rectangle(x=0, y=0, width=1920, height=1080)
        window.initialize(monitor_rect)

        cells = [...]  # Grid cells to display
        window.update_grid(cells)
        window.show()
"""

import tkinter as tk

from keymouse.config import GridConfig
from keymouse.models import GridCell, Rectangle
from keymouse.overlay.renderer import GridRenderer


class OverlayWindow:
    """Transparent overlay window for displaying grid navigation.

    Creates a fullscreen, transparent, always-on-top window using Tkinter.
    The window displays the grid overlay and handles rendering updates.

    Args:
        grid_config: Configuration for grid appearance

    Attributes:
        grid_config: Grid configuration
        renderer: GridRenderer for drawing the grid
        root: Tkinter root window (None until initialized)
        canvas: Tkinter canvas for drawing (None until initialized)
        monitor_rect: Rectangle defining the window bounds

    Examples:
        >>> from keymouse.config import GridConfig
        >>> from keymouse.models import Rectangle
        >>> config = GridConfig()
        >>> window = OverlayWindow(config)
        >>> monitor = Rectangle(0, 0, 1920, 1080)
        >>> window.initialize(monitor)
        >>> window.is_initialized()
        True
    """

    def __init__(self, grid_config: GridConfig) -> None:
        """Initialize the overlay window.

        Args:
            grid_config: Configuration for grid appearance
        """
        self.grid_config = grid_config
        self.renderer = GridRenderer(grid_config)
        self.root: tk.Tk | None = None
        self.canvas: tk.Canvas | None = None
        self.monitor_rect: Rectangle | None = None
        self._is_visible = False

    def initialize(self, monitor_rect: Rectangle) -> None:
        """Initialize the window for a specific monitor.

        Creates the Tkinter window and canvas with the specified dimensions.
        The window is created but not shown until show() is called.

        Args:
            monitor_rect: Rectangle defining the window position and size

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 1920, 1080))
            >>> window.monitor_rect.width
            1920
        """
        self.monitor_rect = monitor_rect

        # Create root window if it doesn't exist
        if self.root is None:
            self.root = tk.Tk()

        # Clear existing widgets if reinitializing
        for widget in self.root.winfo_children():
            widget.destroy()

        # Configure window properties
        self.root.overrideredirect(True)  # Remove window decorations
        self.root.attributes("-topmost", True)  # Always on top
        self.root.attributes("-alpha", self.grid_config.background_alpha)  # Transparency

        # Try to make the window click-through (Linux-specific, may not work on all WMs)
        try:
            self.root.attributes("-transparentcolor", "black")
        except tk.TclError:
            # Not supported on this platform, skip
            pass

        # Set window geometry
        geometry_str = f"{monitor_rect.width}x{monitor_rect.height}+{monitor_rect.x}+{monitor_rect.y}"
        self.root.geometry(geometry_str)

        # Create canvas with semi-transparent background
        self.canvas = tk.Canvas(
            self.root,
            width=monitor_rect.width,
            height=monitor_rect.height,
            bg="black",
            highlightthickness=0,
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Initially hide the window
        self.root.withdraw()
        self._is_visible = False

    def update_grid(self, cells: list[GridCell]) -> None:
        """Update the displayed grid with new cells.

        Args:
            cells: List of grid cells to render

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle, GridCell
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 100, 100))
            >>> cells = [GridCell(key="h", rectangle=Rectangle(0, 0, 50, 50))]
            >>> window.update_grid(cells)
        """
        if self.canvas is None:
            raise RuntimeError("Window not initialized. Call initialize() first.")

        self.renderer.render(self.canvas, cells)

    def show(self) -> None:
        """Show the overlay window.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 100, 100))
            >>> window.show()
            >>> window.is_visible()
            True
        """
        if self.root is None:
            raise RuntimeError("Window not initialized. Call initialize() first.")

        self.root.deiconify()
        self.root.lift()
        self.root.focus_force()
        self._is_visible = True

    def hide(self) -> None:
        """Hide the overlay window.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 100, 100))
            >>> window.show()
            >>> window.hide()
            >>> window.is_visible()
            False
        """
        if self.root is None:
            return

        self.root.withdraw()
        self._is_visible = False

    def is_visible(self) -> bool:
        """Check if the window is currently visible.

        Returns:
            True if window is visible, False otherwise

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.is_visible()
            False
        """
        return self._is_visible

    def is_initialized(self) -> bool:
        """Check if the window has been initialized.

        Returns:
            True if initialize() has been called, False otherwise

        Examples:
            >>> from keymouse.config import GridConfig
            >>> window = OverlayWindow(GridConfig())
            >>> window.is_initialized()
            False
        """
        return self.root is not None and self.canvas is not None

    def destroy(self) -> None:
        """Destroy the window and free resources.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 100, 100))
            >>> window.destroy()
            >>> window.is_initialized()
            False
        """
        if self.root is not None:
            self.root.destroy()
            self.root = None
            self.canvas = None
            self._is_visible = False

    def initialize_hidden(self) -> None:
        """Initialize a hidden Tkinter root window for the event loop.

        This creates the Tkinter root without displaying anything, allowing
        the main event loop to run. The actual overlay window will be created
        later when needed.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize_hidden()
            >>> window.root is not None
            True
        """
        if self.root is None:
            self.root = tk.Tk()
            self.root.withdraw()  # Hide the root window

    def run_mainloop(self) -> None:
        """Run the Tkinter main event loop.

        This blocks until the application is shut down.

        Examples:
            >>> from keymouse.config import GridConfig
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize_hidden()
            >>> # window.run_mainloop() would block
        """
        if self.root is not None:
            self.root.mainloop()

    def set_geometry(self, monitor_rect: Rectangle) -> None:
        """Update window geometry to a new monitor or position.

        Args:
            monitor_rect: New rectangle defining window position and size

        Examples:
            >>> from keymouse.config import GridConfig
            >>> from keymouse.models import Rectangle
            >>> window = OverlayWindow(GridConfig())
            >>> window.initialize(Rectangle(0, 0, 1920, 1080))
            >>> window.set_geometry(Rectangle(1920, 0, 1920, 1080))  # Move to second monitor
        """
        if self.root is None:
            raise RuntimeError("Window not initialized. Call initialize() first.")

        print(f"DEBUG: set_geometry called with rect={monitor_rect}")
        print(f"DEBUG: Window was_visible={self._is_visible}")

        # Remember if window was visible
        was_visible = self._is_visible

        # For windows with overrideredirect, we need to withdraw/deiconify
        # to force the window manager to reposition the window
        if was_visible:
            print(f"DEBUG: Withdrawing window")
            self.root.withdraw()

        self.monitor_rect = monitor_rect
        geometry_str = f"{monitor_rect.width}x{monitor_rect.height}+{monitor_rect.x}+{monitor_rect.y}"
        print(f"DEBUG: Setting geometry to: {geometry_str}")
        self.root.geometry(geometry_str)

        # Resize canvas
        if self.canvas is not None:
            self.canvas.config(width=monitor_rect.width, height=monitor_rect.height)
            print(f"DEBUG: Canvas resized to {monitor_rect.width}x{monitor_rect.height}")

        # Force window update to ensure geometry change takes effect
        self.root.update_idletasks()

        # Re-show window if it was visible
        if was_visible:
            print(f"DEBUG: Deiconifying and lifting window")
            self.root.deiconify()
            self.root.lift()
            self.root.update_idletasks()

        print(f"DEBUG: Final window geometry: {self.root.geometry()}")
