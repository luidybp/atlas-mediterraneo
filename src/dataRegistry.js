import { CONFIG } from "./config.js";

export class DataRegistry {
  constructor() {
    this.cities = [];
    this.campaigns = [];
    this.tradeRoutes = [];
    this.eraCache = new Map(); // eraId -> FeatureCollection
    this.customEntities = [];
  }

  async loadCoreData() {
    const endpoints = [
      { key: "cities",      url: "./data/cities.json" },
      { key: "campaigns",   url: "./data/campaigns.json" },
      { key: "tradeRoutes", url: "./data/trade_routes.json" }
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
    if (!entry) return { type: "FeatureCollection", features: [] };

    const data = await this.#fetchEraFile(entry);
    this.#preloadAdjacentEras(entry.id);
    return data;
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

  async getActiveSnapshot(year, filters) {
    const eraGeo = filters.showTerritories
      ? await this.loadEraTerritories(year)
      : { type: "FeatureCollection", features: [] };

    const territories = {
      type: "FeatureCollection",
      features: (eraGeo.features || []).filter(f =>
        this.isActiveInYear(f.properties || {}, year)
      )
    };

    const allCities = [
      ...this.cities,
      ...this.customEntities.filter(e => e.tipo === "cidade" || e.tipo === "batalha" || e.tipo === "sitio")
    ];

    const allCampaigns = [
      ...this.campaigns,
      ...this.customEntities.filter(e => e.tipo === "campanha_militar")
    ];

    const allTrade = [
      ...this.tradeRoutes,
      ...this.customEntities.filter(e => e.tipo === "rota_comercial")
    ];

    const activeCities = filters.showCities
      ? allCities.filter(c => this.isActiveInYear(c, year))
      : [];

    const activeCampaigns = filters.showCampaigns
      ? allCampaigns.filter(c => this.isActiveInYear(c, year))
      : [];

    const activeTrade = filters.showTrade
      ? allTrade.filter(r => {
          if (!this.isActiveInYear(r, year)) return false;
          if (!filters.tradeResources || filters.tradeResources.length === 0) return true;
          return filters.tradeResources.includes(r.recurso);
        })
      : [];

    return {
      year,
      territories,
      cities: activeCities,
      campaigns: activeCampaigns,
      tradeRoutes: activeTrade
    };
  }

  search(query) {
    const q = (query || "").trim().toLowerCase();
    if (q.length < 2) return [];

    const pool = [
      ...this.cities,
      ...this.campaigns,
      ...this.tradeRoutes,
      ...this.customEntities
    ];

    // Inclui também territórios já carregados no cache
    for (const geo of this.eraCache.values()) {
      for (const f of geo.features || []) {
        if (f.properties?.nome) {
          pool.push({
            ...f.properties,
            tipo: "territorio",
            coordenadas: f.properties.centro || null
          });
        }
      }
    }

    return pool
      .filter(item => {
        const haystack = [item.nome, item.nomeAtual, item.resumoLocal, item.recurso]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        return haystack.includes(q);
      })
      .slice(0, 12);
  }

  registerCustomEntity(entity) {
    if (!entity || !entity.nome || !entity.tipo) {
      throw new Error("Entidade inválida: informe ao menos 'nome' e 'tipo'.");
    }
    const normalized = {
      id: entity.id || `custom_${Date.now()}`,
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