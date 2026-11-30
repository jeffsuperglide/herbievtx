import os
from pathlib import Path

from platformdirs import user_data_dir

from herbievtx._vortex import VORTEX_VERSION


def vortex_home(override: str | os.PathLike | None = None) -> Path:
    """Priority: explicit override > VORTEX_HOME env var > per-user data dir."""
    if override:
        return Path(override).expanduser()
    if env := os.environ.get("VORTEX_HOME"):
        return Path(env).expanduser()
    return Path(user_data_dir("herbievtx")) / "vortex" / VORTEX_VERSION


def find_app_dir(home: Path) -> Path:
    """Locate the folder holding Vortex's jars (handles nested macOS bundles)."""
    direct = home / "app"
    if direct.is_dir() and any(direct.glob("*.jar")):
        return direct
    for candidate in home.rglob("app"):
        if candidate.is_dir() and any(candidate.glob("*.jar")):
            return candidate
    raise FileNotFoundError(
        f"No Vortex jars found under {home}. Run 'herbievtx setup'."
    )
