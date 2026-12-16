import { CONFIG } from "./config.js";
import { i18n } from "./i18n.js";

export class DataRegistry {
  constructor() {
    this.cities = [];
    this.campaigns = [];
    this.tradeRoutes = [];
    this.territoriesIndex = [];
    this.eraCache = new Map(); // eraId -> FeatureCollection
    this.customEntities = [];
  }

  async loadCoreData() {
    const endpoints = [
      { key: "cities",           url: "./data/cities.json" },
      { key: "campaigns",        url: "./data/campaigns.json" },
      { key: "tradeRoutes",      url: "./data/trade_routes.json" },
      { key: "territoriesIndex", url: "./data/territories_index.json" }
    ];

    const results = await Promise.allSettled(
      endpoints.map(async ({ key, url }) => {
        const res = await fetch(url);
        if (!res.ok) throw new Error(`HTTP ${res.status} ao carregar ${url}`);
        const json = await res.json();
        return { key, data: Array.isArray(json) ? json : (json.items || []) };
      })
    );

    results.forEach((result, idx) => {
      const { key, url } = endpoints[idx];
      if (result.status === "fulfilled") {
        this[key] = result.value.data;
      } else {
        console.warn(`[DataRegistry] Falha em ${url}. Usando lista vazia.`, result.reason);
        this[key] = [];
      }
    });
  }

  resolveEraEntry(year) {
    return (
      CONFIG.ERA_GEOJSON_INDEX.find(e => year >= e.anoInicio && year <= e.anoFim) ||
      CONFIG.ERA_GEOJSON_INDEX[0]
    );
  }

  async loadEraTerritories(year) {
    const entry = this.resolveEraEntry(year);
    if (!entry) return { entry: null, data: { type: "FeatureCollection", features: [] } };

    const data = await this.#fetchEraFile(entry);
    this.#preloadAdjacentEras(entry.id);
    return { entry, data };
  }

  async #fetchEraFile(entry) {
    if (this.eraCache.has(entry.id)) {
      return this.eraCache.get(entry.id);
    }

    try {
      const res = await fetch(`./${entry.file}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const geojson = await res.json();
      this.eraCache.set(entry.id, geojson);
      return geojson;
    } catch (err) {
      console.warn(`[DataRegistry] GeoJSON ausente para ${entry.id} (${entry.file}).`, err);
      const empty = { type: "FeatureCollection", features: [] };
      this.eraCache.set(entry.id, empty);
      return empty;
    }
  }

  #preloadAdjacentEras(currentEraId) {
    const list = CONFIG.ERA_GEOJSON_INDEX;
    const idx = list.findIndex(e => e.id === currentEraId);
    if (idx === -1) return;

    [list[idx - 1], list[idx + 1]].forEach(neighbor => {
      if (neighbor && !this.eraCache.has(neighbor.id)) {
        this.#fetchEraFile(neighbor);
      }
    });
  }

  isActiveInYear(item, year) {
    const start = item.anoInicio ?? -99999;
    const end = item.anoFim ?? 99999;
    return year >= start && year <= end;
  }

  #isPointTypeVisible(tipo, filters) {
    if (tipo === "cidade") return filters.showCities !== false;
    if (tipo === "sitio") return filters.showSites !== false;
    if (tipo === "batalha") return filters.showBattles !== false;
    if (tipo === "monumento") return filters.showMonuments !== false;
    return filters.showCities !== false;
  }

  async getActiveSnapshot(year, filters) {
    let eraEntry = this.resolveEraEntry(year);
    let eraGeo = { type: "FeatureCollection", features: [] };

    if (filters.showTerritories) {
      const loaded = await this.loadEraTerritories(year);
      eraEntry = loaded.entry;
      eraGeo = loaded.data;
    }

    const territories = {
      type: "FeatureCollection",
      features: filters.showTerritories
        ? (eraGeo.features || []).filter(f => this.isActiveInYear(f.properties || {}, year))
        : []
    };

    const pointTypes = new Set(["cidade", "batalha", "sitio", "monumento"]);
    const allPoints = [
      ...this.cities,
      ...this.customEntities.filter(e => pointTypes.has(e.tipo))
    ];

    const allCampaigns = [
      ...this.campaigns,
      ...this.customEntities.filter(e => e.tipo === "campanha_militar")
    ];

    const allTrade = [
      ...this.tradeRoutes,
      ...this.customEntities.filter(e => e.tipo === "rota_comercial")
    ];

    const activeCities = allPoints.filter(
      p => this.#isPointTypeVisible(p.tipo, filters) && this.isActiveInYear(p, year)
    );

    const activeCampaigns = filters.showCampaigns
      ? allCampaigns.filter(c => this.isActiveInYear(c, year))
      : [];

    const activeTrade = filters.showTrade
      ? allTrade.filter(r => {
          if (!this.isActiveInYear(r, year)) return false;
          if (!filters.tradeResources || filters.tradeResources.length === 0) return false;
          return filters.tradeResources.includes(r.recurso);
        })
      : [];

    return {
      year,
      eraId: filters.showTerritories ? (eraEntry?.id || null) : "hidden",
      territories,
      cities: activeCities,
      campaigns: activeCampaigns,
      tradeRoutes: activeTrade
    };
  }

  #normalizeText(str) {
    return (str || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();
  }

  search(query) {
    const q = this.#normalizeText((query || "").trim());
    if (q.length < 2) return [];

    const pool = [
      ...this.territoriesIndex,
      ...this.cities,
      ...this.campaigns,
      ...this.tradeRoutes,
      ...this.customEntities
    ];

    const scored = [];
    for (const item of pool) {
      const activeNameNorm = this.#normalizeText(i18n.getName(item));
      const altNameNorm = this.#normalizeText(i18n.isEnglish() ? item.nome : item.nomeEn);
      const haystack = this.#normalizeText(
        [
          item.nome,
          item.nomeEn,
          item.nomeAtual,
          item.nomeAtualEn,
          item.resumoLocal,
          item.resumoLocalEn,
          item.protagonistas,
          item.protagonistasEn,
          item.recurso,
          item.recurso ? i18n.getTradeResourceLabel(item.recurso) : ""
        ]
          .filter(Boolean)
          .join(" ")
      );

      if (!haystack.includes(q)) continue;

      let score = 1;
      if (activeNameNorm === q) score = 100;
      else if (altNameNorm === q) score = 92;
      else if (activeNameNorm.startsWith(q)) score = 60;
      else if (altNameNorm && altNameNorm.startsWith(q)) score = 55;
      else if (activeNameNorm.includes(q)) score = 30;
      else if (altNameNorm && altNameNorm.includes(q)) score = 26;

      if (item.tipo === "territorio") score += 4;
      if (item.importancia === 1) score += 5;

      scored.push({ item, score });
    }

    scored.sort(
      (a, b) =>
        b.score - a.score ||
        i18n.getName(a.item).localeCompare(i18n.getName(b.item))
    );
    return scored.slice(0, 16).map(s => s.item);
  }

  registerCustomEntity(entity) {
    if (!entity || !entity.nome || !entity.tipo) {
      throw new Error("Entidade inválida: informe ao menos 'nome' e 'tipo'.");
    }
    const normalized = {
      id: entity.id || `custom_${Date.now()}`,
      importancia: entity.importancia ?? 1,
      anoInicio: entity.anoInicio ?? -1200,
      anoFim: entity.anoFim ?? 1922,
      ...entity
    };
    this.customEntities.push(normalized);
    return normalized;
  }

  exportDataset() {
    return JSON.stringify(
      {
        exportedAt: new Date().toISOString(),
        cities: this.cities,
        campaigns: this.campaigns,
        tradeRoutes: this.tradeRoutes,
        customEntities: this.customEntities
      },
      null,
      2
    );
  }
}
