import { CONFIG } from "./config.js";
import { i18n } from "./i18n.js";

export class WikiService {
  constructor() {
    this.memoryCache = new Map();
  }

  async fetchSummary(entity, preferredLang = i18n.getLanguage()) {
    const slugPt = entity.wikiSlug;
    const slugEn = entity.wikiSlugEn || entity.wikiSlug;

    if (!slugPt && !slugEn) {
      return this.#buildLocalFallback(entity, preferredLang);
    }

    const primarySlug = preferredLang === "en" ? (slugEn || slugPt) : (slugPt || slugEn);
    const cacheKey = `${preferredLang}_${primarySlug}`;
    const cached = this.#readCache(cacheKey);
    if (cached) return cached;

    const attempts =
      preferredLang === "en"
        ? [
            { endpoint: CONFIG.WIKI.enEndpoint, slug: slugEn, lang: "en" },
            { endpoint: CONFIG.WIKI.ptEndpoint, slug: slugPt, lang: "pt" }
          ]
        : [
            { endpoint: CONFIG.WIKI.ptEndpoint, slug: slugPt, lang: "pt" },
            { endpoint: CONFIG.WIKI.enEndpoint, slug: slugEn, lang: "en" }
          ];

    for (const attempt of attempts) {
      if (!attempt.slug) continue;
      const data = await this.#queryEndpoint(attempt.endpoint, attempt.slug, attempt.lang);
      if (data) {
        this.#writeCache(cacheKey, data);
        return data;
      }
    }

    return this.#buildLocalFallback(entity, preferredLang);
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

  #buildLocalFallback(entity, preferredLang) {
    const isEn = preferredLang === "en";
    const slug = isEn ? (entity.wikiSlugEn || entity.wikiSlug) : (entity.wikiSlug || entity.wikiSlugEn);
    const domain = isEn ? "en.wikipedia.org" : "pt.wikipedia.org";

    return {
      title: i18n.getName(entity) || i18n.t("untitled"),
      extract: i18n.getLocalSummary(entity) || i18n.t("wikiLocalFallback"),
      thumbnail: null,
      url: slug ? `https://${domain}/wiki/${encodeURIComponent(slug)}` : null,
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
