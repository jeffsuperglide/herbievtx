import argparse

# from herbievtx import __version__
from herbievtx._vortex import VORTEX_VERSION
from herbievtx.fetch import fetch
from herbievtx.paths import vortex_home


def main() -> None:
    parser = argparse.ArgumentParser(prog="herbievtx")
    # parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    setup = sub.add_parser("setup", help=f"Download Vortex {VORTEX_VERSION}")
    setup.add_argument("--dest", help="Install location (overrides VORTEX_HOME)")
    setup.add_argument("--force", action="store_true", help="Re-download")
    setup.add_argument("--quiet", action="store_true", help="No progress bar")

    where = sub.add_parser("where", help="Print the resolved Vortex location")
    where.add_argument("--dest", help="Show path for this override")

    args = parser.parse_args()
    if args.cmd == "setup":
        fetch(dest=args.dest, force=args.force, show_progress=not args.quiet)
    elif args.cmd == "where":
        print(vortex_home(args.dest))
