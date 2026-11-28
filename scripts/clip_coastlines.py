import json
import shutil
import urllib.request
from pathlib import Path

from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, box, mapping, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT_DIR = Path(__file__).resolve().parent.parent
ERAS_DIR = ROOT_DIR / "data" / "eras"
RAW_DIR = ROOT_DIR / "data" / "eras_raw"
CACHE_FILE = ROOT_DIR / "scripts" / "cache" / "ne_50m_land.geojson"

LAND_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
    "master/geojson/ne_50m_land.geojson"
)

# Recorte geográfico amplo ao redor do Mediterrâneo e Mar Negro
MED_BBOX = box(-18.0, 18.0, 55.0, 56.0)


def download_land_mask():
    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not CACHE_FILE.exists():
        print("Baixando malha costeira real (Natural Earth 1:50m)...")
        req = urllib.request.Request(LAND_URL, headers={"User-Agent": "AtlasMediterraneo/1.0"})
        with urllib.request.urlopen(req) as resp, open(CACHE_FILE, "wb") as out:
            out.write(resp.read())

    with open(CACHE_FILE, "r", encoding="utf-8") as f:
        land_geojson = json.load(f)

    land_parts = []
    for feat in land_geojson.get("features", []):
        geom = make_valid(shape(feat["geometry"]))
        clipped = geom.intersection(MED_BBOX)
        if not clipped.is_empty:
            land_parts.append(clipped)

    return unary_union(land_parts)


def extract_polygonal(geom):
    """Remove pontos ou linhas soltas que possam sobrar após a interseção."""
    if geom.is_empty:
        return None
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom
    if isinstance(geom, GeometryCollection):
        polys = []
        for g in geom.geoms:
            if isinstance(g, Polygon):
                polys.append(g)
            elif isinstance(g, MultiPolygon):
                polys.extend(g.geoms)
        if not polys:
            return None
        return polys[0] if len(polys) == 1 else MultiPolygon(polys)
    return None


def round_coords(obj, decimals=4):
    """Reduz casas decimais para manter os GeoJSONs leves no navegador."""
    if isinstance(obj, float):
        return round(obj, decimals)
    if isinstance(obj, list):
        return [round_coords(item, decimals) for item in obj]
    if isinstance(obj, tuple):
        return [round_coords(item, decimals) for item in obj]
    return obj


def main():
    if not RAW_DIR.exists():
        RAW_DIR.mkdir(parents=True, exist_ok=True)
        for file in ERAS_DIR.glob("*.geojson"):
            shutil.copy2(file, RAW_DIR / file.name)
        print(f"Backup dos polígonos originais salvo em {RAW_DIR}")

    land_mask = download_land_mask()

    for raw_file in sorted(RAW_DIR.glob("*.geojson")):
        with open(raw_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        new_features = []
        for feat in data.get("features", []):
            geom = make_valid(shape(feat["geometry"]))
            clipped = extract_polygonal(geom.intersection(land_mask))
            if clipped is None:
                continue

            # Simplificação mínima apenas para manter fluidez sem perder ilhas
            clipped = clipped.simplify(0.015, preserve_topology=True)
            geom_dict = mapping(clipped)
            geom_dict["coordinates"] = round_coords(geom_dict["coordinates"], 4)

            new_features.append({
                "type": "Feature",
                "properties": feat.get("properties", {}),
                "geometry": geom_dict,
            })

        out_path = ERAS_DIR / raw_file.name
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"type": "FeatureCollection", "features": new_features}, f, ensure_ascii=False)

        print(f"OK: {out_path.name} ({len(new_features)} territórios recortados)")

    print("Concluído! Recarregue o navegador com Ctrl + F5.")


if __name__ == "__main__":
    main()