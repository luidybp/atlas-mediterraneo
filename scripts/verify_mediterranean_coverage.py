"""Validação automatizada da curadoria cartográfica nas 33 eras do Atlas Mediterrâneo."""

import glob
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ERAS_DIR = ROOT_DIR / "data" / "eras"
INDEX_PATH = ROOT_DIR / "data" / "territories_index.json"


def pip_ring(lon, lat, ring):
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def pip_geom(lon, lat, geom):
    t, c = geom["type"], geom["coordinates"]
    if t == "Polygon":
        return pip_ring(lon, lat, c[0]) and not any(pip_ring(lon, lat, h) for h in c[1:])
    if t == "MultiPolygon":
        return any(
            pip_ring(lon, lat, p[0]) and not any(pip_ring(lon, lat, h) for h in p[1:])
            for p in c
        )
    return False


PROBES = [
    ("Portugal", -8.5, 39.5), ("Espanha_Centro", -3.7, 40.4), ("Espanha_Sul", -4.8, 37.5),
    ("Baleares", 3.0, 39.6), ("Franca_Sul", 5.0, 43.8), ("Corsega", 9.1, 42.1),
    ("Sardenha", 9.0, 40.0), ("Italia_Norte", 10.5, 45.0), ("Italia_Roma", 12.6, 41.8),
    ("Sicilia", 14.1, 37.5), ("Balcas_Adriatico", 17.5, 43.5), ("Grecia", 22.5, 38.5),
    ("Creta", 25.0, 35.2), ("Chipre", 33.2, 35.0), ("Anatolia_Oeste", 28.5, 38.8),
    ("Anatolia_Centro", 33.5, 39.0), ("Levante_Norte", 36.2, 35.5), ("Levante_Sul", 35.2, 31.8),
    ("Egito_Delta", 31.2, 30.2), ("Libia_Cirene", 21.5, 32.6), ("Libia_Tripoli", 13.2, 32.5),
    ("Tunisia", 10.0, 36.0), ("Argelia", 3.0, 36.2), ("Marrocos", -6.0, 34.0),
]


def main():
    era_files = sorted(ERAS_DIR.glob("*.geojson"), key=lambda p: int(p.stem))
    assert len(era_files) == 33, f"Esperado 33 eras, encontrado {len(era_files)}"

    total_gaps = 0
    total_feats = 0
    anachronisms = []
    fallbacks = []

    for ef in era_files:
        yr = int(ef.stem)
        feats = json.loads(ef.read_text(encoding="utf-8"))["features"]
        total_feats += len(feats)

        for f in feats:
            p = f["properties"]
            assert p.get("nome") and p.get("nomeEn") and p.get("resumoLocal") and p.get("resumoLocalEn"), (
                f"Campo bilíngue ausente em {ef.name}: {p}"
            )
            if p["nome"] == "Egito Antigo" and yr >= 1800:
                anachronisms.append((yr, p["nome"]))
            if p["nome"] == "Reino Ostrogodo (Itália)" and yr in (400, 600):
                anachronisms.append((yr, p["nome"]))
            if p["nome"] == "Terceira Dinastia de Ur (Suméria)" and yr == -3000:
                anachronisms.append((yr, p["nome"]))
            if "Entidade histórica registrada na base cartográfica" in p["resumoLocal"]:
                fallbacks.append((yr, p["nome"]))

        missing = [
            name for name, lon, lat in PROBES
            if not any(pip_geom(lon, lat, f["geometry"]) for f in feats)
        ]
        if missing:
            total_gaps += len(missing)
            print(f"GAP {yr:6d}: {missing}")

    idx = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    idx_fb = [x["nome"] for x in idx if "Entidade histórica registrada na base cartográfica" in x.get("resumoLocal", "")]

    print(f"Eras verificadas: {len(era_files)} | Total polígonos: {total_feats} | Índice único: {len(idx)}")
    print(f"Lacunas na matriz 24x33 (792 pontos): {total_gaps}")
    print(f"Anacronismos detectados: {len(anachronisms)} {anachronisms}")
    print(f"Fallbacks genéricos restantes: eras={len(fallbacks)}, índice={len(idx_fb)}")

    assert total_gaps == 0, f"Ainda existem {total_gaps} lacunas!"
    assert len(anachronisms) == 0, f"Anacronismos restantes: {anachronisms}"
    assert len(fallbacks) == 0 and len(idx_fb) == 0, f"Fallbacks restantes: {idx_fb}"
    print("VERIFY_MEDITERRANEAN_100_PERCENT_OK")


if __name__ == "__main__":
    main()
