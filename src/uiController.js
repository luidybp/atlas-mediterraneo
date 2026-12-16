import { CONFIG } from "./config.js";
import { i18n } from "./i18n.js";
import { TimelineEngine } from "./timelineEngine.js";
import { extractEntityPoint, computePlaceHistory } from "./placeHistory.js";

export class UIController {
  constructor({ timeline, registry, wiki, sources, mapEngine, state, onStateChange }) {
    this.timeline = timeline;
    this.registry = registry;
    this.wiki = wiki;
    this.sources = sources;
    this.mapEngine = mapEngine;
    this.state = state;
    this.onStateChange = onStateChange;

    this.dom = {};
    this.detailReqSeq = 0;
    this.currentDetailEntity = null;
    this.currentPlaceHistorySpans = [];
    this.placeHistoryCollapsed = false;
    this.toastTimer = null;
    this.lastSnapshot = null;
    this.libraryCategory = "all";
    this.libraryQuery = "";
  }

  init() {
    this.#cacheDom();
    i18n.applyDocumentLanguage();
    this.#syncLanguageButtons();
    this.#renderEraButtons();
    this.#bindEvents();
  }

  #cacheDom() {
    this.dom = {
      slider: document.getElementById("timeline-slider"),
      yearLabel: document.getElementById("year-display"),
      eraLabel: document.getElementById("era-display"),
      activeSummary: document.getElementById("active-summary"),
      playBtn: document.getElementById("btn-play"),
      speedSelect: document.getElementById("speed-select"),
      shareBtn: document.getElementById("btn-share-view"),
      toast: document.getElementById("atlas-toast"),
      eraButtons: document.getElementById("era-buttons"),

      chkTerritories: document.getElementById("layer-territories"),
      chkCities: document.getElementById("layer-cities"),
      chkSites: document.getElementById("layer-sites"),
      chkBattles: document.getElementById("layer-battles"),
      chkMonuments: document.getElementById("layer-monuments"),
      chkCampaigns: document.getElementById("layer-campaigns"),
      chkTrade: document.getElementById("layer-trade"),
      chkModern: document.getElementById("layer-modern"),
      modernOpacity: document.getElementById("modern-opacity"),
      modernOpacityValue: document.getElementById("modern-opacity-value"),
      tradeSubfilters: document.querySelectorAll("input[name='trade-resource']"),

      topbar: document.querySelector(".topbar"),
      langButtons: document.querySelectorAll("#lang-switcher .lang-btn"),
      layersPanel: document.getElementById("layers-panel"),
      btnToggleLayers: document.getElementById("btn-toggle-layers"),
      layersClose: document.getElementById("layers-close"),
      panelBackdrop: document.getElementById("panel-backdrop"),

      searchWrapper: document.getElementById("search-wrapper"),
      btnToggleSearch: document.getElementById("btn-toggle-search"),
      btnCloseSearch: document.getElementById("btn-close-search"),
      searchInput: document.getElementById("search-input"),
      searchResults: document.getElementById("search-results"),

      detailPanel: document.getElementById("detail-panel"),
      detailBody: document.querySelector("#detail-panel .detail-body"),
      detailTitle: document.getElementById("detail-title"),
      detailMeta: document.getElementById("detail-meta"),
      detailFacts: document.getElementById("detail-facts"),
      detailLocalCard: document.getElementById("detail-local-card"),
      detailPlaceHistory: document.getElementById("detail-place-history"),
      detailPlaceHistoryToggle: document.getElementById("detail-place-history-toggle"),
      detailPlaceHistoryList: document.getElementById("detail-place-history-list"),
      detailBooksSection: document.getElementById("detail-books-section"),
      detailBooksList: document.getElementById("detail-books-list"),
      detailOpenLibrary: document.getElementById("detail-open-library"),
      detailImage: document.getElementById("detail-image"),
      detailExtract: document.getElementById("detail-extract"),
      detailLink: document.getElementById("detail-link"),
      detailReportIssue: document.getElementById("detail-report-issue"),
      detailExpand: document.getElementById("detail-expand"),
      detailSheetHandle: document.getElementById("detail-sheet-handle"),
      detailClose: document.getElementById("detail-close"),

      btnOpenLibrary: document.getElementById("btn-open-library"),
      libraryModal: document.getElementById("library-modal"),
      libraryClose: document.getElementById("library-close"),
      libraryTabs: document.querySelectorAll(".library-tab"),
      librarySearchInput: document.getElementById("library-search-input"),
      libraryCount: document.getElementById("library-count"),
      libraryGrid: document.getElementById("library-grid")
    };
  }

  #renderEraButtons() {
    if (!this.dom.eraButtons) return;
    this.dom.eraButtons.innerHTML = "";
    const activeEraId = this.timeline.getCurrentEra()?.eraId;

    CONFIG.TIMELINE_STOPS.forEach(stop => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "era-chip";
      if (stop.eraId === activeEraId) btn.classList.add("active");
      btn.dataset.eraId = stop.eraId;
      btn.textContent = `${i18n.getStopLabel(stop)} · ${i18n.getEraName(stop)}`;
      btn.addEventListener("click", () => this.timeline.jumpToEra(stop.eraId));
      this.dom.eraButtons.appendChild(btn);
    });
  }

  #syncLanguageButtons() {
    const activeLang = i18n.getLanguage();
    this.dom.langButtons?.forEach(btn => {
      const isMatch = btn.dataset.lang === activeLang;
      btn.classList.toggle("active", isMatch);
      btn.setAttribute("aria-pressed", String(isMatch));
    });
  }

  #handleLanguageChange() {
    this.#syncLanguageButtons();
    this.#renderEraButtons();
    this.updateTimelineDisplay(this.timeline.getPayload());

    if (this.lastSnapshot) {
      this.updateActiveCounts(this.lastSnapshot);
    }

    const isExpanded = this.dom.detailPanel?.classList.contains("expanded");
    this.#syncDetailExpandButton(Boolean(isExpanded));

    if (
      this.dom.searchInput?.value &&
      this.dom.searchResults &&
      !this.dom.searchResults.classList.contains("hidden")
    ) {
      this.#renderSearchResults(this.registry.search(this.dom.searchInput.value));
    }

    this.mapEngine.refreshLanguage();
    this.onStateChange();

    if (this.currentDetailEntity && !this.dom.detailPanel?.classList.contains("hidden")) {
      this.showEntityDetails(this.currentDetailEntity, { preserveSheetState: true });
    }

    if (this.dom.libraryModal && !this.dom.libraryModal.classList.contains("hidden")) {
      this.#renderLibraryGrid();
    }
  }

  #bindEvents() {
    // Slider e reprodução
    this.dom.slider?.addEventListener("input", e => {
      this.timeline.pause();
      this.timeline.setFromSlider(e.target.value);
    });

    this.dom.playBtn?.addEventListener("click", () => this.timeline.togglePlay());
    this.dom.speedSelect?.addEventListener("change", e => {
      this.timeline.setSpeed(e.target.value);
    });
    this.dom.shareBtn?.addEventListener("click", () => this.#handleShareScene());
    this.dom.detailPlaceHistoryToggle?.addEventListener("click", () => this.#togglePlaceHistory());

    // Atalho Espaço para Play/Pause fora de campos de texto e Escape para fechar overlays
    document.addEventListener("keydown", e => {
      const tag = document.activeElement?.tagName;
      if (e.code === "Space" && tag !== "INPUT" && tag !== "TEXTAREA") {
        e.preventDefault();
        this.timeline.togglePlay();
      } else if (e.key === "Escape") {
        if (this.dom.libraryModal && !this.dom.libraryModal.classList.contains("hidden")) {
          this.#closeLibraryModal();
          return;
        }
        this.dom.searchResults?.classList.add("hidden");
        this.#setMobileSearchOpen(false);
        this.#setLayersOpen(false);
        this.#closeDetailPanel();
      }
    });

    // Biblioteca de fontes em Domínio Público
    this.dom.btnOpenLibrary?.addEventListener("click", () => this.#openLibraryModal());
    this.dom.detailOpenLibrary?.addEventListener("click", () => this.#openLibraryModal());
    this.dom.libraryClose?.addEventListener("click", () => this.#closeLibraryModal());
    this.dom.libraryModal?.addEventListener("click", e => {
      if (e.target === this.dom.libraryModal) {
        this.#closeLibraryModal();
      }
    });

    this.dom.libraryTabs?.forEach(tab => {
      tab.addEventListener("click", () => {
        this.libraryCategory = tab.dataset.cat || "all";
        this.dom.libraryTabs.forEach(btn => {
          btn.classList.toggle("active", btn === tab);
        });
        this.#renderLibraryGrid();
      });
    });

    this.dom.librarySearchInput?.addEventListener("input", e => {
      this.libraryQuery = e.target.value || "";
      this.#renderLibraryGrid();
    });

    // Seletor de idioma PT / EN
    this.dom.langButtons?.forEach(btn => {
      btn.addEventListener("click", () => {
        if (btn.dataset.lang) {
          i18n.setLanguage(btn.dataset.lang);
        }
      });
    });

    i18n.onChange(() => this.#handleLanguageChange());

    // Controles responsivos: drawer de camadas, busca móvel e bottom sheet
    this.dom.btnToggleLayers?.addEventListener("click", () => {
      const isOpen = this.dom.layersPanel?.classList.contains("open");
      this.#setLayersOpen(!isOpen);
    });
    this.dom.layersClose?.addEventListener("click", () => this.#setLayersOpen(false));
    this.dom.panelBackdrop?.addEventListener("click", () => {
      this.#setLayersOpen(false);
      this.#setMobileSearchOpen(false);
    });

    this.dom.btnToggleSearch?.addEventListener("click", () => {
      const isOpen = this.dom.topbar?.classList.contains("search-open");
      this.#setMobileSearchOpen(!isOpen);
    });
    this.dom.btnCloseSearch?.addEventListener("click", () => this.#setMobileSearchOpen(false));

    this.dom.detailExpand?.addEventListener("click", () => this.#toggleDetailExpanded());
    this.dom.detailSheetHandle?.addEventListener("click", () => this.#toggleDetailExpanded());

    window.addEventListener("resize", () => {
      if (!this.#isCompactLayout()) {
        this.dom.layersPanel?.classList.remove("open");
        this.dom.topbar?.classList.remove("search-open");
        this.dom.detailPanel?.classList.remove("expanded");
        this.dom.btnToggleLayers?.setAttribute("aria-expanded", "false");
        this.dom.btnToggleSearch?.setAttribute("aria-expanded", "false");
        this.dom.panelBackdrop?.classList.add("hidden");
        this.#syncDetailExpandButton(false);
      }
    });

    // Camadas e filtros independentes
    const bindToggle = (el, key) => {
      el?.addEventListener("change", e => {
        this.state.filters[key] = e.target.checked;
        this.onStateChange();
      });
    };

    bindToggle(this.dom.chkTerritories, "showTerritories");
    bindToggle(this.dom.chkCities, "showCities");
    bindToggle(this.dom.chkSites, "showSites");
    bindToggle(this.dom.chkBattles, "showBattles");
    bindToggle(this.dom.chkMonuments, "showMonuments");
    bindToggle(this.dom.chkCampaigns, "showCampaigns");
    bindToggle(this.dom.chkTrade, "showTrade");

    // Overlay sutil de territórios atuais + controle de opacidade
    if (this.dom.chkModern) {
      this.dom.chkModern.checked = this.state.filters.showModernOverlay;
    }
    if (this.dom.modernOpacity) {
      const initialPct = Math.round(this.state.filters.modernOverlayOpacity * 100);
      this.dom.modernOpacity.value = initialPct;
      this.dom.modernOpacity.disabled = !this.state.filters.showModernOverlay;
      if (this.dom.modernOpacityValue) {
        this.dom.modernOpacityValue.textContent = `${initialPct}%`;
      }
    }

    this.dom.chkModern?.addEventListener("change", e => {
      const enabled = e.target.checked;
      this.state.filters.showModernOverlay = enabled;
      if (this.dom.modernOpacity) this.dom.modernOpacity.disabled = !enabled;
      this.mapEngine.toggleModernOverlay(enabled);
    });

    this.dom.modernOpacity?.addEventListener("input", e => {
      const pct = Number(e.target.value);
      this.state.filters.modernOverlayOpacity = pct / 100;
      if (this.dom.modernOpacityValue) {
        this.dom.modernOpacityValue.textContent = `${pct}%`;
      }
      this.mapEngine.setModernOverlayOpacity(pct / 100);
    });

    this.dom.tradeSubfilters?.forEach(cb => {
      cb.addEventListener("change", () => {
        this.state.filters.tradeResources = Array.from(this.dom.tradeSubfilters)
          .filter(item => item.checked)
          .map(item => item.value);
        this.onStateChange();
      });
    });

    // Busca global (todas as 33 eras + pontos + campanhas + rotas)
    this.dom.searchInput?.addEventListener("input", e => {
      this.#renderSearchResults(this.registry.search(e.target.value));
    });

    document.addEventListener("click", e => {
      if (!e.target.closest(".search-wrapper")) {
        this.dom.searchResults?.classList.add("hidden");
      }
    });

    // Fechar painel lateral
    this.dom.detailClose?.addEventListener("click", () => {
      this.#closeDetailPanel();
    });
  }

  #isCompactLayout() {
    return window.innerWidth <= 960;
  }

  #syncBackdrop() {
    if (!this.dom.panelBackdrop) return;
    const layersOpen = this.dom.layersPanel?.classList.contains("open");
    const shouldShow = this.#isCompactLayout() && Boolean(layersOpen);
    this.dom.panelBackdrop.classList.toggle("hidden", !shouldShow);
  }

  #setLayersOpen(open) {
    if (!this.dom.layersPanel) return;
    const shouldOpen = Boolean(open) && this.#isCompactLayout();
    this.dom.layersPanel.classList.toggle("open", shouldOpen);
    this.dom.btnToggleLayers?.setAttribute("aria-expanded", String(shouldOpen));

    if (shouldOpen) {
      this.#setMobileSearchOpen(false);
      this.#closeDetailPanel();
    }
    this.#syncBackdrop();
  }

  #setMobileSearchOpen(open) {
    if (!this.dom.topbar) return;
    const shouldOpen = Boolean(open) && this.#isCompactLayout();
    this.dom.topbar.classList.toggle("search-open", shouldOpen);
    this.dom.btnToggleSearch?.setAttribute("aria-expanded", String(shouldOpen));

    if (shouldOpen) {
      this.#setLayersOpen(false);
      setTimeout(() => this.dom.searchInput?.focus(), 40);
    } else {
      this.dom.searchResults?.classList.add("hidden");
    }
  }

  #syncDetailExpandButton(expanded) {
    if (!this.dom.detailExpand) return;
    this.dom.detailExpand.textContent = expanded ? "⤡" : "⤢";
    const ariaKey = expanded ? "collapsePanelAria" : "expandPanelAria";
    const titleKey = expanded ? "collapsePanelTitle" : "expandPanelTitle";
    this.dom.detailExpand.setAttribute("aria-label", i18n.t(ariaKey));
    this.dom.detailExpand.title = i18n.t(titleKey);
  }

  #toggleDetailExpanded(force) {
    if (!this.dom.detailPanel) return;
    const next = typeof force === "boolean"
      ? force
      : !this.dom.detailPanel.classList.contains("expanded");
    this.dom.detailPanel.classList.toggle("expanded", next);
    this.#syncDetailExpandButton(next);
  }

  #closeDetailPanel() {
    if (!this.dom.detailPanel) return;
    this.currentDetailEntity = null;
    this.dom.detailPanel.classList.add("hidden");
    this.dom.detailPanel.classList.remove("expanded");
    this.#syncDetailExpandButton(false);
  }

  updateTimelineDisplay({ formatted, sliderPos, era, isPlaying }) {
    if (this.dom.yearLabel) this.dom.yearLabel.textContent = formatted;
    if (this.dom.eraLabel) this.dom.eraLabel.textContent = era.eraName;
    if (this.dom.slider) this.dom.slider.value = sliderPos;
    if (this.dom.playBtn) {
      this.dom.playBtn.textContent = isPlaying ? i18n.t("pauseBtn") : i18n.t("playBtn");
    }

    document.querySelectorAll(".era-chip").forEach(chip => {
      chip.classList.toggle("active", chip.dataset.eraId === era.eraId);
    });

    if (this.currentDetailEntity && !this.dom.detailPanel?.classList.contains("hidden")) {
      this.#syncPlaceHistoryActivePill();
      this.#updateReportIssueLink(this.currentDetailEntity);
    }
  }

  updateActiveCounts(snapshot) {
    this.lastSnapshot = snapshot;
    if (!this.dom.activeSummary) return;
    const t = snapshot.territories?.features?.length || 0;
    const p = snapshot.cities?.length || 0;
    const c = snapshot.campaigns?.length || 0;
    const r = snapshot.tradeRoutes?.length || 0;
    const fmt = i18n.t("activeCounts");
    this.dom.activeSummary.textContent = typeof fmt === "function" ? fmt({ t, p, c, r }) : "";
  }

  async showEntityDetails(entity, options = {}) {
    if (!this.dom.detailPanel) return;

    this.currentDetailEntity = entity;

    if (this.#isCompactLayout() && !options.preserveSheetState) {
      this.#setLayersOpen(false);
      this.#setMobileSearchOpen(false);
    }

    const seq = ++this.detailReqSeq;

    if (options.preserveSheetState) {
      this.dom.detailPanel.classList.remove("hidden");
    } else {
      this.dom.detailPanel.classList.remove("hidden", "expanded");
      this.#syncDetailExpandButton(false);
      if (this.dom.detailBody) this.dom.detailBody.scrollTop = 0;
    }

    this.dom.detailTitle.textContent = i18n.getName(entity) || i18n.t("untitled");

    const periodo = `${TimelineEngine.formatYear(entity.anoInicio)} — ${TimelineEngine.formatYear(entity.anoFim)}`;
    const tipoLabel = i18n.getTypeLabel(entity.tipo);
    this.dom.detailMeta.textContent = `${tipoLabel} · ${periodo}`;

    // Fatos rápidos estruturados
    if (this.dom.detailFacts) {
      const facts = [];
      const modernLoc = i18n.getModernLocation(entity);
      const protagonists = i18n.getProtagonists(entity);

      if (modernLoc) {
        facts.push(`<div><strong>${i18n.t("factModernLocation")}</strong> ${modernLoc}</div>`);
      }
      if (protagonists) {
        facts.push(`<div><strong>${i18n.t("factProtagonists")}</strong> ${protagonists}</div>`);
      }
      if (entity.recurso) {
        const resLabel = i18n.getTradeResourceLabel(entity.recurso);
        facts.push(`<div><strong>${i18n.t("factTrade")}</strong> ${resLabel}</div>`);
      }
      if (facts.length > 0) {
        this.dom.detailFacts.innerHTML = facts.join("");
        this.dom.detailFacts.classList.remove("hidden");
      } else {
        this.dom.detailFacts.innerHTML = "";
        this.dom.detailFacts.classList.add("hidden");
      }
    }

    // Síntese curada do Atlas (sempre imediata, mesmo offline)
    if (this.dom.detailLocalCard) {
      const localSummary = i18n.getLocalSummary(entity);
      if (localSummary) {
        this.dom.detailLocalCard.textContent = localSummary;
        this.dom.detailLocalCard.classList.remove("hidden");
      } else {
        this.dom.detailLocalCard.textContent = "";
        this.dom.detailLocalCard.classList.add("hidden");
      }
    }

    // História deste lugar (impérios ao longo das 33 eras)
    this.#renderPlaceHistory(entity, seq);

    // Fontes literárias e históricas em Domínio Público
    this.#renderEntityBooks(entity);

    // Link de sugestão de correção histórica (GitHub Issue pré-preenchida)
    this.#updateReportIssueLink(entity);

    this.dom.detailExtract.textContent = i18n.t("loadingWiki");
    this.dom.detailImage.style.display = "none";
    this.dom.detailLink.style.display = "none";

    const requestedLang = i18n.getLanguage();
    const wikiData = await this.wiki.fetchSummary(entity, requestedLang);
    if (seq !== this.detailReqSeq) return;

    if (wikiData.source === "local") {
      this.dom.detailExtract.textContent = i18n.t("wikiUnavailable");
    } else {
      this.dom.detailExtract.textContent = wikiData.extract;
    }

    if (wikiData.lang === "en" && requestedLang !== "en") {
      this.dom.detailMeta.textContent += i18n.t("wikiFallbackBadgeEn");
    } else if (wikiData.lang === "pt" && requestedLang !== "pt") {
      this.dom.detailMeta.textContent += i18n.t("wikiFallbackBadgePt");
    }

    if (wikiData.thumbnail) {
      this.dom.detailImage.src = wikiData.thumbnail;
      this.dom.detailImage.alt = wikiData.title;
      this.dom.detailImage.style.display = "block";
    }

    if (wikiData.url) {
      this.dom.detailLink.href = wikiData.url;
      this.dom.detailLink.style.display = "inline-block";
    }
  }

  #renderSearchResults(results) {
    if (!this.dom.searchResults) return;
    this.dom.searchResults.innerHTML = "";

    if (results.length === 0) {
      this.dom.searchResults.classList.add("hidden");
      return;
    }

    results.forEach(item => {
      const li = document.createElement("li");
      const badge = i18n.getBadgeLabel(item.tipo);
      const displayName = i18n.getName(item);
      const targetYear = typeof item.anoDestaque === "number" ? item.anoDestaque : item.anoInicio;
      const yearText = TimelineEngine.formatYear(targetYear);

      li.innerHTML = `
        <span class="search-badge search-badge-${item.tipo || "default"}">${badge}</span>
        <span class="search-item-name">${displayName}</span>
        <span class="search-item-year">${yearText}</span>
      `;

      li.addEventListener("click", () => {
        this.dom.searchResults.classList.add("hidden");
        this.dom.searchInput.value = displayName;
        this.#setMobileSearchOpen(false);

        if (typeof targetYear === "number") {
          this.timeline.pause();
          this.timeline.setYear(targetYear);
        }
        if (item.coordenadas) {
          const targetZoom = item.tipo === "territorio" ? 5 : 7;
          this.mapEngine.focusOn(item.coordenadas, targetZoom);
        }
        this.showEntityDetails(item);
      });

      this.dom.searchResults.appendChild(li);
    });

    this.dom.searchResults.classList.remove("hidden");
  }

  #escapeHtml(str) {
    return String(str ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  #buildBookCardHtml(book, includeMapJump = false) {
    const catLabel =
      book.category === "primary" ? i18n.t("bookCatPrimary") : i18n.t("bookCatClassic");
    const catClass = book.category === "primary" ? "book-cat-primary" : "book-cat-classic";
    const pdLabel = i18n.t("bookPublicDomainBadge");
    const readFn = i18n.t("bookReadOn");
    const readText = typeof readFn === "function" ? readFn(book.provider) : book.provider;
    const sectionHtml = book.section
      ? ` <span class="book-card-section">(${this.#escapeHtml(book.section)})</span>`
      : "";
    const quoteHtml = book.quote
      ? `<blockquote class="book-card-quote">“${this.#escapeHtml(book.quote)}”</blockquote>`
      : "";
    const mapBtnHtml = includeMapJump
      ? `<button type="button" class="book-map-btn" data-book-id="${this.#escapeHtml(book.id)}">🗺️ ${this.#escapeHtml(i18n.t("bookViewOnMap"))}</button>`
      : "";

    return `
      <article class="book-source-card">
        <div class="book-badge-row">
          <span class="book-cat-badge ${catClass}">${this.#escapeHtml(catLabel)}</span>
          <span class="book-pd-badge">${this.#escapeHtml(pdLabel)}</span>
        </div>
        <h5 class="book-card-title">${this.#escapeHtml(book.title)}${sectionHtml}</h5>
        <p class="book-card-author">
          ${this.#escapeHtml(book.author)} <span>· ${this.#escapeHtml(book.authorDates)}</span>
        </p>
        ${quoteHtml}
        <p class="book-card-note">${this.#escapeHtml(book.note)}</p>
        <div class="book-card-actions">
          <a
            class="book-card-link"
            href="${this.#escapeHtml(book.url)}"
            target="_blank"
            rel="noopener noreferrer"
          >📖 ${this.#escapeHtml(readText)}</a>
          ${mapBtnHtml}
        </div>
      </article>
    `;
  }

  #renderEntityBooks(entity) {
    if (!this.dom.detailBooksSection || !this.dom.detailBooksList || !this.sources) return;
    const matched = this.sources.findSourcesForEntity(entity, 3);
    if (!matched.length) {
      this.dom.detailBooksList.innerHTML = "";
      this.dom.detailBooksSection.classList.add("hidden");
      return;
    }

    this.dom.detailBooksList.innerHTML = matched
      .map(book => this.#buildBookCardHtml(book, false))
      .join("");
    this.dom.detailBooksSection.classList.remove("hidden");
  }

  #openLibraryModal() {
    if (!this.dom.libraryModal) return;
    if (this.#isCompactLayout()) {
      this.#setLayersOpen(false);
      this.#setMobileSearchOpen(false);
    }
    this.#renderLibraryGrid();
    if (this.dom.libraryGrid) this.dom.libraryGrid.scrollTop = 0;
    this.dom.libraryModal.classList.remove("hidden");
  }

  #closeLibraryModal() {
    this.dom.libraryModal?.classList.add("hidden");
  }

  #renderLibraryGrid() {
    if (!this.dom.libraryGrid || !this.sources) return;
    const rawBooks = this.sources.getAllBooks(this.libraryCategory, this.libraryQuery);
    const localized = rawBooks.map(b => this.sources.localizeBook(b));

    if (this.dom.libraryCount) {
      const countFn = i18n.t("libraryCount");
      this.dom.libraryCount.textContent =
        typeof countFn === "function" ? countFn(localized.length) : String(localized.length);
    }

    if (localized.length === 0) {
      this.dom.libraryGrid.innerHTML = `<p class="library-empty">${this.#escapeHtml(i18n.t("libraryEmpty"))}</p>`;
      return;
    }

    this.dom.libraryGrid.innerHTML = localized
      .map(book => this.#buildBookCardHtml(book, true))
      .join("");

    this.dom.libraryGrid.querySelectorAll(".book-map-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        const bookId = btn.getAttribute("data-book-id");
        const found = localized.find(item => item.id === bookId);
        if (!found) return;
        this.#closeLibraryModal();
        if (typeof found.focusYear === "number") {
          this.timeline.pause();
          this.timeline.setYear(found.focusYear);
        }
        if (Array.isArray(found.focusCoords) && found.focusCoords.length === 2) {
          this.mapEngine.focusOn(found.focusCoords, 5);
        }
      });
    });
  }

  #buildShareUrl() {
    const url = new URL(window.location.href);
    url.search = "";
    url.hash = "";

    url.searchParams.set("year", String(Math.round(this.state.year)));

    const map = this.mapEngine?.map;
    if (map) {
      const center = map.getCenter();
      if (center && Number.isFinite(center.lat) && Number.isFinite(center.lng)) {
        url.searchParams.set("lat", center.lat.toFixed(3));
        url.searchParams.set("lng", center.lng.toFixed(3));
      }
      const zoom = map.getZoom();
      if (Number.isFinite(zoom)) {
        url.searchParams.set("zoom", String(zoom));
      }
    }

    url.searchParams.set("lang", i18n.getLanguage());

    if (this.currentDetailEntity && !this.dom.detailPanel?.classList.contains("hidden")) {
      const entityKey =
        this.currentDetailEntity.id ||
        this.currentDetailEntity.nome ||
        this.currentDetailEntity.nomeEn;
      if (entityKey) {
        url.searchParams.set("entity", String(entityKey));
      }
    }

    return url.toString();
  }

  async #handleShareScene() {
    const shareUrl = this.#buildShareUrl();
    let copied = false;

    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      try {
        await navigator.clipboard.writeText(shareUrl);
        copied = true;
      } catch {
        copied = false;
      }
    }

    if (!copied) {
      try {
        const textarea = document.createElement("textarea");
        textarea.value = shareUrl;
        textarea.setAttribute("readonly", "");
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        textarea.style.pointerEvents = "none";
        document.body.appendChild(textarea);
        textarea.select();
        copied = document.execCommand("copy");
        document.body.removeChild(textarea);
      } catch {
        copied = false;
      }
    }

    if (!copied) {
      try {
        window.history.replaceState({}, "", shareUrl);
      } catch {
        // ignore
      }
      this.#showToast(i18n.t("shareToastFallback"));
      return;
    }

    this.#showToast(i18n.t("shareToastCopied"));
  }

  #showToast(message) {
    if (!this.dom.toast) return;
    this.dom.toast.textContent = message;
    this.dom.toast.classList.remove("hidden");
    this.dom.toast.classList.add("visible");

    clearTimeout(this.toastTimer);
    this.toastTimer = setTimeout(() => {
      this.dom.toast?.classList.remove("visible");
      this.dom.toast?.classList.add("hidden");
    }, 2400);
  }

  #togglePlaceHistory() {
    this.placeHistoryCollapsed = !this.placeHistoryCollapsed;
    this.#syncPlaceHistoryCollapseState();
  }

  #syncPlaceHistoryCollapseState() {
    if (!this.dom.detailPlaceHistory || !this.dom.detailPlaceHistoryToggle) return;
    this.dom.detailPlaceHistory.classList.toggle("collapsed", this.placeHistoryCollapsed);
    this.dom.detailPlaceHistoryToggle.setAttribute(
      "aria-expanded",
      String(!this.placeHistoryCollapsed)
    );
  }

  async #renderPlaceHistory(entity, seq) {
    if (!this.dom.detailPlaceHistory || !this.dom.detailPlaceHistoryList) return;

    const point = extractEntityPoint(entity);
    if (!point) {
      this.currentPlaceHistorySpans = [];
      this.dom.detailPlaceHistoryList.innerHTML = "";
      this.dom.detailPlaceHistory.classList.add("hidden");
      return;
    }

    this.dom.detailPlaceHistory.classList.remove("hidden");
    this.#syncPlaceHistoryCollapseState();
    this.dom.detailPlaceHistoryList.innerHTML = `<span class="place-history-loading">${this.#escapeHtml(i18n.t("placeHistoryLoading"))}</span>`;

    const spans = await computePlaceHistory(point, this.registry);
    if (seq !== this.detailReqSeq) return;

    this.currentPlaceHistorySpans = spans;

    if (!spans.length) {
      this.dom.detailPlaceHistoryList.innerHTML = "";
      this.dom.detailPlaceHistory.classList.add("hidden");
      return;
    }

    this.#renderPlaceHistoryPills();
  }

  #renderPlaceHistoryPills() {
    if (!this.dom.detailPlaceHistoryList) return;
    this.dom.detailPlaceHistoryList.innerHTML = "";

    const currentYear = this.state.year;
    const titleFn = i18n.t("placeHistoryJumpTitle");

    this.currentPlaceHistorySpans.forEach(span => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "place-history-pill";
      btn.dataset.anoInicio = String(span.anoInicio);
      btn.dataset.anoFim = String(span.anoFim);

      const isActive = currentYear >= span.anoInicio && currentYear <= span.anoFim;
      if (isActive) btn.classList.add("active");

      const yearLabel =
        span.eraCount > 1 && span.firstYear !== span.lastYear
          ? `${i18n.formatYear(span.firstYear)} – ${i18n.formatYear(span.lastYear)}`
          : i18n.formatYear(span.firstYear);
      const rulerName = i18n.getName(span);

      btn.title = typeof titleFn === "function" ? titleFn(yearLabel, rulerName) : `${yearLabel} — ${rulerName}`;
      btn.innerHTML = `
        <span class="place-history-dot" style="background:${this.#escapeHtml(span.cor)}"></span>
        <span class="place-history-year">${this.#escapeHtml(yearLabel)}</span>
        <span class="place-history-sep">—</span>
        <span class="place-history-name">${this.#escapeHtml(rulerName)}</span>
      `;

      btn.addEventListener("click", () => {
        this.timeline.pause();
        this.timeline.setYear(span.jumpYear);
      });

      this.dom.detailPlaceHistoryList.appendChild(btn);
    });
  }

  #syncPlaceHistoryActivePill() {
    if (!this.dom.detailPlaceHistoryList) return;
    const currentYear = this.state.year;
    this.dom.detailPlaceHistoryList.querySelectorAll(".place-history-pill").forEach(pill => {
      const start = Number(pill.dataset.anoInicio);
      const end = Number(pill.dataset.anoFim);
      pill.classList.toggle("active", currentYear >= start && currentYear <= end);
    });
  }

  #updateReportIssueLink(entity) {
    if (!this.dom.detailReportIssue || !entity) return;

    const name = i18n.getName(entity) || i18n.t("untitled");
    const typeLabel = i18n.getTypeLabel(entity.tipo);
    const yearFormatted = i18n.formatYear(this.state.year);
    const lang = i18n.getLanguage();
    const titleFn = i18n.t("reportIssueTitle");
    const title =
      typeof titleFn === "function"
        ? titleFn(name, yearFormatted)
        : `[Historical Correction] ${name} (${yearFormatted})`;

    const bodyLines =
      lang === "en"
        ? [
            `**Entity:** ${name}`,
            `**Type:** ${typeLabel}`,
            `**Timeline Year:** ${yearFormatted} (${Math.round(this.state.year)})`,
            `**Language:** ${lang}`,
            "",
            "### Suggested historical correction or source",
            "<!-- Describe border nuances, date adjustments, or cite primary/academic sources -->"
          ]
        : [
            `**Entidade:** ${name}`,
            `**Tipo:** ${typeLabel}`,
            `**Ano na Linha do Tempo:** ${yearFormatted} (${Math.round(this.state.year)})`,
            `**Idioma:** ${lang}`,
            "",
            "### Correção histórica ou fonte sugerida",
            "<!-- Descreva nuances de fronteira, ajuste de datas ou cite fontes primárias/acadêmicas -->"
          ];

    const issueUrl = new URL("https://github.com/luidybp/atlas-mediterraneo/issues/new");
    issueUrl.searchParams.set("title", title);
    issueUrl.searchParams.set("body", bodyLines.join("\n"));
    this.dom.detailReportIssue.href = issueUrl.toString();
  }
}
