"""
Command-line interface for herbievtx.
"""

import logging
from typing import Annotated

import typer

# from herbievtx import __version__
from herbievtx._vortex import VORTEX_VERSION
from herbievtx.fetch import fetch
from herbievtx.log import setup_logging
from herbievtx.paths import vortex_home

logger = logging.getLogger(__name__)

LEVELS = [logging.ERROR, logging.WARNING, logging.INFO, logging.DEBUG]
DEFAULT_INDEX = 1  # WARNING

app = typer.Typer(
    name="herbievtx",
    help="Download NOAA model data with Herbie and process it with HEC-Vortex.",
    no_args_is_help=True,
    add_completion=False,
)


@app.callback()  # make this apply to every subcommand
def common(
    verbose: Annotated[
        int,
        typer.Option(
            "--verbose",
            "-v",
            count=True,
            help="Increase log detail (-v INFO, -vv DEBUG).",
        ),
    ] = 0,
    quiet: Annotated[
        int,
        typer.Option("--quiet", "-q", count=True, help="Only show errors."),
    ] = 0,
    # logfile: Annotated[
    #     str | None,
    #     typer.Option("--logfile", help="Also write logs to this file."),
    # ] = None,
) -> None:
    """
    Configure logging for every subcommand.

    Parameters
    ----------
    verbose : int, default 0
        Number of ``-v`` flags; each raises log detail one level.
    quiet : int, default 0
        Number of ``-q`` flags; each lowers log detail one level.

    Returns
    -------
    None
    """
    idx = max(0, min(len(LEVELS) - 1, DEFAULT_INDEX + verbose - quiet))
    level = logging.getLevelName(LEVELS[idx])
    # setup_logging(level, logfile)
    setup_logging(level)
    logger.debug("Log level set to %s", level)


@app.command(help=f"Download Vortex {VORTEX_VERSION}")
def setup(
    dest: Annotated[
        str | None,
        typer.Option(help="Install location (overrides VORTEX_HOME)"),
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Re-download")] = False,
    quiet: Annotated[bool, typer.Option("--quiet", help="No progress bar")] = False,
) -> None:
    """
    Download and unpack the pinned Vortex release.

    Parameters
    ----------
    dest : str, optional
        Install location. Overrides ``VORTEX_HOME``.
    force : bool, default False
        Re-download even if Vortex is already present.
    quiet : bool, default False
        Suppress the download progress bar.

    Returns
    -------
    None
    """
    fetch(dest=dest, force=force, show_progress=not quiet)


@app.command(help="Print the resolved Vortex location")
def where(
    dest: Annotated[
        str | None,
        typer.Option(help="Show path for this override"),
    ] = None,
) -> None:
    """
    Print the resolved Vortex location.

    Parameters
    ----------
    dest : str, optional
        Override path to resolve instead of the default.

    Returns
    -------
    None
    """
    typer.echo(vortex_home(dest))


def main() -> None:
    """
    Run the herbievtx command-line application.

    Returns
    -------
    None
    """
    app()
