"""
Download GFS using Herbie and process with vortex
"""

import logging
from datetime import UTC, datetime, timedelta
from pathlib import Path

from jpype import JString

from herbievtx.jvm import ensure_jvm
from herbievtx.log import setup_logging

setup_logging("INFO")
logger = logging.getLogger(__name__)

MODEL = "gfs"
PRODUCT = "pgrb2full.0p50"
SEARCH = ":PRATE:surface:.* hour ave fcst:"


def ensure_parent_dir(file_path: Path | str) -> Path:
    """
    Expand a path and create its parent directory if needed.

    Parameters
    ----------
    file_path : pathlib.Path or str
        File path; ``~`` is expanded.

    Returns
    -------
    pathlib.Path
        The expanded file path.
    """
    file_path = Path(file_path).expanduser()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path


def grib_file(f: int) -> Path | None:
    """
    Download a subset GFS GRIB2 file for one forecast hour.

    The model run is the most recent 6-hourly cycle at least 4 hours old.

    Parameters
    ----------
    f : int
        Forecast hour (``fxx``).

    Returns
    -------
    pathlib.Path or None
        Path to the downloaded GRIB2 subset, or None if Herbie could not
        find or download the data.
    """
    from herbie.core import Herbie

    # Recent HRRR analysis hour; yesterday avoids not-yet-published data.
    d = datetime.now(UTC) - timedelta(hours=4)
    when = d.replace(
        hour=(d.hour // 6) * 6, minute=0, second=0, microsecond=0, tzinfo=None
    )

    logger.info(f"Looking for {MODEL};{PRODUCT} at {when} for forecast hour f{f:>03}")
    logger.info(f"Subset based on '{SEARCH}'")
    H = Herbie(
        date=when,
        model=MODEL,
        product=PRODUCT,
        fxx=f,
    )

    try:
        path = H.download(search=SEARCH)  # small subset, not the full file
        path = Path(path)

        return path
    except ValueError as exc:
        msg = (
            f"Could not create Herbie for model={MODEL!r}, product={PRODUCT!r}, "
            f"date={when}, fxx={f}: {exc}"
        )
        logger.error(msg)


def discover_variables(paths: list[str]):
    """
    Log the precipitation variables available in each file.

    Parameters
    ----------
    paths : list of str
        Paths of files to inspect with Vortex.

    Returns
    -------
    None
    """
    from java.util import ArrayList
    from mil.army.usace.hec.vortex.io import DataReader

    jpaths = ArrayList([JString(p) for p in paths])

    available = [[str(v) for v in DataReader.getVariables(p)] for p in jpaths]

    for av in available:
        for v in av:
            if "Precipitation" in v:
                logger.info(f"{v}")


def vortex_process(paths: list[str]):
    """
    Import precipitation from GRIB2 files into a DSS database with Vortex.

    Data are resampled to a 2000 m grid in EPSG:5070 over the configured
    bounding box and written to ``C:\\Users\\Public\\RTS\\database\\precip.dss``.

    Parameters
    ----------
    paths : list of str
        Paths of GRIB2 files to import.

    Returns
    -------
    None
    """
    # from mil.army.usace.hec.vortex.geo import WktFactory
    from java.util import ArrayList
    from mil.army.usace.hec.vortex.io import BatchImporter

    jstrings = [JString(p) for p in paths]
    jpaths = ArrayList(jstrings)

    destination = ensure_parent_dir(r"C:\Users\Public\RTS\database\precip.dss")
    destination_str = JString(destination.as_posix())

    # [JString("Total_precipitation_surface_Mixed_intervals_Accumulation")]
    variables = ArrayList([JString("Precipitation_rate_surface_3_Hour_Average")])

    geo_options = {
        "targetCellSize": "2000",
        "targetEpsg": "5070",
        "resamplingMethod": "Bilinear",
        "minX": "-81.6251",
        "minY": "6.8749",
        "maxX": "-77.8749",
        "maxY": "10.6251",
        "envWkt": 'GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563,AUTHORITY["EPSG","7030"]],AUTHORITY["EPSG","6326"]],PRIMEM["Greenwich",0,AUTHORITY["EPSG","8901"]],UNIT["degree",0.0174532925199433,AUTHORITY["EPSG","9122"]],AUTHORITY["EPSG","4326"]]',
    }

    write_options = {
        "partA": "SHG",
        "partB": "Panama",
        "partC": "Precip",
        "partF": "GFS FULL 0p50",
        "dataType": "PER-CUM",
        "units": "mm",
    }

    importer = (
        BatchImporter.builder()
        .inFiles(jpaths)
        .variables(variables)
        .destination(destination_str)
        .geoOptions(geo_options)
        .writeOptions(write_options)
        .build()
    )

    importer.process()


def main():
    """
    Download GFS forecast hours 0-21 (3-hourly) and list precipitation variables.

    Starts the JVM with Vortex, then fetches each forecast hour with Herbie.
    The Vortex import step is currently commented out.

    Returns
    -------
    None
    """
    # make sure the jvm is started with Vortex
    ensure_jvm()

    # get the grib with Herbie
    for f in range(0, 24, 3):
        # process into DSS
        if grib_path := grib_file(f):
            logger.debug(f"grib_file() returned {grib_path.as_posix()}")

            discover_variables([grib_path.as_posix()])
            # vortex_process([grib_path.as_posix()])


if __name__ == "__main__":
    main()
