import { CONFIG } from "./config.js";
import { DataRegistry } from "./dataRegistry.js";
import { WikiService } from "./wikiService.js";
import { SourceService } from "./sourceService.js";
import { TimelineEngine } from "./timelineEngine.js";
import { MapEngine } from "./mapEngine.js";
import { UIController } from "./uiController.js";
import { renderConsentBanner } from "./consentManager.js";

function resolveInitialParams() {
  const result = {
    year: CONFIG.INITIAL_YEAR,
    lat: null,
    lng: null,
    zoom: null,
    entity: null
  };

  try {
    const params = new URLSearchParams(window.location.search);

    const rawYear = params.get("year");
    if (rawYear !== null && rawYear !== "") {
      const parsedYear = Number(rawYear);
      if (Number.isFinite(parsedYear)) {
        result.year = Math.round(Math.max(-7000, Math.min(1922, parsedYear)));
      }
    }

    const rawLat = params.get("lat");
    const rawLng = params.get("lng");
    if (rawLat !== null && rawLat !== "" && rawLng !== null && rawLng !== "") {
      const parsedLat = Number(rawLat);
      const parsedLng = Number(rawLng);
      if (
        Number.isFinite(parsedLat) &&
        Number.isFinite(parsedLng) &&
        parsedLat >= -90 &&
        parsedLat <= 90 &&
        parsedLng >= -180 &&
        parsedLng <= 180
      ) {
        result.lat = parsedLat;
        result.lng = parsedLng;
      }
    }

    const rawZoom = params.get("zoom");
    if (rawZoom !== null && rawZoom !== "") {
      const parsedZoom = Number(rawZoom);
      if (Number.isFinite(parsedZoom)) {
        result.zoom = Math.max(3, Math.min(CONFIG.MAP.maxZoom, Math.round(parsedZoom)));
      }
    }

    const rawEntity = (params.get("entity") || "").trim();
    if (rawEntity) {
      result.entity = rawEntity;
    }
  } catch {
    // ignore malformed URL parameters
  }

  return result;
}

function normalizeLookup(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .trim()
    .toLowerCase();
}

function findDeepLinkEntity(registry, rawEntity, currentTerritoriesGeo) {
  if (!rawEntity) return null;
  const targetNorm = normalizeLookup(rawEntity);
  if (!targetNorm) return null;

  const currentTerritories = (currentTerritoriesGeo?.features || []).map(f => ({
    ...(f.properties || {}),
    tipo: "territorio"
  }));

  const pool = [
    ...registry.cities,
    ...registry.campaigns,
    ...registry.tradeRoutes,
    ...currentTerritories,
    ...registry.territoriesIndex,
    ...registry.customEntities
  ];

  // 1. Exact ID match
  const byId = pool.find(item => item.id && normalizeLookup(item.id) === targetNorm);
  if (byId) return byId;

  // 2. Exact name match (PT or EN)
  const byName = pool.find(
    item =>
      normalizeLookup(item.nome) === targetNorm ||
      normalizeLookup(item.nomeEn) === targetNorm
  );
  if (byName) return byName;

  // 3. Fallback to registry search
  const searchHits = registry.search(rawEntity);
  return searchHits[0] || null;
}

const initialParams = resolveInitialParams();
const initialYear = initialParams.year;

const appState = {
  year: initialYear,
  filters: {
    showTerritories: true,
    showCities: true,
    showSites: true,
    showBattles: true,
    showMonuments: true,
    showCampaigns: true,
    showTrade: true,
    showModernOverlay: CONFIG.MODERN_OVERLAY.defaultEnabled,
    modernOverlayOpacity: CONFIG.MODERN_OVERLAY.defaultOpacity,
    tradeResources: ["graos", "metais", "especiarias", "vinho_azeite", "luxo"]
  }
};

async function bootstrap() {
  const registry = new DataRegistry();
  const wiki = new WikiService();
  const sources = new SourceService();
  const timeline = new TimelineEngine(initialYear);

  let ui = null;
  let renderSeq = 0;

  const mapEngine = new MapEngine("map", entity => {
    ui?.showEntityDetails(entity);
  });

  const refreshMap = async () => {
    const seq = ++renderSeq;
    const snapshot = await registry.getActiveSnapshot(appState.year, appState.filters);
    if (seq !== renderSeq) return; // Descarta respostas antigas durante Play/arraste rápido
    mapEngine.render(snapshot);
    ui?.updateActiveCounts(snapshot);
  };

  ui = new UIController({
    timeline,
    registry,
    wiki,
    sources,
    mapEngine,
    state: appState,
    onStateChange: refreshMap
  });

  // Inicializa mapa, overlay de territórios atuais e interface
  mapEngine.init();
  if (initialParams.lat !== null && initialParams.lng !== null && mapEngine.map) {
    const targetZoom = initialParams.zoom ?? mapEngine.map.getZoom();
    mapEngine.map.setView([initialParams.lat, initialParams.lng], targetZoom, { animate: false });
  } else if (initialParams.zoom !== null && mapEngine.map) {
    mapEngine.map.setZoom(initialParams.zoom, { animate: false });
  }
  mapEngine.setModernOverlayOpacity(appState.filters.modernOverlayOpacity);
  mapEngine.toggleModernOverlay(appState.filters.showModernOverlay);
  ui.init();
  ui.updateTimelineDisplay(timeline.getPayload());

  // Sincroniza linha do tempo com UI e mapa
  timeline.onChange(payload => {
    appState.year = payload.year;
    ui.updateTimelineDisplay(payload);
    refreshMap();
  });

  // Carrega JSONs base + índice global de territórios + biblioteca em domínio público
  await Promise.all([registry.loadCoreData(), sources.loadBooks()]);

  ui.updateTimelineDisplay(timeline.getPayload());

  await refreshMap();

  if (initialParams.entity) {
    const deepEntity = findDeepLinkEntity(
      registry,
      initialParams.entity,
      mapEngine.lastTerritoriesGeo
    );
    if (deepEntity) {
      if (initialParams.lat === null && initialParams.lng === null) {
        const coords = deepEntity.coordenadas || deepEntity.centro;
        if (coords) {
          const fallbackZoom = initialParams.zoom ?? (deepEntity.tipo === "territorio" ? 5 : 7);
          mapEngine.focusOn(coords, fallbackZoom);
        }
      }
      ui.showEntityDetails(deepEntity);
    }
  }

  renderConsentBanner();
}

document.addEventListener("DOMContentLoaded", () => {
  bootstrap().catch(err => {
    console.error("[Atlas Mediterrâneo] Erro crítico na inicialização:", err);
  });
});
