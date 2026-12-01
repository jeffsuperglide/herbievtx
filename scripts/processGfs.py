"""
Download GFS using Herbie and process with vortex
"""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from jpype import JString

from herbievtx.jvm import ensure_jvm


def ensure_parent_dir(file_path: Path | str) -> Path:
    file_path = Path(file_path).expanduser()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    return file_path


def grib_file(f: int) -> Path:
    from herbie.core import Herbie

    # Recent HRRR analysis hour; yesterday avoids not-yet-published data.
    d = datetime.now(UTC) - timedelta(hours=4)
    when = d.replace(
        hour=(d.hour // 6) * 6, minute=0, second=0, microsecond=0, tzinfo=None
    )
    H = Herbie(
        date=when,
        model="gfs",
        product="pgrb2full.0p50",
        fxx=f,
    )
    path = H.download(
        search=":PRATE:surface:.* hour ave fcst:"
    )  # small subset, not the full file
    path = Path(path)

    return path


def discover_variables(paths: list[str]):
    from java.util import ArrayList
    from mil.army.usace.hec.vortex.io import DataReader

    jpaths = ArrayList([JString(p) for p in paths])

    available = [[str(v) for v in DataReader.getVariables(p)] for p in jpaths]

    for av in available:
        for v in av:
            if "Precipitation" in v:
                print(f"{v}")


def vortex_process(paths: list[str]):
    # from mil.army.usace.hec.vortex.geo import WktFactory
    from java.util import ArrayList
    from mil.army.usace.hec.vortex.io import BatchImporter

    jstrings = [JString(p) for p in paths]
    jpaths = ArrayList(jstrings)
    print(jpaths, type(jpaths))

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
        "partC": "PRECIPITATION",
        "partF": "GFS 0p50",
        "dataType": "PER-CUM",
        "units": "MM",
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
    # make sure the jvm is started with Vortex
    ensure_jvm()

    # get the grib with Herbie
    for f in range(3, 15, 3):
        grib_path = grib_file(f)
        # print(grib_path)

        # process into DSS
        # discover_variables([grib_path.as_posix()])
        vortex_process([grib_path.as_posix()])


if __name__ == "__main__":
    main()
