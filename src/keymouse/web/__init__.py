"""Web-based configuration GUI for KeyMouse.

This module provides a web interface for editing KeyMouse configuration through
a browser-based GUI.

Examples:
    Starting the configuration server::

        from keymouse.web import ConfigServer

        server = ConfigServer()
        server.start()  # Opens browser and starts server
"""

from keymouse.web.server import ConfigServer

__all__ = ["ConfigServer"]
