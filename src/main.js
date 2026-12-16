import { CONFIG } from "./config.js";
import { DataRegistry } from "./dataRegistry.js";
import { WikiService } from "./wikiService.js";
import { SourceService } from "./sourceService.js";
import { TimelineEngine } from "./timelineEngine.js";
import { MapEngine } from "./mapEngine.js";
import { UIController } from "./uiController.js";

const appState = {
  year: CONFIG.INITIAL_YEAR,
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
  const timeline = new TimelineEngine(CONFIG.INITIAL_YEAR);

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
}

document.addEventListener("DOMContentLoaded", () => {
  bootstrap().catch(err => {
    console.error("[Atlas Mediterrâneo] Erro crítico na inicialização:", err);
  });
});
