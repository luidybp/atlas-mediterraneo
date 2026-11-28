export const CONFIG = {
  INITIAL_YEAR: -1200,

  MAP: {
    center: [37.5, 19.0],
    zoom: 5,
    minZoom: 4,
    maxZoom: 10,
    maxBounds: [
      [22.0, -14.0], // Sudoeste (Atlântico / Saara)
      [52.0, 50.0]   // Nordeste (Mar Negro / Cáucaso)
    ]
  },

  TILES: {
    // Mapa físico limpo sem fronteiras modernas
    physical: {
      url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Physical_Map/MapServer/tile/{z}/{y}/{x}",
      attribution: "Tiles &copy; Esri &mdash; US National Park Service"
    },
    // Fallback de fronteiras e nomes caso o GeoJSON vetorial não carregue
    modernFallback: {
      url: "https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}",
      attribution: "Boundaries &copy; Esri"
    }
  },

  // Overlay vetorial sutil dos territórios atuais
  MODERN_OVERLAY: {
    geoJsonUrl:
      "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson",
    defaultEnabled: true,
    defaultOpacity: 0.4,
    bounds: {
      minLon: -15,
      maxLon: 52,
      minLat: 20,
      maxLat: 53
    }
  },

  // Âncoras da escala não-linear (slider de 0 a 1000)
  TIMELINE_STOPS: [
    { pos: 0,    year: -7000, label: "7000 a.C.", eraId: "mesolitico",   eraName: "Mesolítico" },
    { pos: 140,  year: -2000, label: "2000 a.C.", eraId: "bronze_medio", eraName: "Bronze Médio" },
    { pos: 280,  year: -1200, label: "1200 a.C.", eraId: "troia",        eraName: "Era de Troia" },
    { pos: 450,  year: -500,  label: "500 a.C.",  eraId: "classica",     eraName: "Grécia Clássica" },
    { pos: 570,  year: -323,  label: "323 a.C.",  eraId: "alexandre",    eraName: "Alexandre, o Grande" },
    { pos: 680,  year: -146,  label: "146 a.C.",  eraId: "republica",    eraName: "Expansão Romana" },
    { pos: 790,  year: 117,   label: "117 d.C.",  eraId: "imperio",      eraName: "Auge de Roma" },
    { pos: 890,  year: 555,   label: "555 d.C.",  eraId: "bizantino",    eraName: "Império Bizantino" },
    { pos: 950,  year: 1453,  label: "1453",      eraId: "otomano",      eraName: "Queda de Constantinopla" },
    { pos: 1000, year: 1922,  label: "1922",      eraId: "moderno",      eraName: "Fim Otomano" }
  ],

  // Mapeamento de arquivos GeoJSON de territórios por intervalo temporal
  ERA_GEOJSON_INDEX: [
    { id: "bronze_medio", file: "data/eras/-2000.geojson", anoInicio: -7000, anoFim: -1501 },
    { id: "troia",        file: "data/eras/-1200.geojson", anoInicio: -1500, anoFim: -801 },
    { id: "classica",     file: "data/eras/-500.geojson",  anoInicio: -800,  anoFim: -351 },
    { id: "alexandre",    file: "data/eras/-323.geojson",  anoInicio: -350,  anoFim: -201 },
    { id: "republica",    file: "data/eras/-146.geojson",  anoInicio: -200,  anoFim: -1 },
    { id: "imperio",      file: "data/eras/117.geojson",   anoInicio: 0,     anoFim: 394 },
    { id: "bizantino",    file: "data/eras/555.geojson",   anoInicio: 395,   anoFim: 1298 },
    { id: "otomano",      file: "data/eras/1453.geojson",  anoInicio: 1299,  anoFim: 1922 }
  ],

  COLORS: {
    city: "#f59e0b",
    archaeological: "#10b981",
    battle: "#ef4444",
    campaign: "#dc2626",
    trade: {
      graos: "#eab308",
      metais: "#38bdf8",
      especiarias: "#c084fc",
      padrao: "#f97316"
    },
    territoryDefault: "#6366f1"
  },

  WIKI: {
    ptEndpoint: "https://pt.wikipedia.org/api/rest_v1/page/summary/",
    enEndpoint: "https://en.wikipedia.org/api/rest_v1/page/summary/",
    cachePrefix: "atlas_wiki_v1_"
  }
};