import { CONFIG } from "./config.js";
import { i18n } from "./i18n.js";

export class MapEngine {
  constructor(containerId, onEntitySelect) {
    this.containerId = containerId;
    this.onEntitySelect = onEntitySelect;
    this.map = null;
    this.physicalTileLayer = null;

    this.modernPane = null;
    this.territoryPane = null;
    this.territoryRenderer = null;
    this.territoryLabelPane = null;
    this.modernOverlayLayer = null;
    this.modernBordersLayer = null;
    this.modernLabelsLayer = null;
    this.modernCountries = [];
    this.spiderLayer = null;
    this.cachedModernGeoJson = null;
    this.modernLoaded = false;
    this.modernLoading = false;
    this.modernOpacity = CONFIG.MODERN_OVERLAY.defaultOpacity;

    // Cache de renderização para máxima fluidez durante Play e Zoom
    this.lastRenderedEraKey = null;
    this.lastTerritoriesGeo = null;
    this.lastCities = [];

    this.layers = {
      territories: null,
      territoryLabels: null,
      tradeRoutes: null,
      campaigns: null,
      cities: null
    };
  }

  init() {
    if (typeof L === "undefined") {
      throw new Error("Leaflet (L) não encontrado. Inclua o script do Leaflet no index.html.");
    }

    const isCompactViewport = window.innerWidth <= 768;

    this.map = L.map(this.containerId, {
      center: CONFIG.MAP.center,
      zoom: isCompactViewport ? 4 : CONFIG.MAP.zoom,
      minZoom: isCompactViewport ? 3 : CONFIG.MAP.minZoom,
      maxZoom: CONFIG.MAP.maxZoom,
      maxBounds: CONFIG.MAP.maxBounds,
      maxBoundsViscosity: 0.85,
      zoomControl: true
    });

    let resizeTimer = null;
    const handleViewportResize = () => {
      if (!this.map) return;
      clearTimeout(resizeTimer);
      resizeTimer = setTimeout(() => {
        this.map.setMinZoom(window.innerWidth <= 768 ? 3 : CONFIG.MAP.minZoom);
        this.map.invalidateSize({ pan: false });
      }, 150);
    };
    window.addEventListener("resize", handleViewportResize);
    window.addEventListener("orientationchange", handleViewportResize);

    const initialAttr = i18n.isEnglish()
      ? CONFIG.TILES.physical.attributionEn
      : CONFIG.TILES.physical.attribution;

    this.physicalTileLayer = L.tileLayer(CONFIG.TILES.physical.url, {
      attribution: initialAttr,
      maxZoom: CONFIG.TILES.physical.maxZoom || 12
    }).addTo(this.map);
    const tileContainer = this.physicalTileLayer.getContainer();
    if (tileContainer && CONFIG.TILES.physical.parchmentFilter) {
      tileContainer.style.filter = CONFIG.TILES.physical.parchmentFilter;
    }

    // Pane dedicado aos territórios históricos com máscara suave nas bordas externas
    this.territoryPane = this.map.createPane("territoryPane");
    this.territoryPane.style.zIndex = "410";
    this.territoryRenderer = L.svg({ pane: "territoryPane", padding: 0.5 });
    this.territoryRenderer.addTo(this.map);
    this.territoryRenderer.on("update", () => this.#updateTerritoryFeatherMask());

    // Pane dos territórios atuais (sutil, sem bloquear cliques)
    this.modernPane = this.map.createPane("modernReferencePane");
    this.modernPane.style.zIndex = "425";
    this.modernPane.style.pointerEvents = "none";
    this.modernPane.style.opacity = String(this.modernOpacity);

    // Pane para nomes serifados dos impérios antigos
    this.territoryLabelPane = this.map.createPane("territoryLabelPane");
    this.territoryLabelPane.style.zIndex = "440";
    this.territoryLabelPane.style.pointerEvents = "none";

    this.modernOverlayLayer = L.layerGroup();
    this.modernBordersLayer = L.layerGroup().addTo(this.modernOverlayLayer);
    this.modernLabelsLayer = L.layerGroup().addTo(this.modernOverlayLayer);
    this.spiderLayer = L.layerGroup().addTo(this.map);
    this.map.on("click zoomstart", () => this.#closeSpiderfy());

    this.layers.territories     = L.layerGroup().addTo(this.map);
    this.layers.territoryLabels = L.layerGroup().addTo(this.map);
    this.layers.tradeRoutes     = L.layerGroup().addTo(this.map);
    this.layers.campaigns       = L.layerGroup().addTo(this.map);
    this.layers.cities          = L.layerGroup().addTo(this.map);

    // Atualiza hierarquia de rótulos e pontos ao alterar o zoom
    this.map.on("zoomend", () => {
      if (this.lastTerritoriesGeo) {
        this.#renderTerritoryLabels(this.lastTerritoriesGeo);
      }
      this.#renderCities(this.lastCities);
      this.#updateTerritoryFeatherMask();
      this.#renderModernLabels();
    });
  }

  toggleModernOverlay(enabled) {
    if (!this.map || !this.modernOverlayLayer) return;

    if (enabled) {
      if (!this.modernLoaded && !this.modernLoading) {
        this.#loadModernOverlay();
      }
      if (!this.map.hasLayer(this.modernOverlayLayer)) {
        this.modernOverlayLayer.addTo(this.map);
      }
    } else if (this.map.hasLayer(this.modernOverlayLayer)) {
      this.map.removeLayer(this.modernOverlayLayer);
    }
  }

  setModernOverlayOpacity(opacity) {
    const clamped = Math.max(0, Math.min(1, Number(opacity)));
    this.modernOpacity = clamped;
    if (this.modernPane) {
      this.modernPane.style.opacity = String(clamped);
    }
  }

  refreshLanguage() {
    if (this.physicalTileLayer && this.map?.attributionControl) {
      const oldAttr = this.physicalTileLayer.options.attribution;
      const nextAttr = i18n.isEnglish()
        ? CONFIG.TILES.physical.attributionEn
        : CONFIG.TILES.physical.attribution;
      if (oldAttr !== nextAttr) {
        this.map.attributionControl.removeAttribution(oldAttr);
        this.physicalTileLayer.options.attribution = nextAttr;
        this.map.attributionControl.addAttribution(nextAttr);
      }
    }

    if (this.cachedModernGeoJson && this.modernOverlayLayer) {
      this.#renderModernOverlayGeoJson(this.cachedModernGeoJson);
    }

    this.lastRenderedEraKey = null;
  }

  async #loadModernOverlay() {
    this.modernLoading = true;
    const { geoJsonUrl } = CONFIG.MODERN_OVERLAY;

    try {
      const response = await fetch(geoJsonUrl);
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const geojson = await response.json();
      this.cachedModernGeoJson = geojson;
      this.#renderModernOverlayGeoJson(geojson);
      this.modernLoaded = true;
    } catch (err) {
      console.warn("[MapEngine] Falha ao carregar o GeoJSON de referência moderna:", err);
      this.modernBordersLayer.clearLayers();
      this.modernLabelsLayer.clearLayers();
      this.modernLoaded = true;
    } finally {
      this.modernLoading = false;
    }
  }

  #renderModernOverlayGeoJson(geojson) {
    const { bounds } = CONFIG.MODERN_OVERLAY;
    const displayLocale = i18n.isEnglish() ? "en" : "pt-BR";
    const regionNames =
      typeof Intl !== "undefined" && Intl.DisplayNames
        ? new Intl.DisplayNames([displayLocale], { type: "region" })
        : null;

    const filteredFeatures = [];
    const countries = [];

    for (const feature of geojson.features || []) {
      const labelPoint = this.#extractLabelPoint(feature, bounds);
      if (!labelPoint) continue;

      filteredFeatures.push(feature);

      const countryName = this.#resolveCountryName(feature.properties || {}, regionNames);
      if (countryName) {
        countries.push({
          name: countryName,
          latLng: labelPoint,
          area: this.#bboxArea(feature.geometry)
        });
      }
    }

    countries.sort((x, y) => y.area - x.area);
    this.modernCountries = countries;

    const bordersLayer = L.geoJSON(
      { type: "FeatureCollection", features: filteredFeatures },
      {
        pane: "modernReferencePane",
        interactive: false,
        style: {
          color: "#3b2c1a",
          weight: 1.1,
          opacity: 0.75,
          dashArray: "4, 5",
          fillOpacity: 0
        }
      }
    );

    this.modernBordersLayer.clearLayers();
    bordersLayer.addTo(this.modernBordersLayer);
    this.#renderModernLabels();
  }

  #bboxArea(geometry) {
    let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
    const walk = c => {
      if (typeof c[0] === "number") {
        if (c[0] < minX) minX = c[0];
        if (c[0] > maxX) maxX = c[0];
        if (c[1] < minY) minY = c[1];
        if (c[1] > maxY) maxY = c[1];
      } else {
        c.forEach(walk);
      }
    };
    if (geometry?.coordinates) walk(geometry.coordinates);
    return Number.isFinite(minX) ? (maxX - minX) * (maxY - minY) : 0;
  }

  // Colisão em espaço de pixels: retângulos centrados em (x, y)
  #boxOf(x, y, w, h, pad = 0) {
    return { x1: x - w / 2 - pad, y1: y - h / 2 - pad, x2: x + w / 2 + pad, y2: y + h / 2 + pad };
  }

  #boxesOverlap(a, b) {
    return a.x1 < b.x2 && a.x2 > b.x1 && a.y1 < b.y2 && a.y2 > b.y1;
  }

  #renderModernLabels() {
    if (!this.map || !this.modernLabelsLayer) return;
    this.modernLabelsLayer.clearLayers();

    const placed = [];
    for (const country of this.modernCountries) {
      const pt = this.map.latLngToLayerPoint(country.latLng);
      const box = this.#boxOf(pt.x, pt.y, country.name.length * 7 + 14, 16, 3);
      if (placed.some(other => this.#boxesOverlap(box, other))) continue;
      placed.push(box);

      L.marker(country.latLng, {
        icon: L.divIcon({
          className: "modern-country-label",
          iconSize: [0, 0],
          html: `<span>${country.name}</span>`
        }),
        interactive: false,
        keyboard: false,
        pane: "modernReferencePane"
      }).addTo(this.modernLabelsLayer);
    }
  }

  #resolveCountryName(props, regionNames) {
    if (i18n.isEnglish()) {
      if (props.NAME_EN || props.name_en) {
        return props.NAME_EN || props.name_en;
      }
    } else if (props.NAME_PT || props.name_pt) {
      return props.NAME_PT || props.name_pt;
    }

    const iso = [props.ISO_A2_EH, props.ISO_A2, props.iso_a2_eh, props.iso_a2].find(
      code => typeof code === "string" && /^[A-Z]{2}$/.test(code)
    );

    if (iso && regionNames) {
      try {
        return regionNames.of(iso);
      } catch {
        // segue para fallback
      }
    }

    return props.ADMIN || props.NAME || props.name || "";
  }

  #extractLabelPoint(feature, bounds) {
    const props = feature.properties || {};
    const labelY = Number(props.LABEL_Y ?? props.label_y);
    const labelX = Number(props.LABEL_X ?? props.label_x);

    if (
      Number.isFinite(labelY) &&
      Number.isFinite(labelX) &&
      labelX >= bounds.minLon &&
      labelX <= bounds.maxLon &&
      labelY >= bounds.minLat &&
      labelY <= bounds.maxLat
    ) {
      return [labelY, labelX];
    }

    const geom = feature.geometry;
    if (!geom) return null;

    const rings =
      geom.type === "Polygon"
        ? [geom.coordinates[0]]
        : geom.type === "MultiPolygon"
          ? geom.coordinates.map(poly => poly[0])
          : [];

    let bestBox = null;
    let bestArea = -1;

    for (const ring of rings) {
      if (!ring?.length) continue;
      let minLon = Infinity;
      let maxLon = -Infinity;
      let minLat = Infinity;
      let maxLat = -Infinity;

      for (const [lon, lat] of ring) {
        if (lon < minLon) minLon = lon;
        if (lon > maxLon) maxLon = lon;
        if (lat < minLat) minLat = lat;
        if (lat > maxLat) maxLat = lat;
      }

      const overlaps =
        maxLon >= bounds.minLon &&
        minLon <= bounds.maxLon &&
        maxLat >= bounds.minLat &&
        minLat <= bounds.maxLat;

      if (!overlaps) continue;
      const area = (maxLon - minLon) * (maxLat - minLat);
      if (area > bestArea) {
        bestArea = area;
        bestBox = { minLon, maxLon, minLat, maxLat };
      }
    }

    if (!bestBox) return null;
    return [
      (bestBox.minLat + bestBox.maxLat) / 2,
      (bestBox.minLon + bestBox.maxLon) / 2
    ];
  }

  render(snapshot) {
    // Otimização de Play: só redesenha polígonos quando a era ou visibilidade muda
    const eraKey = `${snapshot.eraId || "none"}_${snapshot.territories?.features?.length || 0}`;
    if (eraKey !== this.lastRenderedEraKey) {
      this.lastRenderedEraKey = eraKey;
      this.lastTerritoriesGeo = snapshot.territories;
      this.#closeSpiderfy();
      this.#renderTerritories(snapshot.territories);
    }

    this.#renderTradeRoutes(snapshot.tradeRoutes);
    this.#renderCampaigns(snapshot.campaigns);

    this.lastCities = snapshot.cities || [];
    this.#renderCities(this.lastCities);
  }

  #isOnArtificialClipEdge(lonA, latA, lonB, latB) {
    // Detecta segmentos artificiais gerados pelo recorte retangular [-15..52 lon, 21..53 lat]
    const north = latA >= 52.85 && latB >= 52.85;
    const south = latA <= 21.15 && latB <= 21.15;
    const east  = lonA >= 51.85 && lonB >= 51.85;
    const west  = lonA <= -14.85 && lonB <= -14.85;
    return north || south || east || west;
  }

  #extractNaturalBorderSegments(geometry) {
    if (!geometry) return [];
    const polys =
      geometry.type === "Polygon"
        ? [geometry.coordinates]
        : geometry.type === "MultiPolygon"
          ? geometry.coordinates
          : [];

    const polylines = [];
    for (const poly of polys) {
      for (const ring of poly) {
        if (!ring || ring.length < 2) continue;
        let current = [];
        for (let i = 0; i < ring.length - 1; i++) {
          const [lonA, latA] = ring[i];
          const [lonB, latB] = ring[i + 1];
          if (this.#isOnArtificialClipEdge(lonA, latA, lonB, latB)) {
            if (current.length >= 2) polylines.push(current);
            current = [];
          } else {
            if (current.length === 0) current.push([latA, lonA]);
            current.push([latB, lonB]);
          }
        }
        if (current.length >= 2) polylines.push(current);
      }
    }
    return polylines;
  }

  #updateTerritoryFeatherMask() {
    const svg = this.territoryRenderer?._container;
    const rootGroup = this.territoryRenderer?._rootGroup;
    if (!svg || !rootGroup || !this.map) return;

    const NS = "http://www.w3.org/2000/svg";
    let defs = svg.querySelector("defs[data-med-feather='true']");
    if (!defs) {
      defs = document.createElementNS(NS, "defs");
      defs.setAttribute("data-med-feather", "true");
      defs.innerHTML = `
        <linearGradient id="med-fade-x" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="black" />
          <stop offset="8%" stop-color="white" />
          <stop offset="88%" stop-color="white" />
          <stop offset="100%" stop-color="black" />
        </linearGradient>
        <linearGradient id="med-fade-y" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="black" />
          <stop offset="16%" stop-color="white" />
          <stop offset="84%" stop-color="white" />
          <stop offset="100%" stop-color="black" />
        </linearGradient>
        <mask id="med-mask-x" maskUnits="userSpaceOnUse">
          <rect id="med-rect-x" fill="url(#med-fade-x)" />
        </mask>
        <mask id="med-feather-mask" maskUnits="userSpaceOnUse">
          <rect id="med-rect-y" fill="url(#med-fade-y)" mask="url(#med-mask-x)" />
        </mask>
      `;
      svg.insertBefore(defs, svg.firstChild);
    }

    // Coordenadas geográficas da moldura suave: [-14.8..51.8 lon, 21.3..52.5 lat]
    const nw = this.map.latLngToLayerPoint([52.5, -14.8]);
    const se = this.map.latLngToLayerPoint([21.3, 51.8]);
    const x = Math.min(nw.x, se.x);
    const y = Math.min(nw.y, se.y);
    const w = Math.max(1, Math.abs(se.x - nw.x));
    const h = Math.max(1, Math.abs(se.y - nw.y));

    for (const id of ["med-rect-x", "med-rect-y"]) {
      const rect = svg.querySelector(`#${id}`);
      if (rect) {
        rect.setAttribute("x", String(x));
        rect.setAttribute("y", String(y));
        rect.setAttribute("width", String(w));
        rect.setAttribute("height", String(h));
      }
    }

    rootGroup.setAttribute("mask", "url(#med-feather-mask)");
  }

  #renderTerritories(featureCollection) {
    this.layers.territories.clearLayers();
    this.layers.territoryLabels.clearLayers();
    if (!featureCollection?.features?.length) return;

    const geoLayer = L.geoJSON(featureCollection, {
      pane: "territoryPane",
      renderer: this.territoryRenderer,
      style: feature => {
        const color = feature.properties?.cor || CONFIG.COLORS.territoryDefault;
        return {
          stroke: false,
          fillColor: color,
          fillOpacity: 0.3
        };
      },
      onEachFeature: (feature, layer) => {
        const props = feature.properties || {};
        const color = props.cor || CONFIG.COLORS.territoryDefault;
        const displayName = i18n.getName(props) || i18n.t("territoryDefaultTooltip");

        // Desenha apenas as fronteiras reais (ocultando linhas retas artificiais do recorte do mapa)
        const naturalSegments = this.#extractNaturalBorderSegments(feature.geometry);
        let borderLine = null;
        if (naturalSegments.length > 0) {
          borderLine = L.polyline(naturalSegments, {
            pane: "territoryPane",
            renderer: this.territoryRenderer,
            color,
            weight: 1.6,
            opacity: 0.82,
            interactive: false
          });
          borderLine.addTo(this.layers.territories);
        }

        layer.bindTooltip(displayName, { sticky: true });
        layer.on("mouseover", () => {
          layer.setStyle({ fillOpacity: 0.48 });
          borderLine?.setStyle({ weight: 2.4, opacity: 1 });
        });
        layer.on("mouseout", () => {
          geoLayer.resetStyle(layer);
          borderLine?.setStyle({ weight: 1.6, opacity: 0.82 });
        });
        layer.on("click", () => {
          this.#selectEntity({ ...props, tipo: "territorio" });
        });
      }
    });

    geoLayer.addTo(this.layers.territories);
    this.#updateTerritoryFeatherMask();
    this.#renderTerritoryLabels(featureCollection);
  }

  #renderTerritoryLabels(featureCollection) {
    this.layers.territoryLabels.clearLayers();
    if (!featureCollection?.features?.length || !this.map) return;

    const zoom = this.map.getZoom();
    const tierMetrics = {
      "label-tier-major": { cw: 10.8, h: 18 },
      "label-tier-medium": { cw: 8.6, h: 15 },
      "label-tier-minor": { cw: 7.2, h: 13 }
    };

    const sorted = [...featureCollection.features].sort(
      (x, y) => Number(y.properties?.area || 0) - Number(x.properties?.area || 0)
    );
    const placed = [];

    for (const feature of sorted) {
      const props = feature.properties || {};
      const displayName = i18n.getName(props);
      if (!displayName || !Array.isArray(props.centro) || props.centro.length !== 2) continue;

      const area = Number(props.area || 0);
      let minZoom = 7;
      let tierClass = "label-tier-minor";

      if (area >= 22) {
        minZoom = 4;
        tierClass = "label-tier-major";
      } else if (area >= 5.5) {
        minZoom = 5;
        tierClass = "label-tier-medium";
      } else if (area >= 1.2) {
        minZoom = 6;
        tierClass = "label-tier-minor";
      }

      if (zoom < minZoom) continue;

      const latLng = [props.centro[1], props.centro[0]];
      const cleanLabel = displayName.replace(/\s*\([^)]*\)/g, "");

      const m = tierMetrics[tierClass];
      const pt = this.map.latLngToLayerPoint(latLng);
      const box = this.#boxOf(pt.x, pt.y, cleanLabel.length * m.cw + 8, m.h, 3);
      if (placed.some(other => this.#boxesOverlap(box, other))) continue;
      placed.push(box);

      const labelIcon = L.divIcon({
        className: `territory-map-label ${tierClass}`,
        iconSize: [0, 0],
        html: `<span>${cleanLabel}</span>`
      });

      L.marker(latLng, {
        icon: labelIcon,
        interactive: false,
        keyboard: false,
        pane: "territoryLabelPane"
      }).addTo(this.layers.territoryLabels);
    }
  }

  #renderTradeRoutes(routes) {
    this.layers.tradeRoutes.clearLayers();

    routes.forEach(route => {
      if (!route.coordenadas || route.coordenadas.length < 2) return;
      const rawLatLngs = route.coordenadas.map(([lon, lat]) => [lat, lon]);
      const smoothLatLngs = this.#smoothRoute(rawLatLngs);
      const color = CONFIG.COLORS.trade[route.recurso] || CONFIG.COLORS.trade.padrao;
      const routeName = i18n.getName(route);
      const resourceLabel = i18n.getTradeResourceLabel(route.recurso);

      const line = L.polyline(smoothLatLngs, {
        color,
        weight: 2.5,
        opacity: 0.85,
        dashArray: "6, 8",
        className: "animated-trade-line"
      });

      line.bindTooltip(`⚓ ${routeName} · ${resourceLabel}`, { sticky: true });
      line.on("click", () => this.#selectEntity(route));
      line.addTo(this.layers.tradeRoutes);
    });
  }

  #renderCampaigns(campaigns) {
    this.layers.campaigns.clearLayers();

    campaigns.forEach(camp => {
      if (!camp.coordenadas || camp.coordenadas.length < 2) return;
      const rawLatLngs = camp.coordenadas.map(([lon, lat]) => [lat, lon]);
      const smoothLatLngs = this.#smoothRoute(rawLatLngs);
      const color = camp.cor || CONFIG.COLORS.campaign;

      // Sombra discreta para dar destaque de mapa de campanha
      L.polyline(smoothLatLngs, {
        color: "#000000",
        weight: 5.5,
        opacity: 0.35,
        interactive: false
      }).addTo(this.layers.campaigns);

      const campName = i18n.getName(camp);

      const line = L.polyline(smoothLatLngs, {
        color,
        weight: 3.1,
        opacity: 0.94,
        dashArray: "10, 6",
        className: "animated-campaign-line"
      });

      line.bindTooltip(`⚔️ ${campName}`, { sticky: true });
      line.on("click", () => this.#selectEntity(camp));
      line.addTo(this.layers.campaigns);

      const prev = smoothLatLngs[smoothLatLngs.length - 2];
      const end = smoothLatLngs[smoothLatLngs.length - 1];
      const angleDeg = this.#bearingDegrees(prev, end);

      const arrowIcon = L.divIcon({
        className: "campaign-arrow-icon",
        iconSize: [20, 20],
        iconAnchor: [10, 10],
        html: `<svg width="20" height="20" viewBox="0 0 24 24" style="transform: rotate(${angleDeg}deg); filter: drop-shadow(0 2px 3px rgba(0,0,0,0.65));">
                 <polygon points="12,1 22,22 12,16 2,22" fill="${color}" stroke="#fef3c7" stroke-width="1.6"/>
               </svg>`
      });

      const arrowMarker = L.marker(end, { icon: arrowIcon });
      arrowMarker.bindTooltip(`⚔️ ${campName}`);
      arrowMarker.on("click", () => this.#selectEntity(camp));
      arrowMarker.addTo(this.layers.campaigns);
    });
  }

  #pinSymbolHtml(item) {
    if (item.tipo === "batalha") return `<span class="pin-symbol pin-battle">⚔</span>`;
    if (item.tipo === "sitio") return `<span class="pin-symbol pin-site"></span>`;
    if (item.tipo === "monumento") return `<span class="pin-symbol pin-monument">★</span>`;
    return `<span class="pin-symbol pin-city"></span>`;
  }

  #createPinMarker(item, latLng, showLabel) {
    const itemName = i18n.getName(item);
    const modernLoc = i18n.getModernLocation(item);
    const compactClass = showLabel ? "" : " atlas-pin-compact";
    const labelHtml = showLabel ? `<span class="pin-label">${itemName}</span>` : "";

    const icon = L.divIcon({
      className: "atlas-marker-wrapper",
      iconSize: [0, 0],
      html: `<div class="atlas-pin${compactClass}">
               ${this.#pinSymbolHtml(item)}
               ${labelHtml}
             </div>`
    });

    const marker = L.marker(latLng, { icon });
    const typeLabel = i18n.getTypeLabel(item.tipo);
    const tooltipText = modernLoc
      ? `<strong>${itemName}</strong><br/><small>${typeLabel} · ${modernLoc}</small>`
      : `<strong>${itemName}</strong>`;
    marker.bindTooltip(tooltipText, { direction: "top", offset: [0, -14] });
    marker.on("click", () => this.#selectEntity(item));
    return marker;
  }

  #closeSpiderfy() {
    this.spiderLayer?.clearLayers();
  }

  #spiderfy(members, centerLatLng) {
    this.#closeSpiderfy();
    const center = this.map.latLngToLayerPoint(centerLatLng);
    const count = members.length;
    const radius = Math.max(30, Math.min(54, 24 + count * 4));

    members.forEach((entry, index) => {
      const angle = -Math.PI / 2 + (2 * Math.PI * index) / count;
      const target = L.point(
        center.x + Math.cos(angle) * radius,
        center.y + Math.sin(angle) * radius
      );
      const targetLatLng = this.map.layerPointToLatLng(target);

      L.polyline([centerLatLng, targetLatLng], {
        color: "#d9a94e",
        weight: 1.6,
        opacity: 0.85,
        interactive: false
      }).addTo(this.spiderLayer);

      this.#createPinMarker(entry.item, targetLatLng, false)
        .setZIndexOffset(1000)
        .addTo(this.spiderLayer);
    });
  }

  #renderCities(cities) {
    this.layers.cities.clearLayers();
    this.#closeSpiderfy();
    if (!this.map || !cities?.length) return;

    const zoom = this.map.getZoom();
    const radius = zoom <= 6 ? 24 : zoom <= 8 ? 20 : 16;

    const visible = [];
    cities.forEach(item => {
      if (!item.coordenadas || item.coordenadas.length < 2) return;
      const imp = item.importancia ?? 2;

      // Zoom 4: imp 1; zoom 5: imp 1-2; zoom 6+: todos
      const isVisible =
        (zoom <= 4 && imp <= 1) ||
        (zoom === 5 && imp <= 2) ||
        zoom >= 6;
      if (!isVisible) return;

      const showLabel =
        (zoom === 5 && imp === 1) ||
        (zoom === 6 && imp <= 2) ||
        zoom >= 7;

      const [lon, lat] = item.coordenadas;
      visible.push({
        item,
        imp,
        showLabel,
        lat,
        lon,
        pt: this.map.latLngToLayerPoint([lat, lon])
      });
    });

    visible.sort((x, y) => x.imp - y.imp);

    // Agrupamento guloso por proximidade em pixels (semente = mais importante)
    const clusters = [];
    for (const entry of visible) {
      const home = clusters.find(c => c.seed.pt.distanceTo(entry.pt) <= radius);
      if (home) home.members.push(entry);
      else clusters.push({ seed: entry, members: [entry] });
    }

    // Pegadas de todos os marcadores (evita rótulos sobre outros pinos)
    const footprints = clusters.map(c => {
      const lat = c.members.reduce((acc, m) => acc + m.lat, 0) / c.members.length;
      const lon = c.members.reduce((acc, m) => acc + m.lon, 0) / c.members.length;
      c.center = [lat, lon];
      const pt = c.members.length > 1 ? this.map.latLngToLayerPoint(c.center) : c.seed.pt;
      c.pt = pt;
      c.footprint = this.#boxOf(pt.x, pt.y, 22, 22);
      return c.footprint;
    });

    const labelBoxes = [];

    clusters.forEach(cluster => {
      if (cluster.members.length === 1) {
        const { item, showLabel, lat, lon } = cluster.seed;
        let withLabel = showLabel;

        if (withLabel) {
          const name = i18n.getName(item) || "";
          const w = name.length * 6.2 + 16;
          const labelBox = {
            x1: cluster.pt.x - w / 2,
            x2: cluster.pt.x + w / 2,
            y1: cluster.pt.y + 8,
            y2: cluster.pt.y + 28
          };
          const clash =
            labelBoxes.some(b => this.#boxesOverlap(labelBox, b)) ||
            footprints.some(f => f !== cluster.footprint && this.#boxesOverlap(labelBox, f));
          if (clash) withLabel = false;
          else labelBoxes.push(labelBox);
        }

        this.#createPinMarker(item, [lat, lon], withLabel).addTo(this.layers.cities);
        return;
      }

      // Cluster sobreposto: pino dourado com contagem
      const count = cluster.members.length;
      const names = cluster.members.map(m => i18n.getName(m.item));
      const shown = names.slice(0, 4).join(", ");
      const extra = count > 4 ? ` +${count - 4}` : "";

      const marker = L.marker(cluster.center, {
        icon: L.divIcon({
          className: "atlas-marker-wrapper",
          iconSize: [0, 0],
          html: `<div class="atlas-cluster-pin"><span>${count}</span></div>`
        }),
        zIndexOffset: 500
      });
      marker.bindTooltip(`<strong>${shown}${extra}</strong>`, { direction: "top", offset: [0, -16] });
      marker.on("click", ev => {
        if (ev.originalEvent) L.DomEvent.stopPropagation(ev);
        const lats = cluster.members.map(m => m.lat);
        const lons = cluster.members.map(m => m.lon);
        const span = Math.max(
          Math.max(...lats) - Math.min(...lats),
          Math.max(...lons) - Math.min(...lons)
        );
        const currentZoom = this.map.getZoom();
        if (currentZoom < 8 && span > 0.08) {
          this.map.flyTo(cluster.center, Math.min(currentZoom + 2, 9), { duration: 0.7 });
        } else {
          marker.closeTooltip();
          this.#spiderfy(cluster.members, cluster.center);
        }
      });
      marker.addTo(this.layers.cities);
    });
  }

  // Suaviza trajetórias (Chaikin) para linhas de guerra e comércio parecerem arcos de mapa antigo
  #smoothRoute(points) {
    if (points.length < 2) return points;

    if (points.length === 2) {
      const [lat1, lon1] = points[0];
      const [lat2, lon2] = points[1];
      const midLat = (lat1 + lat2) / 2;
      const midLon = (lon1 + lon2) / 2;
      const dLat = lat2 - lat1;
      const dLon = lon2 - lon1;
      const curvePoint = [midLat + dLon * 0.14, midLon - dLat * 0.14];
      return this.#smoothRoute([points[0], curvePoint, points[1]]);
    }

    let current = points;
    for (let iter = 0; iter < 2; iter++) {
      const next = [current[0]];
      for (let i = 0; i < current.length - 1; i++) {
        const [latA, lonA] = current[i];
        const [latB, lonB] = current[i + 1];
        next.push([latA * 0.75 + latB * 0.25, lonA * 0.75 + lonB * 0.25]);
        next.push([latA * 0.25 + latB * 0.75, lonA * 0.25 + lonB * 0.75]);
      }
      next.push(current[current.length - 1]);
      current = next;
    }
    return current;
  }

  #selectEntity(entity) {
    this.map?.eachLayer(layer => layer.closeTooltip?.());
    this.onEntitySelect(entity);
  }

  focusOn(coordenadas, zoom = 7) {
    if (!this.map || !coordenadas) return;

    const point = Array.isArray(coordenadas[0])
      ? coordenadas[Math.floor(coordenadas.length / 2)]
      : coordenadas;

    const [lon, lat] = point;
    if (typeof lat === "number" && typeof lon === "number") {
      const targetZoom = window.innerWidth <= 960 ? Math.min(zoom, 6) : zoom;
      this.map.flyTo([lat, lon], targetZoom, { duration: 0.9 });
    }
  }

  #bearingDegrees([lat1, lon1], [lat2, lon2]) {
    const rad = Math.PI / 180;
    const dLon = (lon2 - lon1) * rad;
    const y = Math.sin(dLon) * Math.cos(lat2 * rad);
    const x =
      Math.cos(lat1 * rad) * Math.sin(lat2 * rad) -
      Math.sin(lat1 * rad) * Math.cos(lat2 * rad) * Math.cos(dLon);
    return (Math.atan2(y, x) * 180) / Math.PI;
  }
}
