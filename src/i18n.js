const STORAGE_KEY = "atlas_mediterraneo_lang";

export const UI_STRINGS = {
  pt: {
    htmlLang: "pt-BR",
    pageTitle: "Atlas Histórico Interativo do Mediterrâneo (7000 a.C. – 1922 d.C.)",
    metaDescription:
      "Explore 9.000 anos de história do Mar Mediterrâneo em 33 eras cartográficas interativas: impérios, cidades, batalhas, monumentos, campanhas militares e rotas comerciais.",
    mapAriaLabel: "Mapa histórico do Mar Mediterrâneo",
    brandTitle: "Atlas Mediterrâneo",
    brandSubtitle: "7000 a.C. — 1922 d.C. · 33 Eras · Fontes Clássicas & Wikipédia",
    openLibraryBtn: "Fontes",
    openLibraryAria: "Abrir biblioteca de livros e fontes históricas em domínio público",
    openLibraryTitle: "Biblioteca de Fontes (Domínio Público)",
    navGuidesBtn: "Guias",
    navGuidesTitle: "Ler guias históricos das eras do Mediterrâneo",
    navSectionKicker: "Projeto & Legal",
    navGuides: "Guias das Eras",
    navAbout: "Sobre & Fontes",
    navPrivacy: "Privacidade",
    navTerms: "Termos & Contato",
    adLabel: "Publicidade",
    langSwitchAria: "Alternar idioma entre Português e Inglês",
    toggleLayersAria: "Abrir camadas e filtros",
    toggleLayersTitle: "Camadas e filtros",
    toggleSearchAria: "Buscar no atlas",
    toggleSearchTitle: "Buscar",
    closeSearchAria: "Fechar busca",
    searchPlaceholder:
      "Buscar império, cidade, monumento, batalha ou rota (ex: Portugal, Veneza, Al-Andalus, Lepanto)...",
    layersAria: "Camadas e filtros",
    layersHeading: "Camadas & Filtros",
    closeLayersAria: "Fechar camadas",
    kickerTerritories: "Territórios",
    layerTerritories: "Impérios & Reinos",
    kickerPoints: "Pontos Históricos",
    layerCities: "Cidades",
    layerSites: "Sítios",
    layerBattles: "Batalhas",
    layerMonuments: "Monumentos",
    kickerWarsTrade: "Guerras & Comércio",
    layerCampaigns: "Campanhas Militares",
    layerTrade: "Rotas Comerciais",
    resGrains: "Grãos",
    resMetals: "Metais",
    resSpices: "Especiarias",
    resWineOil: "Vinho/Azeite",
    resLuxury: "Luxo/Púrpura",
    kickerModern: "Referência Moderna",
    layerModern: "Territórios Atuais (sutil)",
    opacityLabel: "Opacidade:",
    modernOpacityAria: "Opacidade dos territórios atuais",
    kickerLegend: "Legenda Cartográfica",
    legendCity: "Cidade",
    legendSite: "Sítio Arq.",
    legendBattle: "Batalha",
    legendMonument: "Monumento",
    legendCampaign: "Campanha",
    legendTrade: "Rota",
    zoomHint: "Dica: aproxime o zoom para ver cidades secundárias e reinos menores.",
    inspectorHeading: "Inspetor Histórico",
    sheetHandleAria: "Expandir ou recolher painel",
    expandPanelAria: "Expandir painel",
    expandPanelTitle: "Expandir",
    collapsePanelAria: "Recolher painel",
    collapsePanelTitle: "Recolher",
    closePanelAria: "Fechar painel",
    readFullWiki: "Ler artigo completo na Wikipédia",
    wikiSectionKicker: "Resumo Enciclopédico (Wikipédia · CC BY-SA)",
    booksSectionHeading: "Fontes Literárias (Domínio Público)",
    booksViewAllBtn: "Ver acervo",
    bookCatPrimary: "Fonte Primária",
    bookCatClassic: "Historiografia Clássica",
    bookPublicDomainBadge: "Domínio Público",
    bookReadOn: provider => `Ler obra gratuita (${provider}) ↗`,
    bookViewOnMap: "Ver época no mapa",
    libraryModalHeading: "Biblioteca Histórica em Domínio Público",
    libraryLegalNotice:
      "Todas as obras listadas pertencem ao Domínio Público mundial (autores falecidos há mais de 80 anos e edições históricas anteriores a 1929), com acesso gratuito e livre de direitos autorais.",
    libraryFilterAll: "Todas as Obras",
    libraryFilterPrimary: "Fontes Primárias",
    libraryFilterClassic: "Historiografia Clássica",
    librarySearchPlaceholder: "Filtrar por autor, título, civilização ou tema (ex: Homero, Roma, Portugal)...",
    libraryCloseAria: "Fechar biblioteca de fontes",
    libraryCount: count => `${count} obra(s) em domínio público`,
    libraryEmpty: "Nenhuma obra encontrada para esse filtro.",
    playBtn: "Play",
    pauseBtn: "Pausar",
    speedLabel: "Velocidade",
    timelineAria: "Linha do tempo histórica",
    shareViewBtn: "Compartilhar",
    shareViewAria: "Copiar link desta cena do mapa",
    shareViewTitle: "Compartilhar link desta cena",
    shareToastCopied: "Link da cena copiado!",
    shareToastFallback: "Link atualizado na barra de endereço.",
    placeHistoryHeading: "História deste lugar",
    placeHistoryLoading: "Mapeando impérios ao longo de 33 eras...",
    placeHistoryJumpTitle: (eraLabel, rulerName) => `Ir para ${eraLabel} — ${rulerName}`,
    reportIssueBtn: "Sugerir correção histórica",
    reportIssueTitle: (name, year) => `[Correção Histórica] ${name} (${year})`,
    untitled: "Sem título",
    defaultRecord: "registro",
    factModernLocation: "Local atual:",
    factProtagonists: "Protagonistas:",
    factTrade: "Comércio:",
    loadingWiki: "Consultando artigo na Wikipédia...",
    wikiUnavailable:
      "Artigo completo da Wikipédia indisponível no momento (modo offline ou verbete não encontrado).",
    wikiLocalFallback:
      "Resumo indisponível na Wikipédia no momento.",
    wikiFallbackBadgeEn: " · (Wikipédia EN)",
    wikiFallbackBadgePt: " · (Wikipédia PT)",
    territoryDefaultTooltip: "Território",
    tradeDefaultLabel: "Comércio",
    tileAttributionBorders: "Fronteiras",
    activeCounts: ({ t, p, c, r }) =>
      `${t} territórios · ${p} pontos · ${c} guerras · ${r} rotas`,
    badges: {
      territorio: "Império",
      cidade: "Cidade",
      sitio: "Sítio",
      batalha: "Batalha",
      monumento: "Monumento",
      campanha_militar: "Guerra",
      rota_comercial: "Rota",
      default: "Item"
    },
    typeLabels: {
      territorio: "Império / Território",
      cidade: "Cidade Histórica",
      sitio: "Sítio Arqueológico",
      batalha: "Batalha Decisiva",
      monumento: "Monumento & Maravilha",
      campanha_militar: "Campanha Militar",
      rota_comercial: "Rota Comercial"
    },
    tradeResourceLabels: {
      graos: "Grãos",
      metais: "Metais",
      especiarias: "Especiarias & Seda",
      vinho_azeite: "Vinho & Azeite",
      luxo: "Luxo, Púrpura & Sal"
    }
  },

  en: {
    htmlLang: "en",
    pageTitle: "Interactive Historical Atlas of the Mediterranean (7000 BC – 1922 AD)",
    metaDescription:
      "Explore 9,000 years of Mediterranean history across 33 interactive cartographic eras: empires, cities, battles, monuments, military campaigns, and trade routes.",
    mapAriaLabel: "Historical map of the Mediterranean Sea",
    brandTitle: "Mediterranean Atlas",
    brandSubtitle: "7000 BC — 1922 AD · 33 Eras · Classical Sources & Wikipedia",
    openLibraryBtn: "Sources",
    openLibraryAria: "Open public-domain historical books and sources library",
    openLibraryTitle: "Sources Library (Public Domain)",
    navGuidesBtn: "Guides",
    navGuidesTitle: "Read historical guides to the Mediterranean eras",
    navSectionKicker: "Project & Legal",
    navGuides: "Era Guides",
    navAbout: "About & Sources",
    navPrivacy: "Privacy Policy",
    navTerms: "Terms & Contact",
    adLabel: "Advertisement",
    langSwitchAria: "Switch language between Portuguese and English",
    toggleLayersAria: "Open layers and filters",
    toggleLayersTitle: "Layers and filters",
    toggleSearchAria: "Search the atlas",
    toggleSearchTitle: "Search",
    closeSearchAria: "Close search",
    searchPlaceholder:
      "Search empire, city, monument, battle, or route (e.g., Rome, Venice, Al-Andalus, Lepanto)...",
    layersAria: "Layers and filters",
    layersHeading: "Layers & Filters",
    closeLayersAria: "Close layers",
    kickerTerritories: "Territories",
    layerTerritories: "Empires & Kingdoms",
    kickerPoints: "Historical Points",
    layerCities: "Cities",
    layerSites: "Sites",
    layerBattles: "Battles",
    layerMonuments: "Monuments",
    kickerWarsTrade: "Wars & Trade",
    layerCampaigns: "Military Campaigns",
    layerTrade: "Trade Routes",
    resGrains: "Grain",
    resMetals: "Metals",
    resSpices: "Spices",
    resWineOil: "Wine/Olive Oil",
    resLuxury: "Luxury/Purple",
    kickerModern: "Modern Reference",
    layerModern: "Modern Borders (subtle)",
    opacityLabel: "Opacity:",
    modernOpacityAria: "Modern borders opacity",
    kickerLegend: "Cartographic Legend",
    legendCity: "City",
    legendSite: "Arch. Site",
    legendBattle: "Battle",
    legendMonument: "Monument",
    legendCampaign: "Campaign",
    legendTrade: "Route",
    zoomHint: "Tip: zoom in to reveal secondary cities and smaller kingdoms.",
    inspectorHeading: "Historical Inspector",
    sheetHandleAria: "Expand or collapse panel",
    expandPanelAria: "Expand panel",
    expandPanelTitle: "Expand",
    collapsePanelAria: "Collapse panel",
    collapsePanelTitle: "Collapse",
    closePanelAria: "Close panel",
    readFullWiki: "Read full article on Wikipedia",
    wikiSectionKicker: "Encyclopedic Summary (Wikipedia · CC BY-SA)",
    booksSectionHeading: "Literary Sources (Public Domain)",
    booksViewAllBtn: "All sources",
    bookCatPrimary: "Primary Source",
    bookCatClassic: "Classic Historiography",
    bookPublicDomainBadge: "Public Domain",
    bookReadOn: provider => `Read free work (${provider}) ↗`,
    bookViewOnMap: "View era on map",
    libraryModalHeading: "Public Domain Historical Library",
    libraryLegalNotice:
      "All listed works belong to the worldwide Public Domain (authors deceased over 80 years ago and historical editions published before 1929), free to read and cite without copyright restrictions.",
    libraryFilterAll: "All Works",
    libraryFilterPrimary: "Primary Sources",
    libraryFilterClassic: "Classic Historiography",
    librarySearchPlaceholder: "Filter by author, title, civilization, or topic (e.g., Homer, Rome, Portugal)...",
    libraryCloseAria: "Close sources library",
    libraryCount: count => `${count} public-domain work(s)`,
    libraryEmpty: "No works matched your filter.",
    playBtn: "Play",
    pauseBtn: "Pause",
    speedLabel: "Speed",
    timelineAria: "Historical timeline",
    shareViewBtn: "Share",
    shareViewAria: "Copy link to this map scene",
    shareViewTitle: "Share link to this scene",
    shareToastCopied: "Scene link copied!",
    shareToastFallback: "Link updated in the address bar.",
    placeHistoryHeading: "History of this place",
    placeHistoryLoading: "Mapping empires across 33 eras...",
    placeHistoryJumpTitle: (eraLabel, rulerName) => `Jump to ${eraLabel} — ${rulerName}`,
    reportIssueBtn: "Suggest historical correction",
    reportIssueTitle: (name, year) => `[Historical Correction] ${name} (${year})`,
    untitled: "Untitled",
    defaultRecord: "record",
    factModernLocation: "Modern location:",
    factProtagonists: "Belligerents:",
    factTrade: "Commodity:",
    loadingWiki: "Fetching Wikipedia article...",
    wikiUnavailable:
      "Full Wikipedia article is currently unavailable (offline mode or entry not found).",
    wikiLocalFallback:
      "Wikipedia summary is currently unavailable.",
    wikiFallbackBadgeEn: " · (Wikipedia EN)",
    wikiFallbackBadgePt: " · (Wikipedia PT)",
    territoryDefaultTooltip: "Territory",
    tradeDefaultLabel: "Trade",
    tileAttributionBorders: "Borders",
    activeCounts: ({ t, p, c, r }) =>
      `${t} territories · ${p} points · ${c} wars · ${r} routes`,
    badges: {
      territorio: "Empire",
      cidade: "City",
      sitio: "Site",
      batalha: "Battle",
      monumento: "Monument",
      campanha_militar: "War",
      rota_comercial: "Route",
      default: "Item"
    },
    typeLabels: {
      territorio: "Empire / Territory",
      cidade: "Historical City",
      sitio: "Archaeological Site",
      batalha: "Decisive Battle",
      monumento: "Monument & Wonder",
      campanha_militar: "Military Campaign",
      rota_comercial: "Trade Route"
    },
    tradeResourceLabels: {
      graos: "Grain",
      metais: "Metals",
      especiarias: "Spices & Silk",
      vinho_azeite: "Wine & Olive Oil",
      luxo: "Luxury, Purple & Salt"
    }
  }
};

class I18nService {
  constructor() {
    this.lang = this.#detectInitialLanguage();
    this.listeners = new Set();
  }

  #detectInitialLanguage() {
    try {
      const params = new URLSearchParams(window.location.search);
      const urlLang = (params.get("lang") || "").toLowerCase();
      if (urlLang === "en" || urlLang.startsWith("en-")) return "en";
      if (urlLang === "pt" || urlLang.startsWith("pt-")) return "pt";
    } catch {
      // ignore
    }

    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved === "en" || saved === "pt") return saved;
    } catch {
      // ignore
    }

    const navLang = (navigator.language || navigator.userLanguage || "pt").toLowerCase();
    return navLang.startsWith("pt") ? "pt" : "en";
  }

  getLanguage() {
    return this.lang;
  }

  isEnglish() {
    return this.lang === "en";
  }

  setLanguage(nextLang) {
    const normalized = nextLang === "en" ? "en" : "pt";
    if (normalized === this.lang) return;
    this.lang = normalized;

    try {
      localStorage.setItem(STORAGE_KEY, normalized);
    } catch {
      // ignore storage quota errors
    }

    try {
      const url = new URL(window.location.href);
      if (url.searchParams.has("lang")) {
        url.searchParams.set("lang", normalized);
        window.history.replaceState({}, "", url.toString());
      }
    } catch {
      // ignore URL update errors
    }

    this.applyDocumentLanguage();
    this.listeners.forEach(fn => fn(this.lang));
  }

  onChange(callback) {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  t(key) {
    const dict = UI_STRINGS[this.lang] || UI_STRINGS.pt;
    return dict[key] ?? UI_STRINGS.pt[key] ?? key;
  }

  formatYear(year) {
    if (typeof year !== "number" || Number.isNaN(year)) return "—";
    const rounded = Math.round(year);
    if (this.lang === "en") {
      if (rounded < 0) return `${Math.abs(rounded)} BC`;
      if (rounded === 0) return "1 AD";
      return `${rounded} AD`;
    }
    if (rounded < 0) return `${Math.abs(rounded)} a.C.`;
    if (rounded === 0) return "1 d.C.";
    return `${rounded} d.C.`;
  }

  getName(entity) {
    if (!entity) return "";
    if (this.lang === "en") {
      return entity.nomeEn || entity.nome || "";
    }
    return entity.nome || entity.nomeEn || "";
  }

  getModernLocation(entity) {
    if (!entity) return "";
    if (this.lang === "en") {
      return entity.nomeAtualEn || entity.nomeAtual || "";
    }
    return entity.nomeAtual || entity.nomeAtualEn || "";
  }

  getProtagonists(entity) {
    if (!entity) return "";
    if (this.lang === "en") {
      return entity.protagonistasEn || entity.protagonistas || "";
    }
    return entity.protagonistas || entity.protagonistasEn || "";
  }

  getLocalSummary(entity) {
    if (!entity) return "";
    if (this.lang === "en") {
      return entity.resumoLocalEn || entity.resumoLocal || "";
    }
    return entity.resumoLocal || entity.resumoLocalEn || "";
  }

  getStopLabel(stop) {
    if (!stop) return "";
    return this.lang === "en" ? (stop.labelEn || stop.label) : stop.label;
  }

  getEraName(eraObj) {
    if (!eraObj) return "";
    return this.lang === "en" ? (eraObj.eraNameEn || eraObj.eraName) : eraObj.eraName;
  }

  getTypeLabel(tipo) {
    const labels = this.t("typeLabels");
    return labels[tipo] || (tipo || this.t("defaultRecord")).replace("_", " ");
  }

  getTradeResourceLabel(recurso) {
    const labels = this.t("tradeResourceLabels");
    return labels[recurso] || recurso || this.t("tradeDefaultLabel");
  }

  getBadgeLabel(tipo) {
    const badges = this.t("badges");
    return badges[tipo] || badges.default;
  }

  applyDocumentLanguage() {
    document.documentElement.lang = this.t("htmlLang");
    document.title = this.t("pageTitle");

    const metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) {
      metaDesc.setAttribute("content", this.t("metaDescription"));
    }

    document.querySelectorAll("[data-i18n]").forEach(el => {
      const key = el.getAttribute("data-i18n");
      const val = this.t(key);
      if (typeof val === "string") {
        el.textContent = val;
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach(el => {
      const key = el.getAttribute("data-i18n-placeholder");
      const val = this.t(key);
      if (typeof val === "string") {
        el.setAttribute("placeholder", val);
      }
    });

    document.querySelectorAll("[data-i18n-aria-label]").forEach(el => {
      const key = el.getAttribute("data-i18n-aria-label");
      const val = this.t(key);
      if (typeof val === "string") {
        el.setAttribute("aria-label", val);
      }
    });

    document.querySelectorAll("[data-i18n-title]").forEach(el => {
      const key = el.getAttribute("data-i18n-title");
      const val = this.t(key);
      if (typeof val === "string") {
        el.setAttribute("title", val);
      }
    });
  }
}

export const i18n = new I18nService();
