import { CONFIG } from "./config.js";

export class WikiService {
  constructor() {
    this.memoryCache = new Map();
  }

  async fetchSummary(entity) {
    const slugPt = entity.wikiSlug;
    const slugEn = entity.wikiSlugEn || entity.wikiSlug;

    if (!slugPt && !slugEn) {
      return this.#buildLocalFallback(entity);
    }

    const cacheKey = slugPt || slugEn;
    const cached = this.#readCache(cacheKey);
    if (cached) return cached;

    // 1. Tentativa principal em PT-BR
    if (slugPt) {
      const ptData = await this.#queryEndpoint(CONFIG.WIKI.ptEndpoint, slugPt, "pt");
      if (ptData) {
        this.#writeCache(cacheKey, ptData);
        return ptData;
      }
    }

    // 2. Fallback automático em EN
    if (slugEn) {
      const enData = await this.#queryEndpoint(CONFIG.WIKI.enEndpoint, slugEn, "en");
      if (enData) {
        this.#writeCache(cacheKey, enData);
        return enData;
      }
    }

    // 3. Fallback offline usando dados locais
    return this.#buildLocalFallback(entity);
  }

  async #queryEndpoint(baseUrl, slug, lang) {
    try {
      const encoded = encodeURIComponent(slug.trim().replace(/\s+/g, "_"));
      const response = await fetch(`${baseUrl}${encoded}`, {
        headers: { Accept: "application/json" }
      });

      if (!response.ok) return null;
      const data = await response.json();
      if (data.type === "disambiguation" || !data.extract) return null;

      return {
        title: data.title,
        extract: data.extract,
        thumbnail: data.thumbnail?.source || null,
        url: data.content_urls?.desktop?.page || null,
        lang,
        source: "wikipedia"
      };
    } catch {
      return null;
    }
  }

  #buildLocalFallback(entity) {
    return {
      title: entity.nome || "Registro Histórico",
      extract:
        entity.resumoLocal ||
        "Resumo indisponível na Wikipédia no momento. Adicione um campo 'resumoLocal' ou verifique o 'wikiSlug' no arquivo JSON.",
      thumbnail: null,
      url: entity.wikiSlug
        ? `https://pt.wikipedia.org/wiki/${encodeURIComponent(entity.wikiSlug)}`
        : null,
      lang: "local",
      source: "local"
    };
  }

  #readCache(key) {
    if (this.memoryCache.has(key)) return this.memoryCache.get(key);
    try {
      const raw = localStorage.getItem(`${CONFIG.WIKI.cachePrefix}${key}`);
      if (!raw) return null;
      const parsed = JSON.parse(raw);
      this.memoryCache.set(key, parsed);
      return parsed;
    } catch {
      return null;
    }
  }

  #writeCache(key, value) {
    this.memoryCache.set(key, value);
    try {
      localStorage.setItem(`${CONFIG.WIKI.cachePrefix}${key}`, JSON.stringify(value));
    } catch {
      // Ignora erro de cota cheia no localStorage
    }
  }
}