import { CONFIG } from "./config.js";

const pendingEraFetches = new Map();
const featureBboxCache = new WeakMap();

/**
 * Extracts a representative [lon, lat] point from any Atlas entity
 * (city/site/battle/monument point, territory center, or midpoint of a route/campaign).
 */
export function extractEntityPoint(entity) {
  if (!entity) return null;

  if (Array.isArray(entity.coordenadas) && entity.coordenadas.length > 0) {
    const raw = Array.isArray(entity.coordenadas[0])
      ? entity.coordenadas[Math.floor(entity.coordenadas.length / 2)]
      : entity.coordenadas;
    if (
      Array.isArray(raw) &&
      raw.length >= 2 &&
      Number.isFinite(Number(raw[0])) &&
      Number.isFinite(Number(raw[1]))
    ) {
      return [Number(raw[0]), Number(raw[1])];
    }
  }

  if (
    Array.isArray(entity.centro) &&
    entity.centro.length >= 2 &&
    Number.isFinite(Number(entity.centro[0])) &&
    Number.isFinite(Number(entity.centro[1]))
  ) {
    return [Number(entity.centro[0]), Number(entity.centro[1])];
  }

  return null;
}

function getCanonicalEraYear(eraEntry) {
  const match = String(eraEntry?.file || "").match(/(-?\d+)\.geojson$/);
  if (match) {
    const parsed = Number(match[1]);
    if (Number.isFinite(parsed)) {
      return Math.max(eraEntry.anoInicio, Math.min(eraEntry.anoFim, parsed));
    }
  }
  return Math.round((eraEntry.anoInicio + eraEntry.anoFim) / 2);
}

function computeFeatureBbox(feature) {
  if (featureBboxCache.has(feature)) {
    return featureBboxCache.get(feature);
  }

  const geom = feature?.geometry;
  if (!geom || !geom.coordinates) {
    featureBboxCache.set(feature, null);
    return null;
  }

  let minLon = Infinity;
  let maxLon = -Infinity;
  let minLat = Infinity;
  let maxLat = -Infinity;

  const visitRing = ring => {
    for (let i = 0; i < ring.length; i++) {
      const pt = ring[i];
      const lon = pt[0];
      const lat = pt[1];
      if (lon < minLon) minLon = lon;
      if (lon > maxLon) maxLon = lon;
      if (lat < minLat) minLat = lat;
      if (lat > maxLat) maxLat = lat;
    }
  };

  if (geom.type === "Polygon") {
    if (geom.coordinates[0]) visitRing(geom.coordinates[0]);
  } else if (geom.type === "MultiPolygon") {
    for (let p = 0; p < geom.coordinates.length; p++) {
      if (geom.coordinates[p]?.[0]) visitRing(geom.coordinates[p][0]);
    }
  } else {
    featureBboxCache.set(feature, null);
    return null;
  }

  const bbox = minLon <= maxLon ? [minLon, minLat, maxLon, maxLat] : null;
  featureBboxCache.set(feature, bbox);
  return bbox;
}

function pointInRing(lon, lat, ring) {
  if (!ring || ring.length < 3) return false;
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const xi = ring[i][0];
    const yi = ring[i][1];
    const xj = ring[j][0];
    const yj = ring[j][1];

    const intersects =
      yi > lat !== yj > lat &&
      lon < ((xj - xi) * (lat - yi)) / (yj - yi) + xi;
    if (intersects) inside = !inside;
  }
  return inside;
}

function pointInPolygonCoords(lon, lat, polygonCoords) {
  if (!polygonCoords || polygonCoords.length === 0) return false;
  if (!pointInRing(lon, lat, polygonCoords[0])) return false;
  // Exclude holes
  for (let h = 1; h < polygonCoords.length; h++) {
    if (pointInRing(lon, lat, polygonCoords[h])) return false;
  }
  return true;
}

function pointInFeature(lon, lat, feature) {
  const bbox = computeFeatureBbox(feature);
  if (!bbox) return false;
  if (lon < bbox[0] || lon > bbox[2] || lat < bbox[1] || lat > bbox[3]) {
    return false;
  }

  const geom = feature.geometry;
  if (geom.type === "Polygon") {
    return pointInPolygonCoords(lon, lat, geom.coordinates);
  }
  if (geom.type === "MultiPolygon") {
    for (let i = 0; i < geom.coordinates.length; i++) {
      if (pointInPolygonCoords(lon, lat, geom.coordinates[i])) return true;
    }
  }
  return false;
}

function findRulerAtPoint(features, lon, lat) {
  if (!Array.isArray(features) || features.length === 0) return null;

  const findExact = (x, y) => {
    let best = null;
    let bestArea = Infinity;
    for (let i = 0; i < features.length; i++) {
      const f = features[i];
      if (!pointInFeature(x, y, f)) continue;
      const area = Number(f.properties?.area);
      const effectiveArea = Number.isFinite(area) && area > 0 ? area : 1e9;
      if (effectiveArea < bestArea) {
        bestArea = effectiveArea;
        best = f;
      }
    }
    return best;
  };

  const direct = findExact(lon, lat);
  if (direct) return direct;

  // Small coastal tolerance (~9 km) so port cities on simplified coastlines still match
  const offsets = [
    [0.08, 0],
    [-0.08, 0],
    [0, 0.08],
    [0, -0.08]
  ];
  for (const [dx, dy] of offsets) {
    const nearby = findExact(lon + dx, lat + dy);
    if (nearby) return nearby;
  }

  return null;
}

async function loadEraGeoJson(eraEntry, registry) {
  if (registry?.eraCache?.has(eraEntry.id)) {
    return registry.eraCache.get(eraEntry.id);
  }

  if (pendingEraFetches.has(eraEntry.id)) {
    return pendingEraFetches.get(eraEntry.id);
  }

  const promise = fetch(`./${eraEntry.file}`)
    .then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    })
    .then(geojson => {
      registry?.eraCache?.set(eraEntry.id, geojson);
      return geojson;
    })
    .catch(() => {
      const empty = { type: "FeatureCollection", features: [] };
      registry?.eraCache?.set(eraEntry.id, empty);
      return empty;
    })
    .finally(() => {
      pendingEraFetches.delete(eraEntry.id);
    });

  pendingEraFetches.set(eraEntry.id, promise);
  return promise;
}

function normalizeRulerKey(props) {
  return String(props?.nome || props?.nomeEn || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLowerCase();
}

/**
 * Computes the chronological sequence of empires/peoples controlling `[lon, lat]`
 * across all eras in `CONFIG.ERA_GEOJSON_INDEX`, collapsing consecutive identical rulers.
 *
 * @param {[number, number]} point - [lon, lat]
 * @param {object} registry - DataRegistry instance (shares `eraCache`)
 * @returns {Promise<Array<{
 *   eraId: string,
 *   nome: string,
 *   nomeEn: string,
 *   cor: string,
 *   anoInicio: number,
 *   anoFim: number,
 *   firstYear: number,
 *   lastYear: number,
 *   jumpYear: number,
 *   eraCount: number
 * }>>}
 */
export async function computePlaceHistory(point, registry) {
  if (!Array.isArray(point) || point.length < 2) return [];
  const [lon, lat] = point;
  if (!Number.isFinite(lon) || !Number.isFinite(lat)) return [];

  const eras = CONFIG.ERA_GEOJSON_INDEX || [];
  const geoList = await Promise.all(eras.map(era => loadEraGeoJson(era, registry)));

  const spans = [];

  for (let i = 0; i < eras.length; i++) {
    const era = eras[i];
    const geo = geoList[i];
    const match = findRulerAtPoint(geo?.features, lon, lat);
    if (!match) continue;

    const props = match.properties || {};
    const rulerKey = normalizeRulerKey(props);
    if (!rulerKey) continue;

    const canonicalYear = getCanonicalEraYear(era);
    const prev = spans[spans.length - 1];

    if (prev && prev._key === rulerKey) {
      prev.anoFim = era.anoFim;
      prev.lastYear = canonicalYear;
      prev.eraCount += 1;
    } else {
      spans.push({
        _key: rulerKey,
        eraId: era.id,
        nome: props.nome || props.nomeEn || "",
        nomeEn: props.nomeEn || props.nome || "",
        cor: props.cor || CONFIG.COLORS.territoryDefault,
        anoInicio: era.anoInicio,
        anoFim: era.anoFim,
        firstYear: canonicalYear,
        lastYear: canonicalYear,
        jumpYear: canonicalYear,
        eraCount: 1
      });
    }
  }

  return spans.map(({ _key, ...rest }) => rest);
}
