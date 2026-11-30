from datetime import UTC, datetime, timedelta
from pathlib import Path

import jpype
import pytest

from herbievtx.jvm import ensure_jvm
from herbievtx.paths import vortex_home

pytestmark = pytest.mark.integration


@pytest.fixture(scope="session")
def grib_file() -> Path:
    from herbie.core import Herbie

    # Recent HRRR analysis hour; yesterday avoids not-yet-published data.
    when = (datetime.now(UTC) - timedelta(days=1)).replace(
        hour=6, minute=0, second=0, microsecond=0, tzinfo=None
    )
    H = Herbie(
        when,
        model="hrrr",
        product="sfc",
        fxx=6,
    )
    path = H.download(search=":APCP:")  # small subset, not the full file
    path = Path(path)
    assert path.exists() and path.stat().st_size > 0
    return path


def test_download_grib(grib_file):
    print("GRIB file:", grib_file, f"({grib_file.stat().st_size:,} bytes)")
    assert grib_file.exists()


@pytest.fixture(scope="session")
def jvm():
    if not vortex_home().exists():
        pytest.skip("Vortex not installed. Run 'herbievtx setup'.")
    ensure_jvm()
    return True


def test_jvm_starts(jvm):
    assert jpype.isJVMStarted()
    System = jpype.JClass("java.lang.System")
    print("Java version:", System.getProperty("java.version"))
    print("Library path:", System.getProperty("java.library.path"))
    print("GDAL data:", System.getProperty("vortex.gdal.data"))
    print("PROJ lib:", System.getProperty("vortex.proj.lib"))
    assert System.getProperty("vortex.gdal.data")


def test_vortex_reads_grib(grib_file, jvm):
    DataReader = jpype.JClass("mil.army.usace.hec.vortex.io.DataReader")
    variables = [str(v) for v in DataReader.getVariables(str(grib_file))]
    print("Variables:", variables)
    assert variables, "Vortex returned no variables for the GRIB file"
