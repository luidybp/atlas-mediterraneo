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
    this.detailReqSeq = 0;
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
      activeSummary: document.getElementById("active-summary"),
      playBtn: document.getElementById("btn-play"),
      speedSelect: document.getElementById("speed-select"),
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

      searchInput: document.getElementById("search-input"),
      searchResults: document.getElementById("search-results"),

      detailPanel: document.getElementById("detail-panel"),
      detailTitle: document.getElementById("detail-title"),
      detailMeta: document.getElementById("detail-meta"),
      detailFacts: document.getElementById("detail-facts"),
      detailLocalCard: document.getElementById("detail-local-card"),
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

  updateActiveCounts(snapshot) {
    if (!this.dom.activeSummary) return;
    const t = snapshot.territories?.features?.length || 0;
    const p = snapshot.cities?.length || 0;
    const c = snapshot.campaigns?.length || 0;
    const r = snapshot.tradeRoutes?.length || 0;
    this.dom.activeSummary.textContent = `${t} territórios · ${p} pontos · ${c} guerras · ${r} rotas`;
  }

  async showEntityDetails(entity) {
    if (!this.dom.detailPanel) return;

    const seq = ++this.detailReqSeq;

    this.dom.detailPanel.classList.remove("hidden");
    this.dom.detailTitle.textContent = entity.nome || "Sem título";

    const periodo = `${TimelineEngine.formatYear(entity.anoInicio)} — ${TimelineEngine.formatYear(entity.anoFim)}`;
    const tipoLabel = CONFIG.TYPE_LABELS[entity.tipo] || (entity.tipo || "registro").replace("_", " ");
    this.dom.detailMeta.textContent = `${tipoLabel} · ${periodo}`;

    // Fatos rápidos estruturados
    if (this.dom.detailFacts) {
      const facts = [];
      if (entity.nomeAtual) {
        facts.push(`<div><strong>Local atual:</strong> ${entity.nomeAtual}</div>`);
      }
      if (entity.protagonistas) {
        facts.push(`<div><strong>Protagonistas:</strong> ${entity.protagonistas}</div>`);
      }
      if (entity.recurso) {
        const resLabel = CONFIG.TRADE_RESOURCE_LABELS[entity.recurso] || entity.recurso;
        facts.push(`<div><strong>Comércio:</strong> ${resLabel}</div>`);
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
      if (entity.resumoLocal) {
        this.dom.detailLocalCard.textContent = entity.resumoLocal;
        this.dom.detailLocalCard.classList.remove("hidden");
      } else {
        this.dom.detailLocalCard.textContent = "";
        this.dom.detailLocalCard.classList.add("hidden");
      }
    }

    this.dom.detailExtract.textContent = "Consultando artigo na Wikipédia...";
    this.dom.detailImage.style.display = "none";
    this.dom.detailLink.style.display = "none";

    const wikiData = await this.wiki.fetchSummary(entity);
    if (seq !== this.detailReqSeq) return;

    if (wikiData.source === "local") {
      this.dom.detailExtract.textContent =
        "Artigo completo da Wikipédia indisponível no momento (modo offline ou slug não encontrado).";
    } else {
      this.dom.detailExtract.textContent = wikiData.extract;
    }

    if (wikiData.lang === "en") {
      this.dom.detailMeta.textContent += " · (Wikipédia EN)";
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

    const badgeMap = {
      territorio: "Império",
      cidade: "Cidade",
      sitio: "Sítio",
      batalha: "Batalha",
      monumento: "Monumento",
      campanha_militar: "Guerra",
      rota_comercial: "Rota"
    };

    results.forEach(item => {
      const li = document.createElement("li");
      const badge = badgeMap[item.tipo] || "Item";
      const targetYear = typeof item.anoDestaque === "number" ? item.anoDestaque : item.anoInicio;
      const yearText = TimelineEngine.formatYear(targetYear);

      li.innerHTML = `
        <span class="search-badge search-badge-${item.tipo || "default"}">${badge}</span>
        <span class="search-item-name">${item.nome}</span>
        <span class="search-item-year">${yearText}</span>
      `;

      li.addEventListener("click", () => {
        this.dom.searchResults.classList.add("hidden");
        this.dom.searchInput.value = item.nome;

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
