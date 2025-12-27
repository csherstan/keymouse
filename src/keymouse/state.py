"""Application state management for KeyMouse.

This module defines the application state machine and manages transitions
between different operational states.

Examples:
    Managing application state::

        from keymouse.state import StateManager, AppState

        manager = StateManager()
        assert manager.current_state == AppState.INACTIVE

        manager.activate()
        assert manager.current_state == AppState.ACTIVE

        manager.start_drag()
        assert manager.current_state == AppState.DRAGGING
"""

from dataclasses import dataclass
from enum import Enum, auto


class AppState(Enum):
    """Application operational states.

    The application follows this state machine:
    - INACTIVE: Waiting for trigger key
    - ACTIVE: Overlay visible, user navigating grid
    - DRAGGING: Drag operation in progress (between drag_start and drag_end)

    State Transitions:
    - INACTIVE -> ACTIVE: User presses trigger key
    - ACTIVE -> INACTIVE: User presses cancel or confirm
    - ACTIVE -> DRAGGING: User presses drag_start key
    - DRAGGING -> INACTIVE: User confirms drag endpoint

    Attributes:
        INACTIVE: Application idle, overlay hidden
        ACTIVE: Overlay displayed, accepting navigation input
        DRAGGING: Drag operation active, waiting for endpoint selection
    """

    INACTIVE = auto()
    ACTIVE = auto()
    DRAGGING = auto()


@dataclass
class DragState:
    """State information for drag operations.

    Args:
        start_x: X-coordinate of drag start position
        start_y: Y-coordinate of drag start position

    Examples:
        >>> drag = DragState(start_x=100, start_y=200)
        >>> drag.start_x
        100
    """

    start_x: int
    start_y: int


class StateManager:
    """Manages application state transitions.

    The state manager enforces valid state transitions and maintains
    drag operation state when needed.

    Attributes:
        current_state: Current application state
        drag_state: Drag operation state (None when not dragging)

    Examples:
        >>> manager = StateManager()
        >>> manager.current_state
        <AppState.INACTIVE: 1>
        >>> manager.activate()
        >>> manager.is_active()
        True
    """

    def __init__(self) -> None:
        """Initialize state manager in INACTIVE state."""
        self.current_state: AppState = AppState.INACTIVE
        self.drag_state: DragState | None = None

    def activate(self) -> None:
        """Transition to ACTIVE state.

        This is called when the user presses the trigger key to show the overlay.

        Raises:
            ValueError: If not in INACTIVE state

        Examples:
            >>> manager = StateManager()
            >>> manager.activate()
            >>> manager.current_state
            <AppState.ACTIVE: 2>
        """
        if self.current_state != AppState.INACTIVE:
            raise ValueError(f"Cannot activate from state {self.current_state}")

        self.current_state = AppState.ACTIVE
        self.drag_state = None

    def deactivate(self) -> None:
        """Transition to INACTIVE state.

        This is called when the user cancels, confirms a selection, or completes a drag.
        Can be called from any state.

        Examples:
            >>> manager = StateManager()
            >>> manager.activate()
            >>> manager.deactivate()
            >>> manager.current_state
            <AppState.INACTIVE: 1>
        """
        self.current_state = AppState.INACTIVE
        self.drag_state = None

    def start_drag(self, x: int, y: int) -> None:
        """Start a drag operation.

        Transitions from ACTIVE to DRAGGING and stores the drag start position.

        Args:
            x: X-coordinate of drag start position
            y: Y-coordinate of drag start position

        Raises:
            ValueError: If not in ACTIVE state

        Examples:
            >>> manager = StateManager()
            >>> manager.activate()
            >>> manager.start_drag(100, 200)
            >>> manager.current_state
            <AppState.DRAGGING: 3>
            >>> manager.drag_state.start_x
            100
        """
        if self.current_state != AppState.ACTIVE:
            raise ValueError(f"Cannot start drag from state {self.current_state}")

        self.current_state = AppState.DRAGGING
        self.drag_state = DragState(start_x=x, start_y=y)

    def get_drag_start(self) -> tuple[int, int] | None:
        """Get the drag start position if currently dragging.

        Returns:
            Tuple of (x, y) coordinates if dragging, None otherwise

        Examples:
            >>> manager = StateManager()
            >>> manager.get_drag_start() is None
            True
            >>> manager.activate()
            >>> manager.start_drag(50, 75)
            >>> manager.get_drag_start()
            (50, 75)
        """
        if self.drag_state is None:
            return None
        return (self.drag_state.start_x, self.drag_state.start_y)

    def is_active(self) -> bool:
        """Check if application is in ACTIVE state.

        Returns:
            True if in ACTIVE state, False otherwise

        Examples:
            >>> manager = StateManager()
            >>> manager.is_active()
            False
            >>> manager.activate()
            >>> manager.is_active()
            True
        """
        return self.current_state == AppState.ACTIVE

    def is_dragging(self) -> bool:
        """Check if application is in DRAGGING state.

        Returns:
            True if in DRAGGING state, False otherwise

        Examples:
            >>> manager = StateManager()
            >>> manager.is_dragging()
            False
            >>> manager.activate()
            >>> manager.start_drag(0, 0)
            >>> manager.is_dragging()
            True
        """
        return self.current_state == AppState.DRAGGING

    def is_inactive(self) -> bool:
        """Check if application is in INACTIVE state.

        Returns:
            True if in INACTIVE state, False otherwise

        Examples:
            >>> manager = StateManager()
            >>> manager.is_inactive()
            True
            >>> manager.activate()
            >>> manager.is_inactive()
            False
        """
        return self.current_state == AppState.INACTIVE
