import os
from pathlib import Path

from platformdirs import user_data_dir

from herbievtx._vortex import VORTEX_VERSION


def vortex_home(override: str | os.PathLike | None = None) -> Path:
    """
    Resolve the Vortex installation directory.

    Priority is explicit override, then the ``VORTEX_HOME`` environment
    variable, then the per-user data directory.

    Parameters
    ----------
    override : str or os.PathLike, optional
        Explicit install location. Takes precedence over everything else.

    Returns
    -------
    pathlib.Path
        Resolved Vortex home directory.
    """
    if override:
        return Path(override).expanduser()
    if env := os.environ.get("VORTEX_HOME"):
        return Path(env).expanduser()
    return Path(user_data_dir("herbievtx")) / "vortex" / VORTEX_VERSION


def find_app_dir(home: Path) -> Path:
    """
    Locate the folder holding Vortex's jars (handles nested macOS bundles).

    Parameters
    ----------
    home : pathlib.Path
        Vortex home directory to search.

    Returns
    -------
    pathlib.Path
        Directory named ``app`` that contains at least one ``.jar`` file.

    Raises
    ------
    FileNotFoundError
        If no ``app`` directory containing jars is found under ``home``.
    """
    direct = home / "app"
    if direct.is_dir() and any(direct.glob("*.jar")):
        return direct
    for candidate in home.rglob("app"):
        if candidate.is_dir() and any(candidate.glob("*.jar")):
            return candidate
    raise FileNotFoundError(
        f"No Vortex jars found under {home}. Run 'herbievtx setup'."
    )
