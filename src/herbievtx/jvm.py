import logging
import os
import sys

import jpype
import jpype.imports

from herbievtx.paths import find_app_dir, vortex_home

logger = logging.getLogger(__name__)


def ensure_jvm(max_heap: str = "2g") -> None:
    """
    Start the JVM with the Vortex jars and native libraries on the path.

    Does nothing (apart from a warning) if the JVM is already running.

    Parameters
    ----------
    max_heap : str, default "2g"
        Maximum JVM heap size passed as ``-Xmx``.

    Returns
    -------
    None

    Raises
    ------
    RuntimeError
        If the Vortex home directory does not exist.
    FileNotFoundError
        If no Vortex jars can be found under the Vortex home.
    """
    if jpype.isJVMStarted():
        logger.warning("JVM already started")
        return

    home = vortex_home()
    if not home.exists():
        raise RuntimeError(
            f"Vortex not found at {home}. Run 'herbievtx setup' or set VORTEX_HOME."
        )

    app = find_app_dir(home)
    gdal = app / "gdal"
    netcdf = app / "netcdf"

    # PATH: app;app\gdal;app\netcdf;%PATH%
    path_dirs = [str(app), str(gdal), str(netcdf)]
    os.environ["PATH"] = os.pathsep.join(path_dirs + [os.environ.get("PATH", "")])
    if sys.platform == "win32":
        # logger.info("Windows 32-bit system detected")
        for d in path_dirs:
            if os.path.isdir(d):
                os.add_dll_directory(d)

    jpype.startJVM(
        f"-Xmx{max_heap}",
        f"-Djava.library.path={app}{os.pathsep}{gdal}",
        f"-Dvortex.gdal.data={gdal / 'gdal-data'}",
        f"-Dvortex.proj.lib={gdal / 'projlib'}",
        classpath=[str(app / "*")],
    )
