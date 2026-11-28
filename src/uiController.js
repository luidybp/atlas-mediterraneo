import { CONFIG } from "./config.js";
import { TimelineEngine } from "./timelineEngine.js";

export class UIController {
  constructor({ timeline, registry, wiki, mapEngine, state, onStateChange }) {
    this.timeline = timeline;
    this.registry = registry;
    this.wiki = wiki;
    this.mapEngine = mapEngine;
    this.state = state;
    this.onStateChange = onStateChange;

    this.dom = {};
  }

  init() {
    this.#cacheDom();
    this.#renderEraButtons();
    this.#bindEvents();
  }

  #cacheDom() {
    this.dom = {
      slider: document.getElementById("timeline-slider"),
      yearLabel: document.getElementById("year-display"),
      eraLabel: document.getElementById("era-display"),
      playBtn: document.getElementById("btn-play"),
      speedSelect: document.getElementById("speed-select"),
      eraButtons: document.getElementById("era-buttons"),

      chkTerritories: document.getElementById("layer-territories"),
      chkCities: document.getElementById("layer-cities"),
      chkCampaigns: document.getElementById("layer-campaigns"),
      chkTrade: document.getElementById("layer-trade"),
      chkModern: document.getElementById("layer-modern"),
      modernOpacity: document.getElementById("modern-opacity"),
      modernOpacityValue: document.getElementById("modern-opacity-value"),
      tradeSubfilters: document.querySelectorAll("input[name='trade-resource']"),

      searchInput: document.getElementById("search-input"),
      searchResults: document.getElementById("search-results"),

      detailPanel: document.getElementById("detail-panel"),
      detailTitle: document.getElementById("detail-title"),
      detailMeta: document.getElementById("detail-meta"),
      detailImage: document.getElementById("detail-image"),
      detailExtract: document.getElementById("detail-extract"),
      detailLink: document.getElementById("detail-link"),
      detailClose: document.getElementById("detail-close"),

      btnExportJson: document.getElementById("btn-export-json"),
      jsonInput: document.getElementById("json-import-input"),
      btnImportJson: document.getElementById("btn-import-json")
    };
  }

  #renderEraButtons() {
    if (!this.dom.eraButtons) return;
    this.dom.eraButtons.innerHTML = "";

    CONFIG.TIMELINE_STOPS.forEach(stop => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "era-chip";
      btn.dataset.eraId = stop.eraId;
      btn.textContent = `${stop.label} · ${stop.eraName}`;
      btn.addEventListener("click", () => this.timeline.jumpToEra(stop.eraId));
      this.dom.eraButtons.appendChild(btn);
    });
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

    // Atalho Espaço para Play/Pause fora de campos de texto
    document.addEventListener("keydown", e => {
      const tag = document.activeElement?.tagName;
      if (e.code === "Space" && tag !== "INPUT" && tag !== "TEXTAREA") {
        e.preventDefault();
        this.timeline.togglePlay();
      }
    });

    // Camadas
    const bindToggle = (el, key) => {
      el?.addEventListener("change", e => {
        this.state.filters[key] = e.target.checked;
        this.onStateChange();
      });
    };

    bindToggle(this.dom.chkTerritories, "showTerritories");
    bindToggle(this.dom.chkCities, "showCities");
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

    // Busca global
    this.dom.searchInput?.addEventListener("input", e => {
      this.#renderSearchResults(this.registry.search(e.target.value));
    });

    // Fechar painel lateral
    this.dom.detailClose?.addEventListener("click", () => {
      this.dom.detailPanel?.classList.add("hidden");
    });

    // Exportação e injeção de JSON
    this.dom.btnExportJson?.addEventListener("click", () => this.#downloadDataset());
    this.dom.btnImportJson?.addEventListener("click", () => this.#importCustomJson());
  }

  updateTimelineDisplay({ formatted, sliderPos, era, isPlaying }) {
    if (this.dom.yearLabel) this.dom.yearLabel.textContent = formatted;
    if (this.dom.eraLabel) this.dom.eraLabel.textContent = era.eraName;
    if (this.dom.slider) this.dom.slider.value = sliderPos;
    if (this.dom.playBtn) this.dom.playBtn.textContent = isPlaying ? "Pausar" : "Play";

    document.querySelectorAll(".era-chip").forEach(chip => {
      chip.classList.toggle("active", chip.dataset.eraId === era.eraId);
    });
  }

  async showEntityDetails(entity) {
    if (!this.dom.detailPanel) return;

    this.dom.detailPanel.classList.remove("hidden");
    this.dom.detailTitle.textContent = entity.nome || "Sem título";

    const periodo = `${TimelineEngine.formatYear(entity.anoInicio)} — ${TimelineEngine.formatYear(entity.anoFim)}`;
    const tipoLabel = (entity.tipo || "registro").replace("_", " ");
    this.dom.detailMeta.textContent = `${tipoLabel} · ${periodo}`;
    this.dom.detailExtract.textContent = "Carregando resumo da Wikipédia...";
    this.dom.detailImage.style.display = "none";
    this.dom.detailLink.style.display = "none";

    const wikiData = await this.wiki.fetchSummary(entity);

    this.dom.detailExtract.textContent = wikiData.extract;
    if (wikiData.lang === "en") {
      this.dom.detailMeta.textContent += " · (Fallback Wikipédia EN)";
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
      li.textContent = `${item.nome} (${TimelineEngine.formatYear(item.anoInicio)})`;
      li.addEventListener("click", () => {
        this.dom.searchResults.classList.add("hidden");
        this.dom.searchInput.value = item.nome;

        if (typeof item.anoInicio === "number") {
          this.timeline.pause();
          this.timeline.setYear(item.anoInicio);
        }
        if (item.coordenadas) {
          this.mapEngine.focusOn(item.coordenadas, 7);
        }
        this.showEntityDetails(item);
      });
      this.dom.searchResults.appendChild(li);
    });

    this.dom.searchResults.classList.remove("hidden");
  }

  #downloadDataset() {
    const blob = new Blob([this.registry.exportDataset()], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "atlas-mediterraneo-dataset.json";
    a.click();
    URL.revokeObjectURL(url);
  }

  #importCustomJson() {
    if (!this.dom.jsonInput) return;
    try {
      const parsed = JSON.parse(this.dom.jsonInput.value);
      const items = Array.isArray(parsed) ? parsed : [parsed];
      items.forEach(item => this.registry.registerCustomEntity(item));
      this.dom.jsonInput.value = "";
      this.onStateChange();
      alert(`${items.length} item(ns) adicionado(s) ao mapa.`);
    } catch (err) {
      alert(`Erro no JSON: ${err.message}`);
    }
  }
}