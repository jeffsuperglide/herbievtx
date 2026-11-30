VORTEX_VERSION = "1.1.1"
VORTEX_REPO = "HydrologicEngineeringCenter/Vortex"

# Only the macOS name is confirmed. Verify the others against the release's Assets list.
VORTEX_ASSETS = {
    "windows": "vortex-{version}-win-x64.zip",
    "linux": "vortex-{version}-linux-x64.tar.gz",
    "macos": "vortex-{version}-macOS-x64.dmg",
}

# Optional: pin checksums after downloading once.
VORTEX_SHA256: dict[str, str] = {}
