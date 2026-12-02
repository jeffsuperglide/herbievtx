"""
Logging setup
"""

import logging

from rich.console import Console
from rich.logging import RichHandler

console = Console()  # share with Progress bars, etc.


def setup_logging(level: str = "INFO", logfile: str | None = None) -> None:
    handlers: list[logging.Handler] = [
        RichHandler(console=console, rich_tracebacks=True, show_path=True)
    ]
    if logfile:
        fh = logging.FileHandler(logfile)
        fh.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")
        )
        handlers.append(fh)

    logging.basicConfig(
        level=level, format="%(message)s", datefmt="[%X]", handlers=handlers, force=True
    )
