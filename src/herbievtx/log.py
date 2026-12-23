"""
Logging setup
"""

import logging

from rich.console import Console
from rich.logging import RichHandler

console = Console()  # share with Progress bars, etc.


def setup_logging(level: str = "INFO", logfile: str | None = None) -> None:
    """
    Configure root logging with a Rich console handler.

    Parameters
    ----------
    level : str, default "INFO"
        Logging level name, e.g. ``"DEBUG"`` or ``"WARNING"``.
    logfile : str, optional
        If given, logs are also written to this file.

    Returns
    -------
    None
    """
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
