from typing import Annotated

import typer

# from herbievtx import __version__
from herbievtx._vortex import VORTEX_VERSION
from herbievtx.fetch import fetch
from herbievtx.paths import vortex_home

app = typer.Typer(
    name="herbievtx",
    help="Download NOAA model data with Herbie and process it with HEC-Vortex.",
    no_args_is_help=True,
    add_completion=False,
)


@app.command(help=f"Download Vortex {VORTEX_VERSION}")
def setup(
    dest: Annotated[
        str | None,
        typer.Option(help="Install location (overrides VORTEX_HOME)"),
    ] = None,
    force: Annotated[bool, typer.Option("--force", help="Re-download")] = False,
    quiet: Annotated[bool, typer.Option("--quiet", help="No progress bar")] = False,
) -> None:
    fetch(dest=dest, force=force, show_progress=not quiet)


@app.command(help="Print the resolved Vortex location")
def where(
    dest: Annotated[
        str | None,
        typer.Option(help="Show path for this override"),
    ] = None,
) -> None:
    typer.echo(vortex_home(dest))


def main() -> None:
    app()
