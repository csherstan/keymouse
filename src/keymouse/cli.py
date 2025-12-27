"""Command-line interface for KeyMouse application.

This module provides the main entry point for the KeyMouse application using tyro.

Examples:
    Running the application::

        $ keymouse run
        $ keymouse configure
"""

import tyro
from pathlib import Path


def run(config_path: Path | None = None) -> None:
    """Start the KeyMouse application.

    Args:
        config_path: Optional path to configuration file (default: ~/.config/keymouse/config.json)

    Examples:
        $ keymouse run
        $ keymouse run --config-path /path/to/config.json
    """
    from keymouse.app import KeyMouseApp

    app = KeyMouseApp(config_path=config_path)
    app.run()


def configure(config_path: Path | None = None, port: int = 8765) -> None:
    """Open the configuration GUI in a web browser.

    Args:
        config_path: Optional path to configuration file (default: ~/.config/keymouse/config.json)
        port: Port to run the web server on (default: 8765)

    Examples:
        $ keymouse configure
        $ keymouse configure --config-path /path/to/config.json
        $ keymouse configure --port 9000
    """
    from keymouse.web import ConfigServer

    print("Starting configuration web server...")
    print(f"Opening browser at http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop the server")
    print()

    server = ConfigServer(config_path=config_path, port=port)
    server.start()


def main() -> None:
    """Main entry point for the KeyMouse CLI.

    This function is called when the `keymouse` command is run.
    It uses tyro to parse command-line arguments and dispatch to the appropriate function.
    """
    import sys

    if len(sys.argv) < 2:
        print("Usage: keymouse <command>")
        print("Commands:")
        print("  run        - Start the KeyMouse application")
        print("  configure  - Open configuration GUI")
        sys.exit(1)

    command = sys.argv[1]
    sys.argv = [sys.argv[0]] + sys.argv[2:]  # Remove command from argv for tyro

    if command == "run":
        tyro.cli(run)
    elif command == "configure":
        tyro.cli(configure)
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
