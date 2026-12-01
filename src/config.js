export const CONFIG = {
  INITIAL_YEAR: -1200,

  MAP: {
    center: [37.5, 18.0],
    zoom: 5,
    minZoom: 4,
    maxZoom: 10,
    maxBounds: [
      [21.5, -14.5], // Sudoeste (Atlântico / Saara)
      [52.5, 51.0]   // Nordeste (Mar Negro / Cáucaso)
    ]
  },

  TILES: {
    // Mapa físico limpo sem fronteiras modernas + crédito da base histórica
    physical: {
      url: "https://server.arcgisonline.com/ArcGIS/rest/services/World_Physical_Map/MapServer/tile/{z}/{y}/{x}",
      attribution:
        'Tiles &copy; Esri &mdash; US NPS | Fronteiras: <a href="https://github.com/aourednik/historical-basemaps" target="_blank" rel="noopener">historical-basemaps</a> (CC-BY/GPL) &amp; Natural Earth'
    },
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

  // Âncoras da escala não-linear (slider de 0 a 1000) e botões rápidos no rodapé
  TIMELINE_STOPS: [
    { pos: 0,    year: -7000, label: "7000 a.C.", eraId: "neolitico",    eraName: "Neolítico" },
    { pos: 70,   year: -2000, label: "2000 a.C.", eraId: "bronze_medio", eraName: "Bronze Médio" },
    { pos: 145,  year: -1200, label: "1200 a.C.", eraId: "troia",        eraName: "Era de Troia" },
    { pos: 235,  year: -500,  label: "500 a.C.",  eraId: "classica",     eraName: "Grécia Clássica" },
    { pos: 300,  year: -323,  label: "323 a.C.",  eraId: "alexandre",    eraName: "Alexandre" },
    { pos: 370,  year: -200,  label: "200 a.C.",  eraId: "punicas",      eraName: "Guerras Púnicas" },
    { pos: 455,  year: 100,   label: "100 d.C.",  eraId: "imperio_auge", eraName: "Auge de Roma" },
    { pos: 540,  year: 600,   label: "600 d.C.",  eraId: "bizantino",    eraName: "Bizâncio" },
    { pos: 610,  year: 700,   label: "700 d.C.",  eraId: "omiada",       eraName: "Califado Omíada" },
    { pos: 690,  year: 1000,  label: "1000",      eraId: "ano_mil",      eraName: "Al-Andalus & Ano Mil" },
    { pos: 760,  year: 1200,  label: "1200",      eraId: "cruzadas_2",   eraName: "Cruzadas & Portugal" },
    { pos: 835,  year: 1492,  label: "1492",      eraId: "renascimento", eraName: "Renascimento" },
    { pos: 900,  year: 1600,  label: "1600",      eraId: "lepanto",      eraName: "Lepanto & Ibéria" },
    { pos: 955,  year: 1815,  label: "1815",      eraId: "viena",        eraName: "Pós-Napoleão" },
    { pos: 1000, year: 1922,  label: "1922",      eraId: "fim_otomano",  eraName: "Fim Otomano" }
  ],

  // 33 recortes cartográficos século a século (gerados por scripts/build_basemaps.py)
  ERA_GEOJSON_INDEX: [
    { id: "neolitico",       file: "data/eras/-5000.geojson", anoInicio: -7000, anoFim: -3501, eraName: "Neolítico Mediterrâneo" },
    { id: "bronze_antigo",   file: "data/eras/-3000.geojson", anoInicio: -3500, anoFim: -2401, eraName: "Bronze Antigo (Egito & Suméria)" },
    { id: "bronze_medio",    file: "data/eras/-2000.geojson", anoInicio: -2400, anoFim: -1651, eraName: "Bronze Médio (Minoicos & Babilônia)" },
    { id: "bronze_recente",  file: "data/eras/-1500.geojson", anoInicio: -1650, anoFim: -1301, eraName: "Bronze Recente (Hititas & Micenas)" },
    { id: "troia",           file: "data/eras/-1200.geojson", anoInicio: -1300, anoFim: -1101, eraName: "Era de Troia & Colapso do Bronze" },
    { id: "ferro_inicial",   file: "data/eras/-1000.geojson", anoInicio: -1100, anoFim: -801,  eraName: "Idade do Ferro (Fenícios & Tartessos)" },
    { id: "arcaica",         file: "data/eras/-700.geojson",  anoInicio: -800,  anoFim: -581,  eraName: "Expansão Fenícia, Grega & Assíria" },
    { id: "classica",        file: "data/eras/-500.geojson",  anoInicio: -580,  anoFim: -351,  eraName: "Grécia Clássica, Pérsia & Cartago" },
    { id: "alexandre",       file: "data/eras/-323.geojson",  anoInicio: -350,  anoFim: -311,  eraName: "Império de Alexandre, o Grande" },
    { id: "helenistico",     file: "data/eras/-300.geojson",  anoInicio: -310,  anoFim: -241,  eraName: "Reinos Helenísticos (Diádocos)" },
    { id: "punicas",         file: "data/eras/-200.geojson",  anoInicio: -240,  anoFim: -141,  eraName: "Guerras Púnicas & Ascensão Romana" },
    { id: "republica",       file: "data/eras/-100.geojson",  anoInicio: -140,  anoFim: -31,   eraName: "República Romana Tardia" },
    { id: "augusto",         file: "data/eras/-1.geojson",    anoInicio: -30,   anoFim: 50,    eraName: "Império Romano de Augusto" },
    { id: "imperio_auge",    file: "data/eras/100.geojson",   anoInicio: 51,    anoFim: 250,   eraName: "Auge de Roma (Mare Nostrum)" },
    { id: "tetrarquia",      file: "data/eras/300.geojson",   anoInicio: 251,   anoFim: 360,   eraName: "Tetrarquia & Império Sassânida" },
    { id: "divisao_roma",    file: "data/eras/400.geojson",   anoInicio: 361,   anoFim: 460,   eraName: "Divisão do Império Romano" },
    { id: "reinos_germ",     file: "data/eras/500.geojson",   anoInicio: 461,   anoFim: 540,   eraName: "Reinos Germânicos & Bizâncio" },
    { id: "bizantino",       file: "data/eras/600.geojson",   anoInicio: 541,   anoFim: 640,   eraName: "Império Bizantino (Pós-Justiniano)" },
    { id: "omiada",          file: "data/eras/700.geojson",   anoInicio: 641,   anoFim: 755,   eraName: "Califado Omíada & Expansão Islâmica" },
    { id: "carolingio",      file: "data/eras/800.geojson",   anoInicio: 756,   anoFim: 920,   eraName: "Carolíngios, Abássidas & Al-Andalus" },
    { id: "ano_mil",         file: "data/eras/1000.geojson",  anoInicio: 921,   anoFim: 1060,  eraName: "Califado de Córdoba & Fatímidas" },
    { id: "cruzadas_1",      file: "data/eras/1100.geojson",  anoInicio: 1061,  anoFim: 1160,  eraName: "Primeira Cruzada & Almorávidas" },
    { id: "cruzadas_2",      file: "data/eras/1200.geojson",  anoInicio: 1161,  anoFim: 1260,  eraName: "Portugal, Almôadas & Aiúbidas" },
    { id: "mamelucos",       file: "data/eras/1300.geojson",  anoInicio: 1261,  anoFim: 1360,  eraName: "Mamelucos, Aragão & Veneza" },
    { id: "pre_otomano",     file: "data/eras/1400.geojson",  anoInicio: 1361,  anoFim: 1452,  eraName: "Ascensão Otomana & Dinastia de Avis" },
    { id: "renascimento",    file: "data/eras/1492.geojson",  anoInicio: 1453,  anoFim: 1515,  eraName: "Queda de Constantinopla & Navegações" },
    { id: "solimao",         file: "data/eras/1530.geojson",  anoInicio: 1516,  anoFim: 1570,  eraName: "Solimão, o Magnífico & Carlos V" },
    { id: "lepanto",         file: "data/eras/1600.geojson",  anoInicio: 1571,  anoFim: 1660,  eraName: "Pós-Lepanto & União Ibérica" },
    { id: "barroco",         file: "data/eras/1700.geojson",  anoInicio: 1661,  anoFim: 1788,  eraName: "Impérios Barrocos & Veneza" },
    { id: "viena",           file: "data/eras/1815.geojson",  anoInicio: 1789,  anoFim: 1859,  eraName: "Pós-Napoleão (Congresso de Viena)" },
    { id: "nacionalismos",   file: "data/eras/1880.geojson",  anoInicio: 1860,  anoFim: 1910,  eraName: "Itália Unificada & Canal de Suez" },
    { id: "primeira_guerra", file: "data/eras/1914.geojson",  anoInicio: 1911,  anoFim: 1918,  eraName: "Primeira Guerra Mundial" },
    { id: "fim_otomano",     file: "data/eras/1920.geojson",  anoInicio: 1919,  anoFim: 1922,  eraName: "Fim do Império Otomano" }
  ],

  COLORS: {
    city: "#f59e0b",
    archaeological: "#10b981",
    battle: "#ef4444",
    monument: "#38bdf8",
    campaign: "#dc2626",
    trade: {
      graos: "#eab308",
      metais: "#38bdf8",
      especiarias: "#c084fc",
      vinho_azeite: "#84cc16",
      luxo: "#f43f5e",
      padrao: "#f97316"
    },
    territoryDefault: "#6366f1"
  },

  TRADE_RESOURCE_LABELS: {
    graos: "Grãos",
    metais: "Metais",
    especiarias: "Especiarias & Seda",
    vinho_azeite: "Vinho & Azeite",
    luxo: "Luxo, Púrpura & Sal"
  },

  TYPE_LABELS: {
    territorio: "Império / Território",
    cidade: "Cidade Histórica",
    sitio: "Sítio Arqueológico",
    batalha: "Batalha Decisiva",
    monumento: "Monumento & Maravilha",
    campanha_militar: "Campanha Militar",
    rota_comercial: "Rota Comercial"
  },

  WIKI: {
    ptEndpoint: "https://pt.wikipedia.org/api/rest_v1/page/summary/",
    enEndpoint: "https://en.wikipedia.org/api/rest_v1/page/summary/",
    cachePrefix: "atlas_wiki_v2_"
  }
};
