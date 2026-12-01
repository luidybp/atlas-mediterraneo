import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = ROOT_DIR / "scripts" / "cache" / "historical_basemaps"

BASE_URL = (
    "https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/"
)

FILES = [
    "world_bc5000.geojson",
    "world_bc3000.geojson",
    "world_bc2000.geojson",
    "world_bc1500.geojson",
    "world_bc1000.geojson",
    "world_bc700.geojson",
    "world_bc500.geojson",
    "world_bc323.geojson",
    "world_bc300.geojson",
    "world_bc200.geojson",
    "world_bc100.geojson",
    "world_bc1.geojson",
    "world_100.geojson",
    "world_300.geojson",
    "world_400.geojson",
    "world_500.geojson",
    "world_600.geojson",
    "world_700.geojson",
    "world_800.geojson",
    "world_1000.geojson",
    "world_1100.geojson",
    "world_1200.geojson",
    "world_1300.geojson",
    "world_1400.geojson",
    "world_1492.geojson",
    "world_1530.geojson",
    "world_1600.geojson",
    "world_1700.geojson",
    "world_1815.geojson",
    "world_1880.geojson",
    "world_1914.geojson",
    "world_1920.geojson",
]


def main():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        dest = CACHE_DIR / name
        if dest.exists() and dest.stat().st_size > 100:
            print(f"SKIP (cached): {name}")
            continue
        url = BASE_URL + name
        req = urllib.request.Request(url, headers={"User-Agent": "AtlasMediterraneo/2.0"})
        with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as out:
            out.write(resp.read())
        print(f"OK: {name} ({dest.stat().st_size // 1024} KB)")
    print(f"Total cached files: {len(FILES)}")


if __name__ == "__main__":
    main()
