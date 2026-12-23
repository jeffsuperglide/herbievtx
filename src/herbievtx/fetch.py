"""
Download and unpack a pinned Vortex release into vendor/vortex/<version>/.
"""

import hashlib
import logging
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path

import requests

from herbievtx._vortex import VORTEX_ASSETS, VORTEX_REPO, VORTEX_SHA256, VORTEX_VERSION
from herbievtx.paths import vortex_home

logger = logging.getLogger(__name__)

# 1 << 20 bitwise left shift moving the bits of 1 twenty places to the left,
# which multiplies it by 2 twenty times 2^20 = 1_048_576.
# 2 ** 20 or 1024 * 1024 are same values.
CHUNK_SIZE = 1 << 20


def detect_os() -> str:
    """
    Detect the current operating system.

    Returns
    -------
    str
        One of ``"windows"``, ``"linux"`` or ``"macos"``.

    Raises
    ------
    RuntimeError
        If the operating system is not supported.
    """
    try:
        return {"Windows": "windows", "Linux": "linux", "Darwin": "macos"}[
            platform.system()
        ]
    except KeyError:
        raise RuntimeError(f"Unsupported OS: {platform.system()}") from None


def sha256(path: Path) -> str:
    """
    Compute the SHA-256 checksum of a file.

    Parameters
    ----------
    path : pathlib.Path
        File to hash. It is read in chunks of ``CHUNK_SIZE`` bytes.

    Returns
    -------
    str
        Hexadecimal SHA-256 digest.
    """
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(CHUNK_SIZE), b""):
            h.update(chunk)
    return h.hexdigest()


def _show(name: str, done: int, total: int, width: int = 30) -> None:
    """
    Write a download progress bar to stderr.

    Parameters
    ----------
    name : str
        Label shown beside the bar, typically the file name.
    done : int
        Bytes downloaded so far.
    total : int
        Total bytes expected. If 0, only the downloaded size is shown.
    width : int, default 30
        Width of the bar in characters.

    Returns
    -------
    None
    """
    mib = done / (1 << 20)  # mebibyte 2^20 or 1024 * 1024
    if total:
        frac = done / total
        filled = int(width * frac)
        bar = "#" * filled + "-" * (width - filled)
        sys.stderr.write(
            f"\r{name} [{bar}] {frac:6.1%} {mib:7.1f}/{total / (1 << 20):.1f} MiB"
        )
    else:
        sys.stderr.write(f"\r{name} {mib:7.1f} MiB")
    sys.stderr.flush()


def download(url: str, dest: Path, show_progress: bool = True) -> None:
    """
    Stream a file from a URL to disk.

    Parameters
    ----------
    url : str
        URL to download.
    dest : pathlib.Path
        Local file path to write.
    show_progress : bool, default True
        Whether to show a progress bar on stderr.

    Returns
    -------
    None

    Raises
    ------
    requests.HTTPError
        If the server returns an error status.
    """
    with requests.get(url, stream=True, timeout=60) as r:
        r.raise_for_status()
        total = int(r.headers.get("Content-Length", 0))
        done = 0
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=CHUNK_SIZE):
                f.write(chunk)
                done += len(chunk)
                if show_progress:
                    _show(dest.name, done, total)
    if show_progress:
        sys.stderr.write("\n")


def extract(archive: Path, target: Path) -> None:
    """
    Extract a ``.zip``, ``.tar.gz``/``.tgz`` or ``.dmg`` archive.

    Parameters
    ----------
    archive : pathlib.Path
        Archive to extract. The file extension selects the method.
    target : pathlib.Path
        Directory to extract into.

    Returns
    -------
    None

    Raises
    ------
    ValueError
        If the archive type is not supported.
    """
    name = archive.name
    if name.endswith(".zip"):
        with zipfile.ZipFile(archive) as z:
            z.extractall(target)
    elif name.endswith((".tar.gz", ".tgz")):
        with tarfile.open(archive) as t:
            t.extractall(target, filter="data")
    elif name.endswith(".dmg"):
        mount = Path(tempfile.mkdtemp(prefix="vortex_dmg_"))
        subprocess.run(
            [
                "hdiutil",
                "attach",
                str(archive),
                "-mountpoint",
                str(mount),
                "-nobrowse",
                "-quiet",
            ],
            check=True,
        )
        try:
            shutil.copytree(mount, target, dirs_exist_ok=True, symlinks=True)
        finally:
            subprocess.run(["hdiutil", "detach", str(mount), "-quiet"], check=False)
    else:
        raise ValueError(f"Unsupported archive type: {name}")


def fetch(
    dest: str | None = None, force: bool = False, show_progress: bool = True
) -> Path:
    """
    Download, verify and unpack the pinned Vortex release.

    Parameters
    ----------
    dest : str, optional
        Install location. Overrides ``VORTEX_HOME`` and the default data dir.
    force : bool, default False
        Re-download even if Vortex is already present.
    show_progress : bool, default True
        Whether to show a download progress bar.

    Returns
    -------
    pathlib.Path
        Directory containing the unpacked Vortex release.

    Raises
    ------
    RuntimeError
        If the OS is unsupported or the checksum does not match.
    """
    home = vortex_home(dest)
    if home.exists() and any(home.iterdir()) and not force:
        logger.info(f"Vortex already present at {home}")
        return home

    os_key = detect_os()
    asset = VORTEX_ASSETS[os_key].format(version=VORTEX_VERSION)
    url = (
        f"https://github.com/{VORTEX_REPO}/releases/download/v{VORTEX_VERSION}/{asset}"
    )

    home.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=home.parent) as tmp:
        tmp_path = Path(tmp)
        archive = tmp_path / asset
        logger.info(f"Downloading {url}")
        download(url, archive, show_progress)

        expected = VORTEX_SHA256.get(os_key)
        actual = sha256(archive)
        if expected and actual.lower() != expected.lower():
            raise RuntimeError(f"Checksum mismatch for {asset}: {actual}")
        if not expected:
            logger.info(f"No checksum pinned. sha256 = {actual}")

        logger.info("Extracting...")
        staging = tmp_path / "staging"
        staging.mkdir()
        extract(archive, staging)

        if home.exists():
            shutil.rmtree(home)
        shutil.move(str(staging), str(home))

    logger.info(f"Vortex {VORTEX_VERSION} ready at {home}")
    return home
