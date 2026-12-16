"""Curadoria cartográfica completa das 33 eras do Atlas Mediterrâneo:
1. Corrige anacronismos (Egito moderno 1815-1920, Ostrogodos 400/600, Suméria -3000) e os 3 fallbacks finais.
2. Preenche 100% das lacunas em ilhas (Creta, Chipre, Sicília, Sardenha, Córsega, Baleares) e continente
   (Ibéria/Portugal, Magrebe, Gália Sul, Itália, Balcãs, Grécia, Anatólia, Levante, Egito, Líbia)
   usando polígonos com recorte costeiro real (Natural Earth 1:50m) extraídos das próprias eras de referência.
3. Reconstrói data/territories_index.json 100% bilíngue (PT-BR e EN).
"""

import copy
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ERAS_DIR = ROOT_DIR / "data" / "eras"
INDEX_PATH = ROOT_DIR / "data" / "territories_index.json"


def ring_bbox(ring):
    xs = [pt[0] for pt in ring]
    ys = [pt[1] for pt in ring]
    return min(xs), min(ys), max(xs), max(ys)


def ring_area(ring):
    area = 0.0
    n = len(ring)
    for i in range(n - 1):
        area += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return abs(area) / 2.0


def geom_polygons(geom):
    if geom["type"] == "Polygon":
        return [geom["coordinates"]]
    if geom["type"] == "MultiPolygon":
        return geom["coordinates"]
    return []


def polys_to_geom(polys):
    if len(polys) == 1:
        return {"type": "Polygon", "coordinates": copy.deepcopy(polys[0])}
    return {"type": "MultiPolygon", "coordinates": copy.deepcopy(polys)}


def geom_stats(geom):
    polys = geom_polygons(geom)
    total_area = 0.0
    best_area = -1.0
    best_center = [18.0, 37.5]
    for poly in polys:
        outer = poly[0]
        a = ring_area(outer)
        total_area += a
        if a > best_area:
            best_area = a
            x0, y0, x1, y1 = ring_bbox(outer)
            best_center = [round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3)]
    return round(total_area, 3), best_center


def extract_feature_geom(year, nome):
    g = json.loads((ERAS_DIR / f"{year}.geojson").read_text(encoding="utf-8"))
    for f in g["features"]:
        if f["properties"]["nome"] == nome:
            return copy.deepcopy(f["geometry"])
    raise KeyError(f"Feature '{nome}' não encontrada em {year}.geojson")


def extract_largest_part(year, nome, alt_names=()):
    for candidate in (nome, *alt_names):
        try:
            geom = extract_feature_geom(year, candidate)
            polys = geom_polygons(geom)
            largest = max(polys, key=lambda p: ring_area(p[0]))
            return {"type": "Polygon", "coordinates": copy.deepcopy(largest)}
        except KeyError:
            continue
    raise KeyError(f"Feature '{nome}' não encontrada em {year}.geojson")


def extract_parts_in_box(year, nome, box):
    geom = extract_feature_geom(year, nome)
    x0, y0, x1, y1 = box
    matched = []
    for poly in geom_polygons(geom):
        bx0, by0, bx1, by1 = ring_bbox(poly[0])
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        if x0 <= cx <= x1 and y0 <= cy <= y1:
            matched.append(poly)
    if not matched:
        raise ValueError(f"Nenhuma parte de '{nome}' em {year} na caixa {box}")
    return polys_to_geom(matched)


def extract_parts_excluding_boxes(year, nome, excluded_boxes):
    geom = extract_feature_geom(year, nome)
    kept = []
    for poly in geom_polygons(geom):
        bx0, by0, bx1, by1 = ring_bbox(poly[0])
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
        skip = False
        for x0, y0, x1, y1 in excluded_boxes:
            if x0 <= cx <= x1 and y0 <= cy <= y1:
                skip = True
                break
        if not skip:
            kept.append(poly)
    return polys_to_geom(kept)


def merge_geoms(geom_a, geom_b):
    polys = geom_polygons(geom_a) + geom_polygons(geom_b)
    return polys_to_geom(polys)


def load_templates():
    """Carrega geometrias reais (Natural Earth 1:50m) das eras de referência antes de qualquer modificação."""
    return {
        # Ilhas
        "baleares": extract_parts_in_box(1200, "Califado Almôada", (1.0, 38.5, 4.5, 40.5)),
        "creta": extract_parts_in_box(1920, "Reino da Grécia", (23.0, 34.5, 26.8, 36.0)),
        "chipre": extract_feature_geom(-1500, "Reino de Alasiya (Chipre)"),
        "sicilia": extract_feature_geom(1600, "Reino da Sicília"),
        "sardenha": extract_feature_geom(1600, "Sardenha"),
        "corsega": extract_parts_in_box(1600, "Sacro Império Romano-Germânico", (8.2, 41.2, 9.8, 43.2)),

        # Continente (excluindo ilhas já tratadas separadamente)
        "portugal": extract_largest_part(1880, "Reino de Portugal"),
        "espanha": extract_largest_part(1880, "Império Espanhol (Espanha)"),
        "franca": extract_largest_part(1880, "França"),
        "italia_cont": extract_largest_part(1880, "Reino da Itália"),
        "balcas_adriatico": extract_largest_part(1920, "Reino da Iugoslávia"),
        "grecia_cont": extract_parts_excluding_boxes(1880, "Reino da Grécia", [(23.0, 34.5, 26.8, 36.0)]),
        "anatolia_1920": extract_largest_part(1920, "Sultanato Otomano"),
        "anatolia_oeste": extract_feature_geom(-700, "Reino da Lídia"),
        "levante_norte": extract_largest_part(1920, "Mandato Francês da Síria e Líbano"),
        "levante_sul": extract_largest_part(1920, "Mandato Britânico da Palestina"),
        "egito": extract_largest_part(1880, "Egito Antigo", ("Quedivato do Egito",)),
        "libia": extract_largest_part(1920, "Líbia Italiana"),
        "tunisia": extract_largest_part(1920, "Tunísia"),
        "argelia": extract_largest_part(1880, "Argélia Francesa"),
        "marrocos": extract_largest_part(1880, "Marrocos"),
    }


def make_feature(spec, geom, ano_inicio, ano_fim, era_id, z_bg=False):
    area, centro = geom_stats(geom)
    return {
        "type": "Feature",
        "properties": {
            "nome": spec["nome"],
            "nomeEn": spec["nomeEn"],
            "cor": spec["cor"],
            "wikiSlug": spec["wikiSlug"],
            "wikiSlugEn": spec["wikiSlugEn"],
            "resumoLocal": spec["resumoLocal"],
            "resumoLocalEn": spec["resumoLocalEn"],
            "anoInicio": ano_inicio,
            "anoFim": ano_fim,
            "eraId": era_id,
            "centro": spec.get("centro") or centro,
            "area": area,
            "_zBg": z_bg,
        },
        "geometry": geom,
    }


# Catálogo bilíngue de entidades históricas usadas para preencher lacunas
POLITIES = {
    # --- Ilhas Pré-Históricas e Antigas ---
    "talaiotica": {
        "nome": "Cultura Talaiótica (Ilhas Baleares)",
        "nomeEn": "Talaiotic Culture (Balearic Islands)",
        "cor": "#b45309",
        "wikiSlug": "Cultura_talaiótica",
        "wikiSlugEn": "Talaiotic_culture",
        "resumoLocal": "Cultura megalítica e da Idade do Bronze/Ferro em Maiorca e Menorca, célebre pelas torres de pedra (talaiots) e fundibulários.",
        "resumoLocalEn": "Megalithic Bronze and Iron Age culture of Mallorca and Menorca, famous for its stone towers (talaiots) and slingers.",
    },
    "nuragica": {
        "nome": "Civilização Nurágica (Sardenha)",
        "nomeEn": "Nuragic Civilization (Sardinia)",
        "cor": "#0891b2",
        "wikiSlug": "Civilização_nurágica",
        "wikiSlugEn": "Nuragic_civilization",
        "resumoLocal": "Civilização da Idade do Bronze na Sardenha marcada por milhares de torres megalíticas (nuragues) e intensa navegação mediterrânea.",
        "resumoLocalEn": "Bronze Age civilization of Sardinia defined by thousands of megalithic stone towers (nuraghi) and active Mediterranean seafaring.",
    },
    "torreana": {
        "nome": "Cultura Torreana (Córsega)",
        "nomeEn": "Torrean Culture (Corsica)",
        "cor": "#0ea5e9",
        "wikiSlug": "Córsega",
        "wikiSlugEn": "Torrean_civilization",
        "resumoLocal": "Sociedade megalítica e da Idade do Bronze na Córsega, aparentada à civilização nurágica da Sardenha.",
        "resumoLocalEn": "Megalithic and Bronze Age society of Corsica, closely related to the Nuragic civilization of Sardinia.",
    },
    "sicilia_castelluccio": {
        "nome": "Culturas do Bronze da Sicília (Castelluccio)",
        "nomeEn": "Bronze Age Sicily (Castelluccio Culture)",
        "cor": "#c2410c",
        "wikiSlug": "Sicília",
        "wikiSlugEn": "Castelluccio_culture",
        "resumoLocal": "Comunidades agrícolas e metalúrgicas da Sicília pré-clássica conectadas às rotas do Mar Tirreno e do Egeu.",
        "resumoLocalEn": "Early Bronze Age farming and metallurgical communities of Sicily linked to Tyrrhenian and Aegean maritime trade.",
    },
    "sicilia_sicanos": {
        "nome": "Sicanos, Sículos e Élimos (Sicília)",
        "nomeEn": "Sicani, Sicels & Elymians (Sicily)",
        "cor": "#d97706",
        "wikiSlug": "Sículos",
        "wikiSlugEn": "Sicels",
        "resumoLocal": "Povos antigos da Sicília que precederam e conviveram com as colônias fenícias e gregas (Siracusa, Agrigento, Segesta).",
        "resumoLocalEn": "Indigenous peoples of ancient Sicily who preceded and interacted with Phoenician and Greek colonies (Syracuse, Akragas, Segesta).",
    },
    "sicilia_grega_fenicia": {
        "nome": "Colônias Gregas e Fenícias da Sicília",
        "nomeEn": "Greek & Phoenician Sicily",
        "cor": "#2563eb",
        "wikiSlug": "Magna_Grécia",
        "wikiSlugEn": "Sicily_(antiquity)",
        "resumoLocal": "Mosaico de pólis gregas (Siracusa, Gela, Agrigento) no leste e portos fenício-púnicos (Mótia, Palermo) no oeste da ilha.",
        "resumoLocalEn": "Mosaic of Greek poleis (Syracuse, Gela, Akragas) in eastern Sicily and Phoenician-Punic ports (Motya, Palermo) in the west.",
    },
    "creta_neolitica": {
        "nome": "Neolítico de Creta (Cnossos Inicial)",
        "nomeEn": "Neolithic Crete (Early Knossos)",
        "cor": "#0284c7",
        "wikiSlug": "Cnossos",
        "wikiSlugEn": "Knossos",
        "resumoLocal": "Primeiras comunidades agrícolas neolíticas de Creta estabelecidas em Cnossos, precursoras da civilização minoica.",
        "resumoLocalEn": "Earliest Neolithic farming communities of Crete settled at Knossos, precursors to the Minoan civilization.",
    },
    "chipre_neolitico": {
        "nome": "Culturas Neolíticas e Calcolíticas de Chipre",
        "nomeEn": "Neolithic & Chalcolithic Cyprus",
        "cor": "#14b8a6",
        "wikiSlug": "Khirokitia",
        "wikiSlugEn": "Khirokitia",
        "resumoLocal": "Aldeias neolíticas como Khirokitia e primeiros centros metalúrgicos de cobre na ilha de Chipre.",
        "resumoLocalEn": "Neolithic settlements such as Khirokitia and early copper-working communities on the island of Cyprus.",
    },
    "chipre_reinos": {
        "nome": "Reinos de Chipre (Fenícios e Gregos)",
        "nomeEn": "City-Kingdoms of Cyprus (Phoenician & Greek)",
        "cor": "#0d9488",
        "wikiSlug": "História_do_Chipre",
        "wikiSlugEn": "Ten_city-kingdoms_of_Cyprus",
        "resumoLocal": "Cidades-reino cipriotas como Salamina, Kition e Pafos, encruzilhada entre fenícios, gregos e impérios do Oriente Próximo.",
        "resumoLocalEn": "Cypriot city-kingdoms such as Salamis, Kition, and Paphos, crossroads of Phoenician, Greek, and Near Eastern powers.",
    },

    # --- Ibéria & Portugal ---
    "iberia_megalitica": {
        "nome": "Culturas Megalíticas Ibéricas (Portugal & Ibéria)",
        "nomeEn": "Iberian Megalithic Cultures (Portugal & Iberia)",
        "cor": "#a16207",
        "wikiSlug": "Cromeleque_dos_Almendres",
        "wikiSlugEn": "Prehistoric_Iberia",
        "resumoLocal": "Comunidades neolíticas e calcolíticas construtoras de antas, dólmenes e cromeleques no Alentejo, Portugal e Península Ibérica.",
        "resumoLocalEn": "Neolithic and Chalcolithic communities that built dolmens and cromlechs across Portugal and the Iberian Peninsula.",
    },
    "iberia_bronze": {
        "nome": "Cultura de Los Millares e El Argar (Ibéria)",
        "nomeEn": "Los Millares & El Argar Cultures (Iberia)",
        "cor": "#b45309",
        "wikiSlug": "Cultura_de_El_Argar",
        "wikiSlugEn": "Argaric_culture",
        "resumoLocal": "Sociedades fortificadas e metalúrgicas da Idade do Cobre e do Bronze no sul e centro da Península Ibérica.",
        "resumoLocalEn": "Fortified Copper and Bronze Age metallurgical societies of southern and central Iberia.",
    },
    "lusitanos": {
        "nome": "Lusitanos e Cultura Castreja (Portugal)",
        "nomeEn": "Lusitanians & Castro Culture (Portugal)",
        "cor": "#ea580c",
        "wikiSlug": "Lusitanos",
        "wikiSlugEn": "Lusitanians",
        "resumoLocal": "Povos pré-romanos do atual território português (lusitanos, galaicos e cónios), famosos pelas citânias fortificadas e resistência a Roma.",
        "resumoLocalEn": "Pre-Roman peoples of Portugal (Lusitanians, Gallaeci, and Conii), known for fortified hilltop settlements and fierce resistance to Rome.",
    },
    "celtiberos_iberos": {
        "nome": "Celtiberos e Povos Ibéricos",
        "nomeEn": "Celtiberians & Iberian Peoples",
        "cor": "#d97706",
        "wikiSlug": "Celtiberos",
        "wikiSlugEn": "Celtiberians",
        "resumoLocal": "Povos da Península Ibérica (iberos, celtiberos e vetões) em contato comercial e militar com fenícios, gregos, Cartago e Roma.",
        "resumoLocalEn": "Peoples of the Iberian Peninsula (Iberians, Celtiberians, and Vettones) trading and clashing with Phoenicians, Greeks, Carthage, and Rome.",
    },

    # --- Magrebe & Líbia ---
    "magrebe_neolitico": {
        "nome": "Culturas Neolíticas do Magrebe (Proto-Berberes)",
        "nomeEn": "Maghreb Neolithic & Proto-Berber Cultures",
        "cor": "#a16207",
        "wikiSlug": "Cultura_capsiana",
        "wikiSlugEn": "Capsian_culture",
        "resumoLocal": "Populações neolíticas e pastoris do Norte da África (tradição capsiana e proto-berbere), ancestrais dos povos amazigh.",
        "resumoLocalEn": "Neolithic and pastoralist populations of North Africa (Capsian and Proto-Berber traditions), ancestors of the Amazigh peoples.",
    },
    "libia_antiga": {
        "nome": "Povos Líbio-Berberes Antigos",
        "nomeEn": "Ancient Libyans & Proto-Berbers",
        "cor": "#ca8a04",
        "wikiSlug": "Líbios_(antiguidade)",
        "wikiSlugEn": "Ancient_Libya",
        "resumoLocal": "Confederações líbias (Meshwesh, Libu, Garamantes) vizinhas do Egito faraônico e das costas da Tripolitânia e Cirenaica.",
        "resumoLocalEn": "Ancient Libyan confederations (Meshwesh, Libu, Garamantes) bordering Pharaonic Egypt along Tripolitania and Cyrenaica.",
    },
    "reinos_romano_berberes": {
        "nome": "Reinos Romano-Berberes (Mauros e Altava)",
        "nomeEn": "Romano-Berber Kingdoms (Mauri & Altava)",
        "cor": "#b45309",
        "wikiSlug": "Reino_Mauro-Romano",
        "wikiSlugEn": "Mauro-Roman_Kingdom",
        "resumoLocal": "Reinos berberes romanizados (Altava, Aurès e Mauritânia) que governaram Marrocos e Argélia entre o fim dos Vândalos e a chegada Omíada.",
        "resumoLocalEn": "Romanized Berber kingdoms (Altava, Aurès, and Mauretania) ruling Morocco and western Algeria between Vandal/Byzantine rule and the Umayyads.",
    },
    "tripolitania_romana": {
        "nome": "Tripolitânia (Esfera Romana / Numídia)",
        "nomeEn": "Tripolitania (Roman / Numidian Sphere)",
        "cor": "#ca8a04",
        "wikiSlug": "Tripolitânia",
        "wikiSlugEn": "Tripolitania",
        "resumoLocal": "Cidades costeiras púnico-romanas (Léptis Magna, Sabrata e Oea) integradas à esfera de Roma e da Numídia após a queda de Cartago.",
        "resumoLocalEn": "Punic-Roman coastal cities (Leptis Magna, Sabratha, and Oea) within the Roman and Numidian sphere after the fall of Carthage.",
    },

    # --- Gália, Itália, Balcãs, Grécia, Anatólia, Levante, Egito ---
    "galia_sul": {
        "nome": "Gália Meridional (Lígures, Gauleses e Massália)",
        "nomeEn": "Southern Gaul (Ligurians, Gauls & Massalia)",
        "cor": "#16a34a",
        "wikiSlug": "Gália_Narbonense",
        "wikiSlugEn": "Gallia_Narbonensis",
        "resumoLocal": "Território dos povos gauleses e lígures no sul da França em torno do porto grego de Massália (Marselha), antes da conquista romana.",
        "resumoLocalEn": "Gallic and Ligurian territories of southern France surrounding the Greek port of Massalia (Marseille) prior to Roman conquest.",
    },
    "galia_cisalpina": {
        "nome": "Gália Cisalpina (Celtas & Vênetos)",
        "nomeEn": "Cisalpine Gaul (Celts & Veneti)",
        "cor": "#15803d",
        "wikiSlug": "Gália_Cisalpina",
        "wikiSlugEn": "Cisalpine_Gaul",
        "resumoLocal": "Planície do Pó no norte da Itália habitada por tribos celtas (Ínsubres, Boios) e pelos vênetos antes da expansão romana.",
        "resumoLocalEn": "Northern Italy's Po Valley inhabited by Celtic tribes (Insubres, Boii) and the Veneti prior to Roman conquest.",
    },
    "italia_bronze": {
        "nome": "Culturas Neolíticas e do Bronze da Itália",
        "nomeEn": "Neolithic & Bronze Age Italy (Terramare & Apennine)",
        "cor": "#c2410c",
        "wikiSlug": "Cultura_dos_Apeninos",
        "wikiSlugEn": "Apennine_culture",
        "resumoLocal": "Comunidades agrícolas e metalúrgicas da Península Itálica (Apeninos, Terramare e Remedello), precursoras dos etruscos e povos itálicos.",
        "resumoLocalEn": "Agricultural and Bronze Age communities of mainland Italy (Apennine and Terramare cultures), precursors to the Etruscans and Italic peoples.",
    },
    "balcas_neolitico": {
        "nome": "Culturas Neolíticas e do Bronze dos Balcãs",
        "nomeEn": "Balkan Neolithic & Bronze Age Cultures",
        "cor": "#0284c7",
        "wikiSlug": "Cultura_de_Vinča",
        "wikiSlugEn": "Vinča_culture",
        "resumoLocal": "Sociedades agrícolas e metalúrgicas pioneiras nos Balcãs e costa adriática (tradições de Vinča e Cetina).",
        "resumoLocalEn": "Pioneering agricultural and early copper-working societies of the Balkans and Adriatic coast (Vinča and Cetina traditions).",
    },
    "ilirios_adriatico": {
        "nome": "Ilírios (Costa do Adriático)",
        "nomeEn": "Illyrians (Adriatic Coast)",
        "cor": "#0284c7",
        "wikiSlug": "Ilírios",
        "wikiSlugEn": "Illyrians",
        "resumoLocal": "Reinos e tribos ilírias da Dalmácia e Balcãs ocidentais, célebres pela navegação e confrontos com a Macedônia e Roma.",
        "resumoLocalEn": "Illyrian tribes and kingdoms of Dalmatia and the western Balkans, famed for Adriatic seafaring and wars with Macedon and Rome.",
    },
    "grecia_heladica": {
        "nome": "Grécia Heládica (Idade do Bronze)",
        "nomeEn": "Helladic Greece (Early & Middle Bronze Age)",
        "cor": "#2563eb",
        "wikiSlug": "Período_heládico",
        "wikiSlugEn": "Helladic_chronology",
        "resumoLocal": "Comunidades da Idade do Bronze na Grécia continental (Lerna, Tebas, Orcomeno) que precederam a civilização micênica.",
        "resumoLocalEn": "Early and Middle Bronze Age communities of mainland Greece (Lerna, Thebes, Orchomenus) preceding Mycenaean civilization.",
    },
    "anatolia_neolitica": {
        "nome": "Neolítico da Anatólia (Çatalhöyük)",
        "nomeEn": "Anatolian Neolithic (Çatalhöyük)",
        "cor": "#b45309",
        "wikiSlug": "Çatalhöyük",
        "wikiSlugEn": "Çatalhöyük",
        "resumoLocal": "Um dos berços da agricultura e da vida urbana no Mediterrâneo Oriental, centrado em Çatalhöyük e nos vales anatólio-egeus.",
        "resumoLocalEn": "One of the earliest cradles of agriculture and urban life in the Eastern Mediterranean, centered on Çatalhöyük and western Anatolia.",
    },
    "anatolia_bronze": {
        "nome": "Bronze Antigo Anatólio (Troia & Hatti)",
        "nomeEn": "Early Bronze Age Anatolia (Troy & Hatti)",
        "cor": "#92400e",
        "wikiSlug": "Hatis",
        "wikiSlugEn": "Hattians",
        "resumoLocal": "Principados metalúrgicos da Anatólia (Troia I–II, Alaca Höyük e Hatti), predecessores diretos do Império Hitita.",
        "resumoLocalEn": "Early Bronze Age metallurgical principalities of Anatolia (Troy I–II, Alaca Höyük, and Hatti), predecessors of the Hittite Empire.",
    },
    "galacia_capadocia": {
        "nome": "Reinos da Galácia e Capadócia (Anatólia Central)",
        "nomeEn": "Galatia & Cappadocia (Central Anatolia)",
        "cor": "#b45309",
        "wikiSlug": "Galácia",
        "wikiSlugEn": "Galatia",
        "resumoLocal": "Reinos anatólio-celtas e helenísticos do planalto central da Anatólia, entre Pérgamo, o Ponto, os Selêucidas e Roma.",
        "resumoLocalEn": "Celtic-Anatolian and Hellenistic kingdoms of central Anatolia positioned between Pergamon, Pontus, the Seleucids, and Rome.",
    },
    "egito_delta_neolitico": {
        "nome": "Neolítico do Delta do Nilo (Merimde & Faium)",
        "nomeEn": "Nile Delta Neolithic (Merimde & Faiyum)",
        "cor": "#d97706",
        "wikiSlug": "Cultura_de_Merimde",
        "wikiSlugEn": "Merimde_culture",
        "resumoLocal": "Primeiras aldeias agrícolas do Baixo Egito e do oásis de Faium, precursoras do Egito Pré-Dinástico.",
        "resumoLocalEn": "Earliest agricultural villages of Lower Egypt and the Faiyum oasis, precursors to Predynastic Egypt.",
    },
    "levante_canaa_egito": {
        "nome": "Canaã (Cidades-Estado do Levante)",
        "nomeEn": "Canaan (Levantine City-States)",
        "cor": "#0d9488",
        "wikiSlug": "Canaã",
        "wikiSlugEn": "Canaan",
        "resumoLocal": "Rede de cidades cananeias (Megido, Hazor, Jerusalém, Biblos, Ugarit) na zona de disputa entre Egito Novo e Império Hitita.",
        "resumoLocalEn": "Network of Canaanite city-states (Megiddo, Hazor, Jerusalem, Byblos, Ugarit) contested between New Kingdom Egypt and the Hittites.",
    },
}

# Regras de atribuição das Ilhas Baleares por ano:
# "merge:<NomeExistente>" mescla ao polígono da potência já existente na era;
# caso contrário, usa a chave de POLITIES para criar uma feição própria.
BALEARES_OWNER = {
    -5000: "talaiotica",
    -3000: "talaiotica",
    -2000: "talaiotica",
    -1500: "talaiotica",
    -1200: "talaiotica",
    -1000: "talaiotica",
    -700: "talaiotica",
    -500: "merge:Império Cartaginês",
    -323: "merge:Império Cartaginês",
    -300: "merge:Império Cartaginês",
    -200: "merge:Império Cartaginês",
    -100: "merge:República Romana",
    -1: "merge:Império Romano",
    100: "merge:Império Romano",
    300: "merge:Império Romano (Itália e África — Maximiano)",
    400: "merge:Império Romano do Ocidente",
    500: "merge:Reino Vândalo (Cartago)",
    600: "merge:Império Romano do Oriente (Bizantino)",
    700: "merge:Império Bizantino",
    800: "merge:Emirado de Córdoba (Al-Andalus)",
    1300: "merge:Coroa de Aragão",
    1400: "merge:Coroa de Aragão",
    1492: "merge:Coroa de Aragão",
    1530: "merge:Império Espanhol (Espanha)",
    1600: "merge:Império Espanhol (Espanha)",
    1700: "merge:Império Espanhol (Espanha)",
    1815: "merge:Império Espanhol (Espanha)",
    1880: "merge:Império Espanhol (Espanha)",
    1914: "merge:Império Espanhol (Espanha)",
    1920: "merge:Império Espanhol (Espanha)",
}


def apply_anachronism_and_fallback_fixes(year, features):
    fixed = []
    for feat in features:
        p = feat["properties"]
        nome = p["nome"]

        # 1. Egito moderno (1815, 1880, 1914, 1920)
        if nome == "Egito Antigo" and year == 1815:
            p.update({
                "nome": "Egito de Muhammad Ali (Otomano)",
                "nomeEn": "Muhammad Ali's Egypt (Ottoman)",
                "wikiSlug": "Maomé_Ali_do_Egito",
                "wikiSlugEn": "Muhammad_Ali_dynasty",
                "resumoLocal": "Egito modernizado sob o paxá Muhammad Ali, formalmente província otomana mas de fato autônomo no Mediterrâneo Oriental.",
                "resumoLocalEn": "Modernizing Egypt under Pasha Muhammad Ali, nominally an Ottoman province yet effectively autonomous in the Eastern Mediterranean.",
            })
        elif nome == "Egito Antigo" and year == 1880:
            p.update({
                "nome": "Quedivato do Egito",
                "nomeEn": "Khedivate of Egypt",
                "wikiSlug": "Quedivato_do_Egito",
                "wikiSlugEn": "Khedivate_of_Egypt",
                "resumoLocal": "Estado autônomo sob a dinastia de Muhammad Ali, eixo estratégico mundial após a abertura do Canal de Suez (1869).",
                "resumoLocalEn": "Autonomous state under the Muhammad Ali dynasty, global maritime chokepoint following the opening of the Suez Canal (1869).",
            })
        elif nome == "Egito Antigo" and year == 1914:
            p.update({
                "nome": "Sultanato do Egito (Protetorado Britânico)",
                "nomeEn": "Sultanate of Egypt (British Protectorate)",
                "wikiSlug": "Sultanato_do_Egito",
                "wikiSlugEn": "Sultanate_of_Egypt",
                "resumoLocal": "Protetorado britânico proclamado em 1914 para assegurar o Canal de Suez e servir de base aliada na 1ª Guerra Mundial.",
                "resumoLocalEn": "British protectorate proclaimed in 1914 to secure the Suez Canal and serve as a major Allied base during World War I.",
            })
        elif nome == "Egito Antigo" and year == 1920:
            p.update({
                "nome": "Reino do Egito (Independência 1922)",
                "nomeEn": "Kingdom of Egypt (1922 Independence)",
                "wikiSlug": "Reino_do_Egito",
                "wikiSlugEn": "Kingdom_of_Egypt",
                "resumoLocal": "Egito no pós-Primeira Guerra Mundial, rumo à declaração formal de independência em 1922.",
                "resumoLocalEn": "Post-World War I Egypt transitioning toward its formal declaration of independence in 1922.",
            })

        # 2. Ostrogodos fora de época (400 e 600)
        elif nome == "Reino Ostrogodo (Itália)" and year == 400:
            p.update({
                "nome": "Ostrogodos (Mar Negro e Panônia)",
                "nomeEn": "Ostrogoths (Black Sea & Pannonia)",
                "wikiSlug": "Ostrogodos",
                "wikiSlugEn": "Ostrogoths",
                "resumoLocal": "Confederação gótica oriental nas estepes do Mar Negro e Panônia sob pressão huna, antes de migrar para a Itália em 489.",
                "resumoLocalEn": "Eastern Gothic confederation on the Black Sea steppes and Pannonia under Hunnic pressure, prior to entering Italy in 489.",
            })
        elif nome == "Reino Ostrogodo (Itália)" and year == 600:
            # Artefato anacrônico nos Alpes austríacos pós-553 — remover
            continue

        # 3. Suméria em -3000 (antes de Ur III)
        elif nome == "Terceira Dinastia de Ur (Suméria)" and year == -3000:
            p.update({
                "nome": "Cidades-Estado Sumérias (Uruk & Ur)",
                "nomeEn": "Sumerian City-States (Uruk & Ur)",
                "wikiSlug": "Suméria",
                "wikiSlugEn": "Sumer",
                "resumoLocal": "Berço da escrita cuneiforme e das primeiras cidades-estado da Mesopotâmia meridional (Uruk, Ur, Lagash, Eridu).",
                "resumoLocalEn": "Cradle of cuneiform writing and the earliest city-states of southern Mesopotamia (Uruk, Ur, Lagash, Eridu).",
            })

        # 4. Curadoria dos 3 últimos fallbacks italianos
        elif nome == "Boii":
            p.update({
                "nome": "Boios (Gália Cisalpina)",
                "nomeEn": "Boii (Cisalpine Gaul)",
                "cor": "#15803d",
                "wikiSlug": "Boios",
                "wikiSlugEn": "Boii",
                "resumoLocal": "Tribo celta estabelecida no norte da Itália (atual Emília-Romanha/Bolonha), rival da República Romana.",
                "resumoLocalEn": "Celtic tribe settled in northern Italy (modern Emilia-Romagna/Bologna), frequent adversary of the Roman Republic.",
            })
        elif nome == "Pontremoli":
            p.update({
                "nome": "Pontremoli (Toscana)",
                "nomeEn": "Pontremoli (Tuscany)",
                "cor": "#0891b2",
                "wikiSlug": "Pontremoli",
                "wikiSlugEn": "Pontremoli",
                "resumoLocal": "Principado estratégico na passagem dos Apeninos entre a Toscana, a Ligúria e o Ducado de Parma.",
                "resumoLocalEn": "Strategic Apennine pass principality linking Tuscany, Liguria, and the Duchy of Parma.",
            })
        elif nome == "Massa":
            p.update({
                "nome": "Ducado de Massa e Carrara",
                "nomeEn": "Duchy of Massa and Carrara",
                "cor": "#0284c7",
                "wikiSlug": "Ducado_de_Massa_e_Carrara",
                "wikiSlugEn": "Duchy_of_Massa_and_Carrara",
                "resumoLocal": "Pequeno ducado costeiro da Toscana célebre pelas pedreiras de mármore branco de Carrara.",
                "resumoLocalEn": "Small coastal Tuscan duchy famed for the white marble quarries of Carrara.",
            })

        fixed.append(feat)
    return fixed


def merge_into_existing(features, target_nome, extra_geom):
    for feat in features:
        if feat["properties"]["nome"] == target_nome:
            feat["geometry"] = merge_geoms(feat["geometry"], extra_geom)
            area, _ = geom_stats(feat["geometry"])
            feat["properties"]["area"] = area
            return True
    return False


def add_polity_if_missing(features, polity_key, geom, ano_inicio, ano_fim, era_id, z_bg=False):
    spec = POLITIES[polity_key]
    for feat in features:
        if feat["properties"]["nome"] == spec["nome"]:
            feat["geometry"] = merge_geoms(feat["geometry"], geom)
            area, _ = geom_stats(feat["geometry"])
            feat["properties"]["area"] = area
            return
    features.append(make_feature(spec, geom, ano_inicio, ano_fim, era_id, z_bg=z_bg))


def fill_gaps_for_year(year, features, tpl, ano_inicio, ano_fim, era_id):
    anatolia_full = merge_geoms(tpl["anatolia_1920"], tpl["anatolia_oeste"])

    # --- 1. Ilhas Baleares ---
    bal_rule = BALEARES_OWNER.get(year)
    if bal_rule:
        if bal_rule.startswith("merge:"):
            target = bal_rule.split("merge:", 1)[1]
            if not merge_into_existing(features, target, tpl["baleares"]):
                # Fallback se nome diferir (ex.: Império Bizantino vs Império Romano do Oriente)
                if not merge_into_existing(features, "Império Romano do Oriente (Bizantino)", tpl["baleares"]):
                    add_polity_if_missing(features, "talaiotica", tpl["baleares"], ano_inicio, ano_fim, era_id)
        else:
            add_polity_if_missing(features, bal_rule, tpl["baleares"], ano_inicio, ano_fim, era_id)

    # --- 2. Creta em 1492, 1914 e -5000 ---
    if year == 1492:
        merge_into_existing(features, "República de Veneza", tpl["creta"])
    elif year == 1914:
        merge_into_existing(features, "Reino da Grécia", tpl["creta"])
    elif year == -5000:
        add_polity_if_missing(features, "creta_neolitica", tpl["creta"], ano_inicio, ano_fim, era_id)

    # --- 3. Chipre em -5000, -3000, -2000, -1000, -700, -500 ---
    if year in (-5000, -3000, -2000):
        add_polity_if_missing(features, "chipre_neolitico", tpl["chipre"], ano_inicio, ano_fim, era_id)
    elif year in (-1000, -700):
        add_polity_if_missing(features, "chipre_reinos", tpl["chipre"], ano_inicio, ano_fim, era_id)
    elif year == -500:
        merge_into_existing(features, "Império Persa Aquemênida", tpl["chipre"])

    # --- 4. Sicília, Sardenha e Córsega na Pré-História / Bronze / Ferro ---
    if year in (-3000, -2000):
        add_polity_if_missing(features, "sicilia_castelluccio", tpl["sicilia"], ano_inicio, ano_fim, era_id)
    elif year in (-1500, -1200, -1000):
        add_polity_if_missing(features, "sicilia_sicanos", tpl["sicilia"], ano_inicio, ano_fim, era_id)
    elif year == -700:
        add_polity_if_missing(features, "sicilia_grega_fenicia", tpl["sicilia"], ano_inicio, ano_fim, era_id)

    if year in (-3000, -1500, -1200, -1000, -700):
        add_polity_if_missing(features, "nuragica", tpl["sardenha"], ano_inicio, ano_fim, era_id)
    if year in (-3000, -2000, -1500, -1200, -1000, -700):
        add_polity_if_missing(features, "torreana", tpl["corsega"], ano_inicio, ano_fim, era_id)

    # --- 5. Lacunas Continentais por Era ---
    if year == -5000:
        add_polity_if_missing(features, "iberia_megalitica", merge_geoms(tpl["portugal"], tpl["espanha"]), ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "anatolia_neolitica", anatolia_full, ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "egito_delta_neolitico", tpl["egito"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "libia_antiga", tpl["libia"], ano_inicio, ano_fim, era_id, z_bg=True)
        maghreb = merge_geoms(merge_geoms(tpl["marrocos"], tpl["argelia"]), tpl["tunisia"])
        add_polity_if_missing(features, "magrebe_neolitico", maghreb, ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == -3000:
        add_polity_if_missing(features, "iberia_megalitica", tpl["portugal"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "iberia_bronze", tpl["espanha"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galia_sul", tpl["franca"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "italia_bronze", tpl["italia_cont"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "balcas_neolitico", tpl["balcas_adriatico"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "grecia_heladica", tpl["grecia_cont"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "anatolia_bronze", anatolia_full, ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "levante_canaa_egito", tpl["levante_norte"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "libia_antiga", tpl["libia"], ano_inicio, ano_fim, era_id, z_bg=True)
        maghreb = merge_geoms(merge_geoms(tpl["marrocos"], tpl["argelia"]), tpl["tunisia"])
        add_polity_if_missing(features, "magrebe_neolitico", maghreb, ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == -2000:
        add_polity_if_missing(features, "iberia_megalitica", tpl["portugal"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "iberia_bronze", tpl["espanha"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "italia_bronze", tpl["italia_cont"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "balcas_neolitico", tpl["balcas_adriatico"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "grecia_heladica", tpl["grecia_cont"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "levante_canaa_egito", tpl["levante_norte"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year in (-1500, -1200):
        add_polity_if_missing(features, "levante_canaa_egito", tpl["levante_sul"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == -500:
        add_polity_if_missing(features, "lusitanos", tpl["portugal"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "celtiberos_iberos", tpl["espanha"], ano_inicio, ano_fim, era_id, z_bg=True)
        # Em -500 a República Romana existe mas o Lácio é muito pequeno; adiciona povos itálicos de fundo sob Roma/Etruscos/Sabinos
        merge_into_existing(features, "República Romana", {
            "type": "Polygon",
            "coordinates": [[[12.15, 41.35], [13.25, 41.35], [13.25, 42.15], [12.15, 42.15], [12.15, 41.35]]]
        })

    elif year in (-323, -300):
        add_polity_if_missing(features, "lusitanos", tpl["portugal"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "celtiberos_iberos", tpl["espanha"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galia_sul", tpl["franca"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galia_cisalpina", tpl["italia_cont"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "ilirios_adriatico", tpl["balcas_adriatico"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == -200:
        add_polity_if_missing(features, "lusitanos", tpl["portugal"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "celtiberos_iberos", tpl["espanha"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galia_sul", tpl["franca"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "ilirios_adriatico", tpl["balcas_adriatico"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galacia_capadocia", tpl["anatolia_1920"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == -100:
        add_polity_if_missing(features, "ilirios_adriatico", tpl["balcas_adriatico"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "galacia_capadocia", tpl["anatolia_1920"], ano_inicio, ano_fim, era_id, z_bg=True)
        add_polity_if_missing(features, "tripolitania_romana", tpl["libia"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == 500:
        add_polity_if_missing(features, "reinos_romano_berberes", tpl["marrocos"], ano_inicio, ano_fim, era_id, z_bg=True)

    elif year == 600:
        add_polity_if_missing(
            features,
            "reinos_romano_berberes",
            merge_geoms(tpl["marrocos"], tpl["argelia"]),
            ano_inicio,
            ano_fim,
            era_id,
            z_bg=True,
        )


def main():
    tpl = load_templates()
    era_files = sorted(ERAS_DIR.glob("*.geojson"), key=lambda p: int(p.stem))
    global_index = {}

    for ef in era_files:
        year = int(ef.stem)
        data = json.loads(ef.read_text(encoding="utf-8"))
        feats = data.get("features", [])
        if not feats:
            continue

        sample_props = feats[0]["properties"]
        ano_inicio = sample_props["anoInicio"]
        ano_fim = sample_props["anoFim"]
        era_id = sample_props["eraId"]

        feats = apply_anachronism_and_fallback_fixes(year, feats)
        fill_gaps_for_year(year, feats, tpl, ano_inicio, ano_fim, era_id)

        # Ordena: horizontes de fundo (_zBg=True) primeiro (embaixo), depois do maior para o menor
        feats.sort(key=lambda ft: (0 if ft["properties"].get("_zBg") else 1, -float(ft["properties"].get("area") or 0)))
        for ft in feats:
            ft["properties"].pop("_zBg", None)

        data["features"] = feats
        ef.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

        for ft in feats:
            p = ft["properties"]
            nome = p["nome"]
            area = float(p.get("area") or 0)
            if nome not in global_index:
                global_index[nome] = {
                    "nome": p["nome"],
                    "nomeEn": p["nomeEn"],
                    "tipo": "territorio",
                    "cor": p["cor"],
                    "wikiSlug": p["wikiSlug"],
                    "wikiSlugEn": p["wikiSlugEn"],
                    "resumoLocal": p["resumoLocal"],
                    "resumoLocalEn": p["resumoLocalEn"],
                    "anoInicio": p["anoInicio"],
                    "anoFim": p["anoFim"],
                    "anoDestaque": year,
                    "peakArea": area,
                    "coordenadas": p["centro"],
                }
            else:
                entry = global_index[nome]
                entry["anoInicio"] = min(entry["anoInicio"], p["anoInicio"])
                entry["anoFim"] = max(entry["anoFim"], p["anoFim"])
                if area > entry["peakArea"]:
                    entry["peakArea"] = area
                    entry["anoDestaque"] = year
                    entry["coordenadas"] = p["centro"]

    index_list = sorted(global_index.values(), key=lambda x: (-x["peakArea"], x["nome"]))
    for item in index_list:
        item.pop("peakArea", None)

    INDEX_PATH.write_text(
        json.dumps(index_list, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Curadoria concluída! Total de territórios únicos no índice: {len(index_list)}")


if __name__ == "__main__":
    main()
