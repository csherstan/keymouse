"""Web server for configuration GUI.

This module provides a FastAPI web server that serves the configuration editor
interface and provides REST API endpoints to read/write configuration.

Examples:
    Starting the server::

        server = ConfigServer()
        server.start()
"""

import webbrowser
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from keymouse.config import AppConfig, ConfigManager, GridConfig, KeyBindings


class ConfigServer:
    """Web server for configuration GUI.

    Args:
        config_path: Path to configuration file. If None, uses default location.
        host: Host to bind the server to (default: "127.0.0.1")
        port: Port to bind the server to (default: 8765)

    Examples:
        >>> server = ConfigServer()
        >>> # server.start()  # Opens browser and starts server
    """

    def __init__(self, config_path: Path | None = None, host: str = "127.0.0.1", port: int = 8765) -> None:
        """Initialize configuration server.

        Args:
            config_path: Path to config file. If None, uses default location.
            host: Host to bind to (default: localhost)
            port: Port to bind to (default: 8765)
        """
        self.config_manager = ConfigManager(config_path)
        self.host = host
        self.port = port
        self.app = self._create_app()

    def _create_app(self) -> FastAPI:
        """Create and configure FastAPI application.

        Returns:
            Configured FastAPI application instance
        """
        app = FastAPI(
            title="KeyMouse Configuration",
            description="Web interface for configuring KeyMouse application",
            version="0.1.0",
        )

        # Get the directory containing this file
        web_dir = Path(__file__).parent

        @app.get("/", response_class=HTMLResponse)
        async def root() -> HTMLResponse:
            """Serve the main configuration page.

            Returns:
                HTML content for the configuration editor
            """
            html_path = web_dir / "index.html"
            if html_path.exists():
                return HTMLResponse(content=html_path.read_text(encoding="utf-8"))
            else:
                return HTMLResponse(content="<h1>Error: index.html not found</h1>", status_code=500)

        @app.get("/api/config")
        async def get_config() -> JSONResponse:
            """Get current configuration.

            Returns:
                JSON representation of current AppConfig

            Raises:
                HTTPException: If configuration cannot be loaded
            """
            try:
                config = self.config_manager.load()
                return JSONResponse(
                    content={
                        "key_bindings": {
                            "trigger": config.key_bindings.trigger,
                            "grid_keys": config.key_bindings.grid_keys,
                            "confirm": config.key_bindings.confirm,
                            "cancel": config.key_bindings.cancel,
                            "left_click": config.key_bindings.left_click,
                            "right_click": config.key_bindings.right_click,
                            "double_click": config.key_bindings.double_click,
                            "drag_start": config.key_bindings.drag_start,
                            "drag_end": config.key_bindings.drag_end,
                            "scroll_up": config.key_bindings.scroll_up,
                            "scroll_down": config.key_bindings.scroll_down,
                            "monitor_left": config.key_bindings.monitor_left,
                            "monitor_right": config.key_bindings.monitor_right,
                        },
                        "grid_config": {
                            "rows": config.grid_config.rows,
                            "columns": config.grid_config.columns,
                            "min_width": config.grid_config.min_width,
                            "min_height": config.grid_config.min_height,
                            "line_color": config.grid_config.line_color,
                            "line_width": config.grid_config.line_width,
                            "label_color": config.grid_config.label_color,
                            "label_size": config.grid_config.label_size,
                            "background_alpha": config.grid_config.background_alpha,
                        },
                    }
                )
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to load configuration: {e}") from e

        @app.post("/api/config")
        async def update_config(data: dict[str, Any]) -> JSONResponse:
            """Update configuration.

            Args:
                data: JSON data with key_bindings and grid_config objects

            Returns:
                Success response with validation results

            Raises:
                HTTPException: If validation fails or save fails
            """
            try:
                # Parse the incoming data
                key_bindings_data = data.get("key_bindings", {})
                grid_config_data = data.get("grid_config", {})

                # Create config objects
                key_bindings = KeyBindings(**key_bindings_data)
                grid_config = GridConfig(**grid_config_data)
                config = AppConfig(key_bindings=key_bindings, grid_config=grid_config)

                # Validate
                errors = config.validate()
                if errors:
                    return JSONResponse(
                        status_code=400, content={"success": False, "errors": errors, "message": "Validation failed"}
                    )

                # Save
                self.config_manager.save(config)

                return JSONResponse(
                    content={"success": True, "message": "Configuration saved successfully", "errors": []}
                )

            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Failed to save configuration: {e}") from e

        @app.post("/api/validate")
        async def validate_config(data: dict[str, Any]) -> JSONResponse:
            """Validate configuration without saving.

            Args:
                data: JSON data with key_bindings and grid_config objects

            Returns:
                Validation results with errors list
            """
            try:
                # Parse the incoming data
                key_bindings_data = data.get("key_bindings", {})
                grid_config_data = data.get("grid_config", {})

                # Create config objects
                key_bindings = KeyBindings(**key_bindings_data)
                grid_config = GridConfig(**grid_config_data)
                config = AppConfig(key_bindings=key_bindings, grid_config=grid_config)

                # Validate
                errors = config.validate()

                return JSONResponse(content={"valid": len(errors) == 0, "errors": errors})

            except Exception as e:
                return JSONResponse(content={"valid": False, "errors": [f"Parse error: {e}"]})

        return app

    def start(self, open_browser: bool = True) -> None:
        """Start the web server and optionally open browser.

        Args:
            open_browser: Whether to automatically open browser (default: True)
        """
        url = f"http://{self.host}:{self.port}"

        if open_browser:
            # Open browser before starting server
            webbrowser.open(url)

        # Start server (this blocks)
        uvicorn.run(self.app, host=self.host, port=self.port, log_level="info")
