"""
Pinned Vortex release metadata (version, repository, assets, checksums).

Attributes
----------
VORTEX_VERSION : str
    Pinned Vortex release version.
VORTEX_REPO : str
    GitHub ``owner/repo`` hosting the Vortex releases.
VORTEX_ASSETS : dict of str to str
    Release asset filename template per OS key; ``{version}`` is formatted in.
VORTEX_SHA256 : dict of str to str
    Expected SHA-256 checksum of each OS asset.
"""

VORTEX_VERSION = "1.1.1"
VORTEX_REPO = "HydrologicEngineeringCenter/Vortex"

# Only the macOS name is confirmed. Verify the others against the release's Assets list.
VORTEX_ASSETS = {
    "windows": "vortex-{version}-win-x64.zip",
    "linux": "vortex-{version}-linux-x64.tar.gz",
    "macos": "vortex-{version}-macOS-x64.dmg",
}

# Optional: pin checksums after downloading once.
VORTEX_SHA256: dict[str, str] = {
    "windows": "7af64de8f805d353aa8770b0fc79f5861d2787cc2db8b63971993d541268e86d",
    "linux": "32db39059d1a2c6cbd70d9242be4ef737e83c8adcf4d7aa5c8a5f4bd337d4b4c",
    "macos": "4970fdfd5f2045ed77c917a5938dc1f9dfdc9310161ffe9330b6180b49b0900e",
}
