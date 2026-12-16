#!/usr/bin/env python3
"""Apply complete bilingual English metadata (nomeEn, resumoLocalEn)
to data/territories_index.json and all GeoJSON files in data/eras/*.geojson.

Preserves all existing properties, geometries, coordinates, colors, dates,
nome, resumoLocal, wikiSlug, and wikiSlugEn identically.
"""

import json
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ERAS_DIR = ROOT_DIR / "data" / "eras"
INDEX_PATH = ROOT_DIR / "data" / "territories_index.json"

FALLBACK_PT_PREFIX = "Entidade histórica registrada na base cartográfica ("

# ---------------------------------------------------------------------------
# 1. Complete Portuguese `nome` -> historiographical English `nomeEn` (388)
#    Note: Map labels strip parenthetical qualifiers via `.replace(/\s*\([^)]*\)/g, "")`,
#    so every `nomeEn` keeps its primary label clean when parentheses are removed.
# ---------------------------------------------------------------------------
NOME_EN_MAP = {
    # --- Curated Mediterranean, European, Near Eastern & African Polities (293) ---
    "Alamanos": "Alemanni",
    "Alanos": "Alans",
    "Albânia": "Albania",
    "Albânia Caucasiana": "Caucasian Albania",
    "Alemanha": "Germany",
    "Argélia": "Algeria",
    "Argélia Francesa": "French Algeria",
    "Arrã": "Arran",
    "Arábia": "Arabia",
    "Beilicato de Aidim": "Beylik of Aydin",
    "Beilicato de Túnis": "Beylik of Tunis",
    "Blêmios (Deserto Oriental)": "Blemmyes (Eastern Desert)",
    "Borgonha": "Kingdom of Burgundy",
    "Bulgária": "Bulgaria",
    "Burgúndios": "Burgundians",
    "Bélgica": "Belgium",
    "Bósnia e Herzegovina": "Bosnia and Herzegovina",
    "Búlgaros": "Bulgars",
    "Búlgaros do Danúbio": "Danube Bulgars",
    "Califado Abássida": "Abbasid Caliphate",
    "Califado Almôada": "Almohad Caliphate",
    "Califado Fatímida": "Fatimid Caliphate",
    "Califado Omíada": "Umayyad Caliphate",
    "Califado de Córdoba (Al-Andalus)": "Caliphate of Córdoba (Al-Andalus)",
    "Canato Avar": "Avar Khaganate",
    "Canato Cazar": "Khazar Khaganate",
    "Canato da Crimeia": "Crimean Khanate",
    "Canatos Cumanos": "Cuman Khanates",
    "Canaã (Cidades Cananeias)": "Canaan (Canaanite City-States)",
    "Catar": "Qatar",
    "Caçadores-Coletores": "Hunter-Gatherers",
    "Celtiberos e Povos Ibéricos": "Celtiberians and Iberian Peoples",
    "Cidades Fenícias e Reinos do Levante": "Phoenician Cities and Levantine Kingdoms",
    "Cidades-Estado Fenícias": "Phoenician City-States",
    "Cidades-Estado Gregas": "Greek City-States",
    "Cimérios": "Cimmerians",
    "Cirenaica": "Cyrenaica",
    "Citas (Mar Negro)": "Scythians (Black Sea)",
    "Civilização Cicládica": "Cycladic Civilization",
    "Civilização Etrusca": "Etruscan Civilization",
    "Civilização Minoica (Creta)": "Minoan Civilization (Crete)",
    "Comunidades Ibaditas (Magrebe)": "Ibadi Communities (Maghreb)",
    "Condado Normando da Sicília": "Norman County of Sicily",
    "Condado de Toulouse (Occitânia)": "County of Toulouse (Occitania)",
    "Confederação Aq Qoyunlu": "Aq Qoyunlu Confederation",
    "Confederação Barguata": "Barghawata Confederation",
    "Confederação Cumana-Quipchaque": "Cuman-Kipchak Confederation",
    "Confederação Suíça": "Old Swiss Confederacy",
    "Coroa de Aragão": "Crown of Aragon",
    "Creta": "Crete",
    "Croácia": "Kingdom of Croatia",
    "Cultura Campaniforme": "Bell Beaker Culture",
    "Cultura Ghassuliana (Levante)": "Ghassulian Culture (Levant)",
    "Cultura Lusaciana": "Lusatian Culture",
    "Cultura Masuriana Ocidental": "Western Masurian Culture",
    "Cultura Masuriana Oriental": "Eastern Masurian Culture",
    "Cultura Proto-Cita": "Proto-Scythian Culture",
    "Cultura Yamnaya": "Yamnaya Culture",
    "Cultura da Cerâmica Cardial": "Cardial Ware Culture",
    "Cultura da Cerâmica Estriada": "Brushed Pottery Culture",
    "Cultura das Catacumbas": "Catacomb Culture",
    "Cultura de Amuq (Levante)": "Amuq Culture (Levant)",
    "Cultura de Chernoles": "Chernoles Culture",
    "Cultura de Dimini (Tessália)": "Dimini Culture (Thessaly)",
    "Cultura de La Almagra": "La Almagra Culture",
    "Cultura de La Tène (Celtas)": "La Tène Culture (Celts)",
    "Cultura de Milograd": "Milograd Culture",
    "Cultura de Nacada (Pré-Dinástico)": "Naqada Culture (Predynastic Egypt)",
    "Cultura de Stentinello": "Stentinello Culture",
    "Cultura de Únětice": "Únětice Culture",
    "Cultura dos Campos de Urnas": "Urnfield Culture",
    "Cultura dos Vasos Funiliformes": "Funnelbeaker Culture",
    "Culturas Neolíticas/Ferro do Leste": "Eastern European Farming Cultures",
    "Culturas da Idade do Ferro (Europa Oriental)": "Iron Age Cultures (Eastern Europe)",
    "Czarado da Rússia (Moscóvia)": "Tsardom of Russia (Muscovy)",
    "Córsega": "Corsica",
    "Dinastia Idríssida (Marrocos)": "Idrisid Dynasty (Morocco)",
    "Ducado da Bretanha": "Duchy of Brittany",
    "Ducado da Vascônia (Bascos)": "Duchy of Vasconia (Basques)",
    "Ducado de Benevento": "Duchy of Benevento",
    "Ducado de Milão": "Duchy of Milan",
    "Ducado de Módena": "Duchy of Modena",
    "Ducado de Parma": "Duchy of Parma",
    "Ducado de Saboia": "Duchy of Savoy",
    "Ducados Lombardos": "Lombard Duchies",
    "Dácios": "Dacians",
    "Egito Antigo": "Ancient Egypt",
    "Egito Ptolemaico": "Ptolemaic Egypt",
    "Emirado Aglábida (Ifríquia)": "Aghlabid Emirate (Ifriqiya)",
    "Emirado Nacérida de Granada": "Nasrid Emirate of Granada",
    "Emirado da Sicília": "Emirate of Sicily",
    "Emirado de Córdoba (Al-Andalus)": "Emirate of Córdoba (Al-Andalus)",
    "Emirado de Tiflis": "Emirate of Tbilisi",
    "Emirados Buídas": "Buyid Emirates",
    "Estados Papais": "Papal States",
    "França": "France",
    "Godos": "Goths",
    "Grão-Ducado da Toscana": "Grand Duchy of Tuscany",
    "Grão-Ducado de Baden": "Grand Duchy of Baden",
    "Grécia Micênica (Aqueus)": "Mycenaean Greece (Achaeans)",
    "Guanches (Ilhas Canárias)": "Guanches (Canary Islands)",
    "Gépidas": "Gepids",
    "Hejaz (Arábia Ocidental)": "Hejaz (Western Arabia)",
    "Horda de Ouro": "Golden Horde",
    "Hunos": "Huns",
    "Idade do Bronze Europeia": "European Bronze Age Cultures",
    "Ilcanato (Mongóis da Pérsia)": "Ilkhanate (Mongol Persia)",
    "Ilírios": "Illyrians",
    "Império Alemão": "German Empire",
    "Império Almorávida": "Almoravid Empire",
    "Império Angevino": "Angevin Empire",
    "Império Assírio": "Assyrian Empire",
    "Império Austro-Húngaro": "Austro-Hungarian Empire",
    "Império Austríaco": "Austrian Empire",
    "Império Babilônico": "Babylonian Empire",
    "Império Bizantino": "Byzantine Empire",
    "Império Britânico (Reino Unido)": "British Empire (United Kingdom)",
    "Império Búlgaro": "Bulgarian Empire",
    "Império Carolíngio (Carlos Magno)": "Carolingian Empire (Charlemagne)",
    "Império Cartaginês": "Carthaginian Empire",
    "Império Cartaginês (Inicial)": "Carthaginian Empire (Early)",
    "Império Elamita": "Elamite Empire",
    "Império Espanhol (Espanha)": "Spanish Empire (Spain)",
    "Império Hitita": "Hittite Empire",
    "Império Huno": "Hunnic Empire",
    "Império Otomano": "Ottoman Empire",
    "Império Parta": "Parthian Empire",
    "Império Persa": "Persian Empire",
    "Império Persa Aquemênida": "Achaemenid Persian Empire",
    "Império Romano": "Roman Empire",
    "Império Romano (Balcãs — Galério)": "Roman Empire (Balkans — Galerius)",
    "Império Romano (Gália e Britânia — Constâncio)": "Roman Empire (Gaul and Britain — Constantius)",
    "Império Romano (Itália e África — Maximiano)": "Roman Empire (Italy and Africa — Maximian)",
    "Império Romano (Oriente — Diocleciano)": "Roman Empire (East — Diocletian)",
    "Império Romano do Ocidente": "Western Roman Empire",
    "Império Romano do Oriente (Bizantino)": "Eastern Roman (Byzantine) Empire",
    "Império Russo": "Russian Empire",
    "Império Safávida (Pérsia)": "Safavid Empire (Persia)",
    "Império Sassânida (Pérsia)": "Sasanian Empire (Persia)",
    "Império Seljúcida": "Seljuk Empire",
    "Império Selêucida": "Seleucid Empire",
    "Império Timúrida (Tamerlão)": "Timurid Empire (Tamerlane)",
    "Império de Alexandre, o Grande": "Empire of Alexander the Great",
    "Império de Trebizonda": "Empire of Trebizond",
    "Inglaterra e Irlanda": "England and Ireland",
    "Irã / Pérsia": "Iran / Persia",
    "Kuwait": "Kuwait",
    "Luxemburgo": "Luxembourg",
    "Líbia": "Libya",
    "Líbia Italiana": "Italian Libya",
    "Macedônia de Cassandro": "Macedon of Cassander",
    "Magiares (Húngaros)": "Magyars (Hungarians)",
    "Malta (Ordem de São João)": "Malta (Order of Saint John)",
    "Mandato Britânico da Mesopotâmia": "British Mandate of Mesopotamia",
    "Mandato Britânico da Palestina": "Mandatory Palestine",
    "Mandato Francês da Síria e Líbano": "French Mandate for Syria and Lebanon",
    "Marrocos": "Morocco",
    "Marrocos Espanhol": "Spanish Morocco",
    "Montenegro": "Montenegro",
    "Média Atropatene": "Media Atropatene",
    "Numídia Ocidental (Sífax)": "Western Numidia (Syphax)",
    "Numídia Oriental (Massinissa)": "Eastern Numidia (Masinissa)",
    "Négede (Arábia)": "Nejd (Arabia)",
    "Pastores Nômades do Saara": "Saharan Pastoral Nomads",
    "Países Baixos": "Netherlands",
    "Pechenegues": "Pechenegs",
    "Período de Ubaid (Mesopotâmia)": "Ubaid Period (Mesopotamia)",
    "Povos Bascos": "Basque Peoples",
    "Povos Berberes (Amazigh)": "Berber Peoples (Amazigh)",
    "Povos Celtas (Gália e Europa)": "Celtic Peoples (Gaul and Europe)",
    "Povos Eslavos": "Slavic Peoples",
    "Povos Semitas do Levante": "Levantine Semitic Peoples",
    "Povos Tuaregues": "Tuareg Peoples",
    "Povos da Anatólia": "Anatolian Peoples",
    "Povos Árabes": "Arab Peoples",
    "Principado da Moldávia": "Principality of Moldavia",
    "Principado da Sérvia (Ráscia)": "Principality of Serbia (Raška)",
    "Principado da Valáquia": "Principality of Wallachia",
    "Principados Lombardos": "Lombard Principalities",
    "Proto-Eslavos": "Early Slavs",
    "Regência de Argel": "Regency of Algiers",
    "Reino Franco": "Frankish Kingdom",
    "Reino Himiarita": "Himyarite Kingdom",
    "Reino Lombardo": "Kingdom of the Lombards",
    "Reino Nabateu (Petra)": "Nabataean Kingdom (Petra)",
    "Reino Odrísio da Trácia": "Odrysian Kingdom of Thrace",
    "Reino Ostrogodo (Itália)": "Ostrogothic Kingdom (Italy)",
    "Reino Suevo (Galaécia)": "Kingdom of the Suebi (Gallaecia)",
    "Reino Unido dos Países Baixos": "United Kingdom of the Netherlands",
    "Reino Visigodo": "Visigothic Kingdom",
    "Reino Vândalo (Cartago)": "Vandal Kingdom (Carthage)",
    "Reino Ziânida (Tremecém)": "Zayyanid Kingdom (Tlemcen)",
    "Reino da Armênia": "Kingdom of Armenia",
    "Reino da Baviera": "Kingdom of Bavaria",
    "Reino da Bitínia": "Kingdom of Bithynia",
    "Reino da Bósnia": "Kingdom of Bosnia",
    "Reino da Capadócia": "Kingdom of Cappadocia",
    "Reino da Cólquida": "Kingdom of Colchis",
    "Reino da Dardânia": "Kingdom of Dardania",
    "Reino da Dácia": "Kingdom of Dacia",
    "Reino da França": "Kingdom of France",
    "Reino da Frígia": "Kingdom of Phrygia",
    "Reino da Geórgia": "Kingdom of Georgia",
    "Reino da Grécia": "Kingdom of Greece",
    "Reino da Hungria": "Kingdom of Hungary",
    "Reino da Inglaterra": "Kingdom of England",
    "Reino da Itália": "Kingdom of Italy",
    "Reino da Iugoslávia": "Kingdom of Yugoslavia",
    "Reino da Judeia": "Kingdom of Judea",
    "Reino da Lídia": "Kingdom of Lydia",
    "Reino da Macedônia e Liga Helênica": "Kingdom of Macedon and Hellenic League",
    "Reino da Mauritânia": "Kingdom of Mauretania",
    "Reino da Numídia": "Kingdom of Numidia",
    "Reino da Polônia": "Kingdom of Poland",
    "Reino da Prússia": "Kingdom of Prussia",
    "Reino da Sardenha": "Kingdom of Sardinia",
    "Reino da Sardenha-Piemonte": "Kingdom of Sardinia-Piedmont",
    "Reino da Saxônia": "Kingdom of Saxony",
    "Reino da Sicília": "Kingdom of Sicily",
    "Reino da Sicília (Hohenstaufen)": "Kingdom of Sicily (Hohenstaufen)",
    "Reino das Astúrias": "Kingdom of Asturias",
    "Reino das Duas Sicílias": "Kingdom of the Two Sicilies",
    "Reino de Alasiya (Chipre)": "Kingdom of Alashiya (Cyprus)",
    "Reino de Antígono": "Kingdom of Antigonus",
    "Reino de Castela": "Kingdom of Castile",
    "Reino de Chipre": "Kingdom of Cyprus",
    "Reino de Cuxe (Núbia)": "Kingdom of Kush (Nubia)",
    "Reino de Hanôver": "Kingdom of Hanover",
    "Reino de Jerusalém (Estados Cruzados)": "Kingdom of Jerusalem (Crusader States)",
    "Reino de Leão": "Kingdom of León",
    "Reino de Lisímaco": "Kingdom of Lysimachus",
    "Reino de Macúria": "Kingdom of Makuria",
    "Reino de Méroe": "Kingdom of Meroë",
    "Reino de Navarra": "Kingdom of Navarre",
    "Reino de Nobácia": "Kingdom of Nobatia",
    "Reino de Nápoles": "Kingdom of Naples",
    "Reino de Ouarsenis": "Kingdom of the Ouarsenis",
    "Reino de Portugal": "Kingdom of Portugal",
    "Reino de Pérgamo": "Kingdom of Pergamon",
    "Reino de Urartu": "Kingdom of Urartu",
    "Reino de Württemberg": "Kingdom of Württemberg",
    "Reino do Aurès": "Kingdom of the Aurès",
    "Reino do Bósforo (Crimeia)": "Bosporan Kingdom (Crimea)",
    "Reinos Arameus": "Aramean Kingdoms",
    "Reinos Hurritas / Mitani": "Hurrian Kingdoms / Mitanni",
    "Reinos Mauros (Berberes)": "Mauro-Roman Kingdoms (Berbers)",
    "Reinos de Israel e Judá": "Kingdoms of Israel and Judah",
    "República Holandesa": "Dutch Republic",
    "República Romana": "Roman Republic",
    "República das Duas Nações": "Polish–Lithuanian Commonwealth",
    "República das Duas Nações (Polônia-Lituânia)": "Polish–Lithuanian Commonwealth (Poland-Lithuania)",
    "República de Florença": "Republic of Florence",
    "República de Gênova": "Republic of Genoa",
    "República de Lucca": "Republic of Lucca",
    "República de Veneza": "Republic of Venice",
    "Rio do Ouro (Saara Espanhol)": "Río de Oro (Spanish Sahara)",
    "Romênia": "Kingdom of Romania",
    "Rus de Kiev": "Kievan Rus'",
    "Rússia Soviética / URSS": "Soviet Russia / USSR",
    "Saara Espanhol": "Spanish Sahara",
    "Sabinos": "Sabines",
    "Sacro Império Romano-Germânico": "Holy Roman Empire",
    "Samnitas": "Samnites",
    "Sardenha": "Sardinia",
    "Saxões": "Saxons",
    "Sudão": "Sudan",
    "Sudão Anglo-Egípcio": "Anglo-Egyptian Sudan",
    "Sultanato Aiúbida (Saladino)": "Ayyubid Sultanate (Saladin)",
    "Sultanato Háfsida (Túnis)": "Hafsid Sultanate (Tunis)",
    "Sultanato Mameluco (Egito e Síria)": "Mamluk Sultanate (Egypt and Syria)",
    "Sultanato Oatácida (Marrocos)": "Wattasid Sultanate (Morocco)",
    "Sultanato Otomano": "Ottoman Sultanate",
    "Sultanato de Négede (Arábia)": "Sultanate of Nejd (Arabia)",
    "Sultanato de Rum (Seljúcidas)": "Sultanate of Rum (Seljuks)",
    "Suíça": "Switzerland",
    "Sármatas": "Sarmatians",
    "Sérvia": "Serbia",
    "Tartessos (Sul Ibérico)": "Tartessos (Southern Iberia)",
    "Tchecoslováquia": "Czechoslovakia",
    "Terceira Dinastia de Ur (Suméria)": "Third Dynasty of Ur (Sumer)",
    "Tribos Berberes": "Berber Tribes",
    "Tribos Eslavas": "Slavic Tribes",
    "Tribos Nômades do Saara": "Saharan Nomadic Tribes",
    "Tribos Árabes (Península Arábica)": "Arabian Tribes (Arabian Peninsula)",
    "Tripolitânia (Líbia)": "Tripolitania (Libya)",
    "Trácia (Reino Odrísio)": "Thrace (Odrysian Kingdom)",
    "Tunísia": "Tunisia",
    "Ucrânia": "Ukraine",
    "Vêneto / Veneza": "Venetia / Venice",
    "Wilusa / Troia (Confederação Assuwa)": "Wilusa / Troy (Assuwa Confederation)",
    "Xirvão": "Shirvan",
    "África Ocidental Francesa": "French West Africa",
    "Áustria": "Austria",

    # --- Peripheral Polities from Cartographic Dataset (95) ---
    "Akatziri": "Akatziri",
    "Andronovo": "Andronovo Culture",
    "Anglo-Saxons": "Anglo-Saxons",
    "Anhalt": "Duchy of Anhalt",
    "Armorica": "Armorica",
    "Artsakh": "Principality of Artsakh",
    "Astrakhan Khanate": "Astrakhan Khanate",
    "Azerbaijan": "Azerbaijan",
    "Bantu": "Bantu Peoples",
    "Bega": "Beja Peoples",
    "Blue Horde": "Blue Horde",
    "Boihaenum": "Boiohaemum (Bohemia)",
    "Boii": "Boii",
    "British Protectorate": "British Persian Gulf Protectorate",
    "Broërec": "Broërec",
    "Brunswick": "Duchy of Brunswick",
    "Cantia": "Cantia (Kent)",
    "Caucasian Alans": "Caucasian Alans",
    "Celtic kingdoms": "Celtic Kingdoms",
    "Czechs": "Czechs (Bohemia)",
    "Derbent": "Emirate of Derbent",
    "Duchy of Swabia": "Duchy of Swabia",
    "Dumnonia": "Dumnonia",
    "Dumonii": "Dumnonii",
    "Durdzuks": "Durdzuks",
    "Electoral Hesse": "Electorate of Hesse",
    "Emirate of Bin Shal'an": "Emirate of Ibn Sha'lan (Ruwallah)",
    "English territory": "English Territories",
    "Essex": "Kingdom of Essex",
    "Franche-Comté": "Franche-Comté",
    "French Equatorial Africa": "French Equatorial Africa",
    "Frisians": "Frisians",
    "Geneva": "Republic of Geneva",
    "Goghtn": "Goghtn",
    "Grand Duchy of Hesse": "Grand Duchy of Hesse",
    "Habsburg Netherlands": "Habsburg Netherlands",
    "Hail": "Emirate of Ha'il (Jabal Shammar)",
    "Hohenzollern": "Hohenzollern",
    "Iranian pastoralists": "Iranian Steppe Pastoralists",
    "Irlanda": "Ireland",
    "Kakheti-Hereti": "Kingdom of Kakheti-Hereti",
    "Karasuk culture": "Karasuk Culture",
    "Kelteminar culture": "Kelteminar Culture",
    "Kent": "Kingdom of Kent",
    "Khiva Khanate": "Khanate of Khiva",
    "Khundzi": "Sarir (Khundzia)",
    "Leks": "Leks (Lezgians)",
    "Lippe-Detmold": "Principality of Lippe",
    "Lithuania": "Grand Duchy of Lithuania",
    "Maan": "Minaean Kingdom (Ma'in)",
    "Maskat": "Maskut (Caspian Albania)",
    "Massa": "Duchy of Massa and Carrara",
    "Mecklenburg-Schwerin": "Grand Duchy of Mecklenburg-Schwerin",
    "Mecklenburg-Strelitz": "Grand Duchy of Mecklenburg-Strelitz",
    "Mercia": "Kingdom of Mercia",
    "Moravians": "Moravians",
    "Mordvinians": "Mordvins",
    "Muscat": "Muscat and Oman",
    "Nassau": "Duchy of Nassau",
    "Nemay": "Neman Culture",
    "Neustria": "Neustria",
    "Nogai Horde": "Nogai Horde",
    "Oghuz": "Oghuz Turks",
    "Oldenburg": "Grand Duchy of Oldenburg",
    "Other Rus Principalities": "Rus' Principalities",
    "Palatinate": "Electoral Palatinate",
    "Polanes": "Polans",
    "Pomerania": "Pomerania",
    "Pomeranian culture": "Pomeranian Culture",
    "Pontremoli": "Pontremoli",
    "Principality of Galicia-Volhynia": "Principality of Galicia-Volhynia",
    "Principality of Kyiv": "Principality of Kyiv",
    "Prussians": "Old Prussians",
    "Republic of Kraków": "Free City of Kraków",
    "Republic of the Seven Zenden": "Republic of the Seven Zenden (Valais)",
    "Ryazan": "Principality of Ryazan",
    "Sabirs": "Sabirs",
    "Severians": "Severians",
    "Skirii": "Sciri",
    "Songhai": "Songhai Empire",
    "South Russia": "South Russia (White Movement)",
    "Syunik": "Kingdom of Syunik",
    "Tashir": "Kingdom of Tashir-Dzoraget",
    "Thuringia": "Thuringian States",
    "Trucial Oman": "Trucial States (Trucial Oman)",
    "Turan": "Turan",
    "Turingians": "Thuringians",
    "Volga Bulgars": "Volga Bulgaria",
    "Waldeck": "Principality of Waldeck",
    "Welsh": "Welsh Kingdoms",
    "Wessex": "Kingdom of Wessex",
    "Western Gokturk Khaganate": "Western Göktürk Khaganate",
    "Wetzlar": "Principality of Aschaffenburg-Wetzlar",
    "White Horde": "White Horde",
    "White Russia": "Belarus (White Russia)",
}

# ---------------------------------------------------------------------------
# 2. Complete Portuguese `resumoLocal` -> scholarly English `resumoLocalEn` (410)
#    Keyed by exact `resumoLocal` so era-specific supplemental summaries in
#    data/eras/*.geojson each receive their exact matching translation.
# ---------------------------------------------------------------------------
RESUMO_EN_MAP = {
    # --- Curated Historical Summaries (315) ---
    "Alemanha no pós-Primeira Guerra Mundial.":
        "Post-World War I Germany during the Weimar era.",
    "Antiga civilização no sudoeste do Irã, vizinha e rival da Suméria, Babilônia e Assíria.":
        "Ancient civilization of southwestern Iran, neighbor and long-standing rival of Sumer, Babylonia, and Assyria.",
    "Antigo reino caucasiano entre Roma/Bizâncio e os impérios persa e parta; primeiro Estado cristão (301 d.C.).":
        "Ancient Caucasian kingdom poised between Rome/Byzantium and the Parthian and Persian empires; the first state to adopt Christianity (AD 301).",
    "Antigo reino caucasiano entre a Armênia e o Mar Cáspio.":
        "Ancient Caucasian kingdom situated between Armenia and the Caspian Sea.",
    "Antigo reino na costa oriental do Mar Negro (Geórgia), célebre na mitologia pelo Velocino de Ouro.":
        "Ancient kingdom on the eastern shore of the Black Sea (Georgia), celebrated in Greek mythology for the Golden Fleece.",
    "Antigo reino pirenaico entre a Península Ibérica e a França.":
        "Historic Pyrenean kingdom straddling northern Iberia and southwestern France.",
    "Apogeu artístico e metalúrgico dos povos celtas da Idade do Ferro na Europa.":
        "Artistic and metallurgical zenith of Iron Age Celtic peoples across Europe.",
    "Apogeu político, cultural e comercial de Al-Andalus, com Córdoba entre as maiores cidades do mundo.":
        "Political, cultural, and commercial zenith of Al-Andalus, when Córdoba ranked among the largest and most learned cities in the world.",
    "Base corsária e naval otomana no Mediterrâneo Ocidental.":
        "Autonomous Ottoman naval and corsair stronghold in the Western Mediterranean.",
    "Berço do Renascimento italiano e potência bancária sob a família Médici.":
        "Birthplace of the Italian Renaissance and leading European banking power under the House of Medici.",
    "Califado sediado em Bagdá, motor da Idade de Ouro Islâmica nas ciências, astronomia e comércio.":
        "Baghdad-based caliphate that propelled the Islamic Golden Age in science, astronomy, scholarship, and long-distance trade.",
    "Califado xiita que fundou o Cairo e controlou o Norte da África, Sicília, Egito e Levante.":
        "Isma'ili Shi'a caliphate that founded Cairo and ruled North Africa, Sicily, Egypt, and the Levant.",
    "Canato búlgaro estabelecido ao sul do Danúbio no século VII.":
        "Bulgar khanate established south of the Danube in the 7th century.",
    "Canato comercial das estepes entre o Mar Negro e o Mar Cáspio.":
        "Mercantile steppe khaganate controlling trade routes between the Black Sea and the Caspian Sea.",
    "Canato mongol do norte do Mar Negro e estepes russas.":
        "Mongol khanate dominating the northern Black Sea littoral and the Pontic-Russian steppes.",
    "Canato mongol do norte do Mar Negro.":
        "Mongol khanate ruling the steppes north of the Black Sea.",
    "Canato mongol sediado na Pérsia que governou do Cáucaso à Anatólia e Mesopotâmia.":
        "Mongol khanate centered in Persia that ruled from the Caucasus across Anatolia and Mesopotamia.",
    "Canatos nômades ao norte do Mar Negro.":
        "Nomadic Turkic khanates across the steppes north of the Black Sea.",
    "Centro real cuxita no Sudão antigo, famoso pelas pirâmides núbias e metalurgia do ferro.":
        "Royal Kushite capital on the Upper Nile in ancient Sudan, renowned for Nubian pyramids and ironworking.",
    "Cidade-estado independente na Toscana.":
        "Long-lived independent city-republic in northwestern Tuscany.",
    "Civilização do Vale do Nilo, potência agrícola, arquitetônica e comercial do Mediterrâneo Oriental.":
        "Nile Valley civilization and enduring agricultural, monumental, and commercial power of the Eastern Mediterranean.",
    "Civilização ibérica famosa pelas minas de prata, cobre e estanho em contato com fenícios e gregos.":
        "Southwestern Iberian civilization renowned for silver, copper, and tin mines in close contact with Phoenician and Greek traders.",
    "Civilização núbia no alto Nilo que chegou a governar o Egito na 25ª Dinastia.":
        "Nubian civilization of the Upper Nile that conquered and ruled Egypt as the Twenty-Fifth Dynasty.",
    "Coalizão dos reinos micênicos (Micenas, Esparta, Pilos, Creta micênica) na época da Guerra de Troia.":
        "Coalition of Mycenaean palace kingdoms (Mycenae, Sparta, Pylos, and Mycenaean Crete) at the time of the Trojan War.",
    "Colônia espanhola no litoral atlântico do Saara.":
        "Spanish colonial territory along the Atlantic coast of the Sahara.",
    "Colônia fenícia fundada em 814 a.C. na Tunísia que começava a liderar o Mediterrâneo Ocidental.":
        "Phoenician colony founded in 814 BC in Tunisia as it emerged as the leading power of the Western Mediterranean.",
    "Colônia francesa no Norte da África (1830–1962).":
        "French colonial territory in North Africa (1830–1962).",
    "Colônia italiana conquistada ao Império Otomano em 1911–1912.":
        "Italian North African colony seized from the Ottoman Empire in the Italo-Turkish War of 1911–1912.",
    "Comunidades agrícolas da Europa Oriental.":
        "Early farming communities of Eastern Europe.",
    "Comunidades da Idade do Ferro na Europa Centro-Oriental.":
        "Iron Age communities of East-Central Europe.",
    "Comunidades eslavas antes da grande expansão nos Balcãs.":
        "Early Slavic communities prior to their widespread expansion into Central Europe and the Balkans.",
    "Comunidades eslavas da Alta Idade Média.":
        "Early medieval Slavic tribal communities.",
    "Comunidades ibaditas dos oásis do Magrebe.":
        "Autonomous Ibadi Muslim oasis communities of the interior Maghreb.",
    "Comunidades mesolíticas e neolíticas de caçadores-coletores e pescadores.":
        "Mesolithic and Neolithic foraging and fishing communities.",
    "Comunidades neolíticas fortificadas na Tessália, precursoras das sociedades do Egeu.":
        "Fortified Late Neolithic settlements in Thessaly, precursors to complex Aegean societies.",
    "Comunidades pastoris e caravaneiras que conectavam o Mediterrâneo à África Subsaariana.":
        "Pastoralist and caravan communities linking the Mediterranean world with Sub-Saharan Africa.",
    "Comunidades semitas urbanas e pastoris distribuídas entre o Levante e a Mesopotâmia.":
        "Urban and pastoral Semitic communities settled across the Levant and Mesopotamia.",
    "Condomínio britânico-egípcio no vale do Nilo.":
        "Joint British-Egyptian condominium governing the Upper Nile Valley (1899–1956).",
    "Confederação alpina neutra.":
        "Neutral Alpine confederation in the heart of Western Europe.",
    "Confederação berbere independente na costa atlântica do Marrocos.":
        "Independent Berber confederation along the Atlantic coast of Morocco.",
    "Confederação de cidades na Toscana e Itália central que influenciou profundamente a fundação de Roma.":
        "League of city-states in Tuscany and central Italy that profoundly shaped early Roman institutions, religion, and urbanism.",
    "Confederação dos cantões suíços.":
        "Alpine confederation of self-governing Swiss cantons.",
    "Confederação germânica do alto Reno.":
        "Germanic tribal confederation settled along the Upper Rhine.",
    "Confederação germânica do norte da Europa.":
        "Germanic tribal confederation of northern Germany and the North Sea coast.",
    "Confederação guerreira do sul da Itália que travou três grandes guerras contra a expansão romana.":
        "Highland warrior confederation of south-central Italy that fought three major wars against Roman expansion.",
    "Confederação hurrita no norte da Mesopotâmia e Síria, renomada pela cavalaria de carros de guerra.":
        "Hurrian state of northern Mesopotamia and Syria, renowned for its chariot warfare and diplomacy with Egypt and Hatti.",
    "Confederação imperial da Europa Central e Norte da Itália, protagonista medieval e renascentista.":
        "Multi-ethnic imperial confederation spanning Central Europe and northern Italy, a central actor of medieval and Renaissance politics.",
    "Confederação nômade liderada por Átila que acelerou as grandes migrações e a queda de Roma no Ocidente.":
        "Nomadic steppe empire led by Attila that accelerated the Migration Period and the collapse of Western Roman authority.",
    "Confederação nômade na Panônia que cercou Constantinopla em 626.":
        "Nomadic khaganate centered in the Pannonian Basin that besieged Constantinople in 626.",
    "Confederação turcomana da Anatólia Oriental, Mesopotâmia e Irã ocidental.":
        "Turkoman tribal confederation ruling eastern Anatolia, Mesopotamia, and western Iran.",
    "Confederação túrquica das estepes ao norte do Mar Negro.":
        "Nomadic Turkic confederation dominating the Pontic-Caspian steppes north of the Black Sea.",
    "Confederações anatólio-luvitas da Idade do Bronze no oeste e sul da Ásia Menor.":
        "Bronze Age Anatolian and Luwian polities across western and southern Asia Minor.",
    "Confederações berberes do Magrebe.":
        "Autonomous Berber tribal confederations of the Maghreb.",
    "Conjunto de povos indo-europeus da Europa Ocidental e Central, ligados à cultura de La Tène.":
        "Indo-European peoples spanning Western and Central Europe associated with Hallstatt and La Tène traditions.",
    "Continuidade oriental de Roma sediada em Constantinopla, guardiã do Mediterrâneo Oriental.":
        "Eastern continuation of the Roman Empire centered in Constantinople, guardian of the Eastern Mediterranean.",
    "Coroa de Castela no ano decisivo de 1492 (queda de Granada e chegada à América).":
        "Crown of Castile in the pivotal year 1492, marked by the conquest of Granada and Columbus's Atlantic voyage.",
    "Coroa de Castela, motor da Reconquista e da expansão ultramarina espanhola.":
        "Crown of Castile, driving force of the Iberian Reconquista and Spain's overseas expansion.",
    "Coroa inglesa nos séculos XVI–XVII.":
        "Tudor and Stuart realms of England and Ireland in the 16th and 17th centuries.",
    "Cultura da Idade do Bronze Tardio na Europa Central.":
        "Late Bronze Age cultural complex of Central Europe characterized by cremation cemeteries.",
    "Cultura da Idade do Bronze ao norte do Mar Negro.":
        "Bronze Age steppe culture north of the Black Sea.",
    "Cultura da Idade do Bronze e Ferro na Europa Central.":
        "Late Bronze and Early Iron Age culture extending across Central and East-Central Europe.",
    "Cultura da Idade do Ferro na Europa Oriental.":
        "Iron Age archaeological culture of the forest belt of Eastern Europe.",
    "Cultura da Idade do Ferro no leste europeu.":
        "Iron Age culture of the Pripyat and upper Dnieper basins in Eastern Europe.",
    "Cultura insular do Mar Egeu célebre pela navegação precoce e esculturas em mármore.":
        "Early Bronze Age island culture of the Aegean Sea renowned for seafaring and schematic marble figurines.",
    "Cultura neolítica da Andaluzia e sul ibérico marcada pela cerâmica polida vermelha.":
        "Early Neolithic culture of Andalusia and southern Iberia distinguished by red-slipped burnished pottery.",
    "Cultura neolítica da Europa Centro-Setentrional.":
        "Megalith-building Neolithic farming culture of North-Central Europe.",
    "Cultura neolítica do sul da Itália e Sicília ligada às redes marítimas da obsidiana.":
        "Neolithic culture of southern Italy and Sicily closely tied to Lipari and Pantelleria obsidian maritime networks.",
    "Cultura proto-eslava da floresta-estepe ao norte do Mar Negro.":
        "Iron Age forest-steppe culture north of the Black Sea often associated with proto-Slavic populations.",
    "Cultura pré-dinástica do Alto Egito que lançou as bases da unificação faraônica.":
        "Predynastic culture of Upper Egypt that laid the political and ceremonial foundations for pharaonic unification.",
    "Cultura regional do norte europeu.":
        "Regional Iron Age culture of northeastern Europe.",
    "Dinastia fundada por Saladino que unificou Egito e Síria e retomou Jerusalém em 1187.":
        "Sunni dynasty founded by Saladin that unified Egypt and Syria and recaptured Jerusalem in 1187.",
    "Dinastia helenística sediada em Alexandria (de Ptolomeu I a Cleópatra VII), potência naval e científica.":
        "Hellenistic dynasty based in Alexandria (from Ptolemy I to Cleopatra VII), a premier naval, commercial, and scholarly power.",
    "Dinastia iraniana que controlou a Pérsia e a Mesopotâmia nos séculos X e XI.":
        "Daylamite Iranian dynasty that dominated Persia and Mesopotamia in the 10th and 11th centuries.",
    "Dinastia marroquina contemporânea da expansão marítima portuguesa.":
        "Moroccan Berber dynasty contemporary with early Portuguese Atlantic and North African expansion.",
    "Dinastia marroquina que disputou praças costeiras com Portugal e Espanha no século XVI.":
        "Moroccan dynasty that contested Atlantic and Mediterranean coastal strongholds with Portugal and Spain in the 16th century.",
    "Dinastia persa da Idade Moderna, grande rival oriental do Império Otomano.":
        "Early modern Persian dynasty that forged Twelver Shi'a Iran and rivaled the Ottoman Empire in Mesopotamia and the Caucasus.",
    "Dinastia tunisiana que transformou Túnis em grande entreposto comercial com Aragão, Gênova e Veneza.":
        "Ifriqiyan dynasty that made Tunis a thriving Mediterranean commercial hub trading with Aragon, Genoa, and Venice.",
    "Dinastia árabe na Tunísia que conquistou a Sicília e dominou o Mediterrâneo Central no século IX.":
        "Autonomous Arab dynasty in Ifriqiya (Tunisia) that conquered Sicily and dominated the Central Mediterranean in the 9th century.",
    "Domínio balcânico-danubiano sob o césar Galério durante a Tetrarquia.":
        "Balkan and Danubian administrative zone governed by Caesar Galerius under the Roman Tetrarchy.",
    "Domínio do general macedônio Antígono Monoftalmo na Anatólia e Levante durante as Guerras dos Diádocos.":
        "Realm of Macedonian general Antigonus I Monophthalmus across Anatolia and the Levant during the Wars of the Diadochi.",
    "Domínio dos Plantagenetas (Inglaterra e oeste da França) liderado por Ricardo Coração de Leão.":
        "Plantagenet realm spanning England and western France, ruled by Henry II and Richard the Lionheart during the Third Crusade.",
    "Domínio macedônio na Grécia governado por Cassandro após a fragmentação do império de Alexandre.":
        "Macedonian realm in Greece ruled by Cassander following the partition of Alexander the Great's empire.",
    "Domínio normando na Sicília e sul da Itália, síntese única das culturas latina, bizantina e árabe.":
        "Norman polity in Sicily and southern Italy renowned for its synthesis of Latin, Byzantine Greek, and Arab-Islamic traditions.",
    "Domínio ocidental central (Itália, África e Hispânia) sob o augusto Maximiano.":
        "Western Roman Tetrarchic realm encompassing Italy, North Africa, and Hispania under Augustus Maximian.",
    "Domínio temporal do Papado em Roma e na Itália central (756–1870).":
        "Temporal territories of the Papacy spanning Rome and central Italy (756–1870).",
    "Ducado celta-atlântico no oeste da França.":
        "Celtic-heritage Atlantic duchy on the northwestern peninsula of France.",
    "Ducado europeu entre França e Alemanha.":
        "European grand duchy situated between France, Belgium, and Germany.",
    "Ducado italiano da Emília.":
        "North Italian duchy centered on Parma and Piacenza in Emilia.",
    "Ducado italiano governado pela Casa d'Este.":
        "North Italian duchy governed by the House of Este.",
    "Ducados lombardos do centro-sul da Itália, entre Bizâncio e o Império Carolíngio.":
        "Southern Lombard duchies poised between Carolingian Italy and Byzantine coastal territories.",
    "Ducados lombardos na Península Itálica (Pávia, Spoleto e Benevento).":
        "Autonomous Lombard duchies across the Italian Peninsula, centered on Pavia, Spoleto, and Benevento.",
    "Emirado do Golfo Pérsico.":
        "Maritime Arab emirate on the western shore of the Persian Gulf.",
    "Emirado islâmico medieval centrado em Tbilisi.":
        "Medieval Islamic emirate in eastern Georgia centered on Tbilisi.",
    "Emirado no topo do Golfo Pérsico.":
        "Trading emirate at the northwestern head of the Persian Gulf.",
    "Estado alemão da Europa Central.":
        "Central European German kingdom centered on Dresden and Leipzig.",
    "Estado alemão meridional.":
        "Major southern German kingdom centered on Munich.",
    "Estado alemão às margens do Reno.":
        "Southwestern German grand duchy along the east bank of the Upper Rhine.",
    "Estado alpino-mediterrâneo cuja dinastia liderou a unificação italiana (Risorgimento).":
        "Alpine-Mediterranean state whose ruling house spearheaded Italian unification (the Risorgimento).",
    "Estado balcânico medieval entre a Croácia, a Sérvia e o Adriático.":
        "Medieval Balkan kingdom situated between Croatia, Serbia, and the Adriatic coast.",
    "Estado búlgaro nos Balcãs, com litoral no Mar Negro e histórica rivalidade com Bizâncio e os otomanos.":
        "Balkan state bordering the Black Sea, shaped by centuries of medieval rivalry with Byzantium and struggle against Ottoman rule.",
    "Estado danubiano e do Mar Negro nascido da união da Valáquia e Moldávia.":
        "Lower Danubian and Black Sea kingdom formed through the union of Wallachia and Moldavia.",
    "Estado do norte da Alemanha.":
        "North German kingdom extending from the Lower Elbe to Weser and East Frisia.",
    "Estado do sudoeste alemão.":
        "Southwestern German kingdom centered on Stuttgart.",
    "Estado grego moderno independente do Império Otomano desde 1830.":
        "Modern Greek nation-state that won independence from the Ottoman Empire in 1830.",
    "Estado islâmico na Sicília entre 831 e 1091, ponte cultural e agrícola entre o Magrebe e a Itália.":
        "Islamic emirate in Sicily (831–1091) that served as a vibrant agricultural, commercial, and cultural bridge between North Africa and Italy.",
    "Estado italiano unificado no século XIX e início do século XX.":
        "Unified Italian nation-state of the late 19th and early 20th centuries.",
    "Estado luvita no noroeste da Anatólia (Trôade), vassalo estratégico do Império Hitita nos Dardanelos.":
        "Luwian polity in northwestern Anatolia (the Troad), a strategic Hittite vassal guarding the Dardanelles.",
    "Estado omíada independente na Península Ibérica, centro de florescimento urbano e científico em Al-Andalus.":
        "Independent Umayyad emirate in Iberia that fostered thriving urban life, agriculture, and scholarship across Al-Andalus.",
    "Estado otomano na fase final após a Primeira Guerra Mundial (até 1922).":
        "Truncated Ottoman state in its final years after World War I prior to the abolition of the sultanate in 1922.",
    "Estado persa-iraniano moderno.":
        "Modern Iranian state bridging West Asia, the Caspian, and the Persian Gulf.",
    "Estado renascentista e moderno sediado em Florença, com o porto livre de Livorno.":
        "Early modern Italian state governed from Florence and anchored at sea by the free port of Livorno.",
    "Estado romano em expansão acelerada que unificou a Itália e venceu Cartago e os reinos helenísticos.":
        "Rapidly expanding Roman state that unified the Italian Peninsula and defeated Carthage and the Hellenistic kingdoms.",
    "Estado russo em ascensão em direção ao Mar Negro.":
        "Expanding Russian tsardom pushing southward toward the Pontic steppes and the Black Sea.",
    "Estado soviético surgido após a Revolução Russa de 1917.":
        "Revolutionary Soviet state established in the aftermath of the 1917 Russian Revolution.",
    "Estado sucessor bizantino na costa sul do Mar Negro que sobreviveu até 1461.":
        "Byzantine successor empire on the southeastern Black Sea coast that endured under the Komnenoi until 1461.",
    "Estado tártaro no Mar Negro, vassalo estratégico do Império Otomano.":
        "Crimean Tatar khanate on the northern Black Sea, a key military vassal of the Ottoman Empire.",
    "Estado árabe central precursor da Arábia Saudita.":
        "Central Arabian state ruled by the House of Saud, precursor to modern Saudi Arabia.",
    "Estados latinos fundados no Levante após a Primeira Cruzada (1099): Jerusalém, Antioquia, Trípoli e Edessa.":
        "Latin Crusader states established in the Levant after the First Crusade (1099): Jerusalem, Antioch, Tripoli, and Edessa.",
    "Expansão dos povos eslavos pela Europa Oriental e Balcãs.":
        "Wide settlement of Slavic peoples across Eastern Europe and the Balkan Peninsula.",
    "Federação colonial francesa no oeste africano e Saara.":
        "Federation of French colonial territories across West Africa and the Sahara.",
    "Federação eslava ligada a Constantinopla pela rota comercial dos varegues aos gregos.":
        "East Slavic federation linked to Constantinople via the riverine trade route from the Varangians to the Greeks.",
    "Federação eslava ligada a Constantinopla pela rota do Dniepre e Mar Negro.":
        "East Slavic federation connected to Byzantine Constantinople along the Dnieper and Black Sea trade artery.",
    "Fortaleza naval dos Cavaleiros de Malta (Grande Cerco de 1565) e posterior base britânica.":
        "Island naval fortress of the Knights Hospitaller—renowned for the Great Siege of 1565—and later a premier British naval base.",
    "Grande centro bancário e marítimo mediterrâneo no limiar da Idade Moderna.":
        "Leading Mediterranean banking and maritime republic on the threshold of the Early Modern Age.",
    "Grande civilização da Mesopotâmia célebre por Hamurabi, Nabucodonosor e astronomia avançada.":
        "Major Mesopotamian civilization celebrated for Hammurabi's law code, Nebuchadnezzar II's Babylon, and advanced astronomy.",
    "Grande fornecedor de cobre do Mediterrâneo Oriental na Idade do Bronze.":
        "Principal copper-exporting island kingdom of the Eastern Mediterranean during the Late Bronze Age.",
    "Grande império transcontinental (1299–1922) que dominou Anatólia, Balcãs, Levante, Egito e Norte da África.":
        "Transcontinental empire (1299–1922) uniting Anatolia, the Balkans, the Levant, Egypt, and much of North Africa.",
    "Grande potência da Europa Oriental que bloqueou o avanço otomano em Viena (1683).":
        "Major East-Central European commonwealth that helped break the Ottoman siege of Vienna in 1683.",
    "Grande potência indo-europeia da Anatólia central, rival do Egito pelo controle da Síria e Levante.":
        "Indo-European great power of central Anatolia that rivaled New Kingdom Egypt for hegemony over Syria and the Levant.",
    "Grande rival oriental de Roma, controlador das rotas terrestres da seda entre a Mesopotâmia e a Ásia Central.":
        "Iranian empire and eastern rival of Rome that controlled overland Silk Road arteries between Mesopotamia and Central Asia.",
    "Idade de Ouro da Geórgia medieval no Cáucaso.":
        "Unified Caucasian kingdom during the medieval Georgian Golden Age.",
    "Ilha estratégica do Mar Tirreno sob influência genovesa e depois francesa.":
        "Strategic western Mediterranean island bordering the Tyrrhenian Sea, long held by Genoa and later France.",
    "Ilha estratégica do Mediterrâneo Oriental, reino cruzado, base veneziana e depois província otomana/britânica.":
        "Strategic Eastern Mediterranean island ruled successively as a Lusignan Crusader kingdom, Venetian stronghold, and Ottoman/British province.",
    "Importante centro metalúrgico da Idade do Bronze na Europa Central.":
        "Major Early Bronze Age bronze-working culture of Central Europe.",
    "Império Romano medieval sediado em Constantinopla, baluarte cultural, ortodoxo e naval por mil anos.":
        "Medieval Eastern Roman Empire centered in Constantinople, an Orthodox Christian, cultural, and maritime bulwark for a millennium.",
    "Império berbere do Magrebe e de Al-Andalus que controlava as rotas transaarianas do ouro.":
        "Sanhaja Berber empire uniting the western Maghreb and Al-Andalus while controlling trans-Saharan gold routes.",
    "Império centro-asiático de Tamerlão que derrotou os otomanos em Ancara (1402).":
        "Turco-Mongol empire founded by Timur (Tamerlane) that defeated the Ottomans at the Battle of Ankara in 1402.",
    "Império dos Habsburgo com saída estratégica no Mar Adriático (Trieste e Veneza).":
        "Habsburg Empire of Central Europe holding a vital maritime outlet on the Adriatic through Trieste, Dalmatia, and Venice.",
    "Império fundado por Carlos Magno em 800, unificando França, Itália setentrional, Alemanha e Marca Hispânica.":
        "Frankish empire crowned under Charlemagne in 800, uniting Gaul, northern Italy, western Germany, and the Spanish March.",
    "Império iraniano com forte influência sobre a Mesopotâmia, o Cáucaso e o comércio oriental.":
        "Early modern Persian realm exerting wide influence over Mesopotamia, the Caucasus, and overland eastern trade.",
    "Império macedônico que unificou Grécia, Egito, Levante e Pérsia, inaugurando a Era Helenística.":
        "Vast Macedonian empire forged by Alexander III across Greece, Egypt, the Levant, and Persia, inaugurating the Hellenistic Age.",
    "Império magrebino-andalusino que construiu a Giralda e enfrentou os reinos cristãos na Reconquista.":
        "Masmuda Berber caliphate uniting the Maghreb and Al-Andalus, builder of Seville's Giralda and rival of the Christian kingdoms.",
    "Império sumério no sul da Mesopotâmia, marcado por zigurates, leis escritas e amplo comércio.":
        "Neo-Sumerian empire of southern Mesopotamia noted for monumental ziggurats, written law codes, and centralized trade.",
    "Império turco-persa que abriu a Anatólia à presença turca após a Batalha de Manzicerta (1071).":
        "Turco-Persian Sunni empire whose victory at Manzikert (1071) opened Anatolia to permanent Turkic settlement.",
    "Império unificado em 1871, aliado do Império Otomano e da Áustria-Hungria na 1ª Guerra Mundial.":
        "German nation-empire unified in 1871 and allied with Austria-Hungary and the Ottoman Empire during World War I.",
    "Itália unificada após o Risorgimento (1861), potência mediterrânea moderna.":
        "Italian kingdom unified through the Risorgimento in 1861, emerging as a modern Mediterranean power.",
    "Maior Estado italiano pré-unificação, reunindo Nápoles e a ilha da Sicília.":
        "Largest pre-unification Italian kingdom, uniting mainland southern Italy (Naples) and Sicily under Bourbon rule.",
    "Maior dos reinos helenísticos sucessores de Alexandre, estendendo-se da Síria à Pérsia.":
        "Largest territorial Hellenistic successor empire of Alexander, stretching from Mediterranean Syria to the Iranian Plateau.",
    "Maior ilha da Grécia, berço minoico e bastião veneziano (Reino de Cândia) até 1669.":
        "Largest Greek island, cradle of Minoan civilization and Venetian maritime bastion (Kingdom of Candia) until 1669.",
    "Metade ocidental após a divisão definitiva de 395 d.C., abrangendo Itália, Hispânia, Gália e Norte da África.":
        "Western half of the Roman Empire after the partition of AD 395, encompassing Italy, Hispania, Gaul, and North Africa.",
    "Metade oriental da Tetrarquia governada por Diocleciano a partir de Nicomédia.":
        "Senior eastern division of the Roman Tetrarchy governed directly by Augustus Diocletian from Nicomedia.",
    "Monarquia da Casa de Saboia que unificou a Itália em 1861.":
        "House of Savoy monarchy combining Sardinia, Piedmont, and Liguria that led the unification of Italy in 1861.",
    "Monarquia dual da Europa Central e Adriático (1867–1918).":
        "Habsburg Dual Monarchy of Central Europe and the Adriatic littoral (1867–1918).",
    "Monarquia francesa medieval e moderna.":
        "Capetian, Valois, and Bourbon monarchy of medieval and early modern France.",
    "Monarquia hispânica que dominou o Mediterrâneo Ocidental (Nápoles, Sicília, Milão) e liderou a Liga Santa em Lepanto.":
        "Global Hispanic monarchy that dominated the Western Mediterranean (Naples, Sicily, Milan) and led the Holy League at Lepanto (1571).",
    "Monarquia ibérica sucessora de Roma em Toledo, encerrada com a chegada dos omíadas em 711.":
        "Post-Roman Iberian monarchy centered on Toledo until the Umayyad conquest of 711.",
    "Monarquia inglesa com atuação nas Cruzadas e no comércio europeu.":
        "Medieval English monarchy active in the Crusades and European maritime trade.",
    "Monarquia macedônica sucessora de Filipe II e Alexandre que liderou a Grécia helenística.":
        "Antigonid Macedonian monarchy succeeding Philip II and Alexander that exercised hegemony over Hellenistic Greece.",
    "Nação adriática independente do Império Otomano em 1912.":
        "Adriatic Balkan nation that proclaimed independence from the Ottoman Empire in 1912.",
    "Nação ibérica fundada em 1143, pioneira nas navegações atlânticas, na cartografia e na rota marítima para a Índia.":
        "Iberian kingdom founded in 1143, pioneer of Atlantic exploration, nautical cartography, and the sea route to India.",
    "No auge comercial, controlando a Ligúria, Córsega, Quios e entrepostos no Mar Negro (Caffa).":
        "At its commercial height, ruling Liguria, Corsica, Chios, and fortified trading colonies around the Black Sea such as Caffa.",
    "Núcleo medieval do Estado sérvio nos Balcãs.":
        "Medieval Balkan principality that formed the political core of the Serbian kingdom.",
    "Pastores das estepes pônticas ligados à difusão das línguas indo-europeias.":
        "Mobile Pontic-Caspian steppe pastoralists closely associated with the expansion of Indo-European languages.",
    "Populações autóctones do Norte da África e do Magrebe.":
        "Indigenous Amazigh peoples inhabiting North Africa from the Mediterranean coast to the Sahara.",
    "Portos fenícios (Tiro, Sídon, Biblos) e reinos sírio-hititas que criaram o alfabeto e navegaram até o Atlântico.":
        "Phoenician port cities (Tyre, Sidon, Byblos) and Syro-Hittite kingdoms that spread the alphabet and sailed to the Atlantic.",
    "Potência atlântica e mediterrânea (Marselha, Toulon, Córsega) com papel central da Idade Média ao século XX.":
        "Major Atlantic and Mediterranean power (Marseille, Toulon, Corsica) playing a central role from the Middle Ages to the 20th century.",
    "Potência do Mar Negro que disputou os Estreitos e os Balcãs com o Império Otomano.":
        "Eurasian empire and Black Sea power that contested the Balkans, the Caucasus, and the Turkish Straits with the Ottoman Empire.",
    "Potência eslavo-búlgara dos Balcãs, principal rival europeu do Império Bizantino.":
        "Medieval Bulgar-Slavic Balkan empire and principal European rival of the Byzantine Empire.",
    "Potência marítima e comercial europeia.":
        "Western European maritime and commercial power.",
    "Potência marítima fenício-púnica que dominou o Mediterrâneo Ocidental, Sicília, Sardenha e sul ibérico.":
        "Phoenician-Punic maritime empire dominating the Western Mediterranean, western Sicily, Sardinia, and southern Iberia.",
    "Potência marítima fenício-púnica rival de Roma nas Guerras Púnicas.":
        "Phoenician-Punic maritime superpower and chief rival of the Roman Republic in the Punic Wars.",
    "Potência mercantil holandesa com presença naval no Mediterrâneo.":
        "Dutch mercantile republic active in global shipping and Mediterranean naval and carrying trade.",
    "Potência militar alemã protagonista no século XIX.":
        "North German military power that spearheaded German unification in the 19th century.",
    "Potência militar do Cairo que deteve os mongóis, encerrou os Estados Cruzados e controlou o comércio de especiarias.":
        "Cairo-based military sultanate that halted the Mongols, ended the Levantine Crusader states, and controlled the Red Sea spice trade.",
    "Potência militar mesopotâmica que dominou do Crescente Fértil ao Levante e ao Egito.":
        "Mesopotamian military empire that forged hegemony across the Fertile Crescent, the Levant, and Egypt.",
    "Potência naval germânica sediada em Cartago que controlou o Norte da África, Sardenha, Córsega e Baleares.":
        "Germanic maritime kingdom based at Carthage that controlled North Africa, Sardinia, Corsica, and the Balearic Islands.",
    "Potência naval que controlou Gibraltar, Malta, Chipre e o Canal de Suez no Mediterrâneo.":
        "Global maritime power that secured the Mediterranean sea lane through Gibraltar, Malta, Cyprus, and the Suez Canal.",
    "Potência naval rival de Veneza e Pisa, dominante no Mar Tirreno e no comércio levantino.":
        "Ligurian maritime republic rivaling Venice and Pisa for mastery of the Tyrrhenian Sea and Levantine trade.",
    "Potência naval rival de Veneza, com colônias da Córsega ao Mar Negro (Caffa) e grande centro financeiro.":
        "Maritime and banking republic rivaling Venice, maintaining colonies from Corsica to the Aegean and Black Sea (Caffa).",
    "Povo autóctone de origem berbere das Ilhas Canárias.":
        "Indigenous Berber-related inhabitants of the Canary Islands prior to Castilian conquest.",
    "Povo germânico estabelecido no vale do Ródano.":
        "East Germanic people who established an early medieval kingdom in the Rhône Valley.",
    "Povo germânico oriental que migrou do Mar Negro para o Mediterrâneo.":
        "East Germanic people migrating from the Pontic steppes into the Roman Mediterranean world.",
    "Povo iraniano das estepes do Cáucaso que migrou até a Península Ibérica e Norte da África.":
        "Iranian steppe horsemen of the north Caucasus, branches of whom migrated across Europe to Iberia and North Africa.",
    "Povo itálico dos Apeninos centrais historicamente entrelaçado com as origens de Roma.":
        "Italic people of the central Apennines closely intertwined with the earliest traditions of Rome's founding.",
    "Povo nômade do norte do Mar Negro que invadiu a Anatólia na Idade do Ferro.":
        "Nomadic equestrian people from north of the Black Sea who raided Urartu, Phrygia, and Lydia in the Early Iron Age.",
    "Povo nômade núbio entre o Alto Egito e o Mar Vermelho.":
        "Nomadic Nubian desert people inhabiting the region between Upper Egypt, Lower Nubia, and the Red Sea.",
    "Povo pré-indo-europeu dos Pireneus ocidentais.":
        "Pre-Indo-European people of the western Pyrenees and the Bay of Biscay coast.",
    "Povo que se estabeleceu na bacia dos Cárpatos e fundou a Hungria.":
        "Uralic equestrian confederation that settled the Carpathian Basin in the late 9th century and founded Hungary.",
    "Povo seminômade fundador do Primeiro Império Búlgaro.":
        "Semi-nomadic Turkic steppe people whose Danube branch founded the First Bulgarian Empire.",
    "Povo seminômade túrquico das estepes pônticas, rival de Bizâncio e Kiev.":
        "Semi-nomadic Turkic confederation of the Pontic steppes that warred and traded with Byzantium and Kievan Rus'.",
    "Povoamentos neolíticos e calcolíticos no vale do Orontes, entre a Síria e a Anatólia.":
        "Neolithic and Chalcolithic settlements of the Amuq Plain along the lower Orontes between Syria and Anatolia.",
    "Povos berberes nômades do Saara central, condutores das rotas do ouro e do sal.":
        "Nomadic Berber confederations of the central Sahara who guided trans-Saharan gold and salt caravans.",
    "Povos caravaneiros das rotas transaarianas.":
        "Caravan-guiding nomadic communities of the trans-Saharan trade networks.",
    "Povos cavaleiros das estepes do norte do Mar Negro, parceiros comerciais das colônias gregas.":
        "Iranian equestrian nomads of the Pontic steppes, key grain and luxury trading partners of Black Sea Greek colonies.",
    "Povos cavaleiros das estepes que avançaram sobre o Danúbio e o Mar Negro.":
        "Eurasian steppe horse archers advancing westward across the Pontic steppes and the lower Danube.",
    "Povos da Península Ibérica (iberos, celtiberos e lusitanos) que resistiram a Cartago e a Roma.":
        "Indigenous peoples of the Iberian Peninsula (Iberians, Celtiberians, and Lusitanians) who fiercely resisted Carthage and Rome.",
    "Povos iranianos cavaleiros das estepes pônticas ao norte do Mar Negro.":
        "Iranian nomadic cavalry peoples dominating the Pontic-Caspian steppes north of the Black Sea.",
    "Povos traco-dácios do baixo Danúbio.":
        "Thraco-Dacian tribes inhabiting the Carpathian-Danubian region.",
    "Povos árabes do Levante e da Península Arábica.":
        "Arab tribes and oasis communities across the Syrian Desert and the Arabian Peninsula.",
    "Precursores dos citas nas estepes do Mar Negro.":
        "Early Iron Age steppe horsemen preceding classical Scythian dominance north of the Black Sea.",
    "Prefeitura das Gálias e Britânia governada por Constâncio Cloro durante a Tetrarquia.":
        "Northwestern Roman Tetrarchic realm covering Gaul and Britain under Caesar Constantius Chlorus.",
    "Primeira civilização grega da Idade do Bronze, centrada em Micenas, Pilos, Tirinto e Tebas.":
        "First Greek-speaking Bronze Age palace civilization, centered at Mycenae, Pylos, Tiryns, and Thebes.",
    "Primeiras grandes aldeias irrigadas e templos monumentais da Mesopotâmia.":
        "Earliest large-scale irrigated towns and monumental temple centers of prehistoric Mesopotamia.",
    "Primeiro Estado islâmico independente do Marrocos, fundador da cidade de Fez.":
        "First autonomous Islamic dynasty in Morocco and founder of the royal city of Fez.",
    "Primeiro grande califado hereditário (Damasco), que integrou Levante, Egito, Norte da África e Península Ibérica.":
        "First hereditary caliphate, ruling from Damascus and uniting the Levant, Egypt, North Africa, and the Iberian Peninsula.",
    "Primeiro grande império transcontinental da Antiguidade, de Ciro e Dario até as Guerras Médicas.":
        "First vast transcontinental empire of antiquity, founded by Cyrus the Great and organized under Darius I.",
    "Primeiro reino cristão do norte ibérico após 711, ponto de partida da Reconquista.":
        "First Christian kingdom established in northern Iberia after 711, birthplace of the Reconquista.",
    "Primeiro reino germânico medieval da Europa, sediado em Braga (norte de Portugal e Galiza).":
        "First post-Roman Germanic kingdom in Europe, centered at Braga across northern Portugal and Galicia.",
    "Primeiros agricultores neolíticos a navegar e colonizar a costa norte e ocidental do Mediterrâneo.":
        "Early Neolithic seafaring farmers who settled the northern and western coasts and islands of the Mediterranean.",
    "Principado lombardo mais duradouro do sul da Itália.":
        "Longest-enduring Lombard duchy and principality in southern Italy.",
    "Principado marítimo turco na costa do Mar Egeu antes da unificação otomana.":
        "Maritime Anatolian Turkish beylik on the Aegean coast prior to Ottoman unification.",
    "Principado medieval entre os Cárpatos e o Mar Negro.":
        "Romanian principality situated between the Eastern Carpathians, the Dniester, and the Black Sea.",
    "Principado montanhês do Adriático que resistiu ao domínio otomano.":
        "Mountainous Adriatic Balkan principality renowned for its long autonomy against Ottoman rule.",
    "Principado occitano do sul da França e litoral mediterrâneo (Languedoc).":
        "Major Occitan county of southern France stretching to the Mediterranean coast of Languedoc.",
    "Principado romano-berbere no Norte da África.":
        "Late antique Mauro-Roman principality in the mountains of western Algeria.",
    "Principado romeno ao norte do Danúbio, fronteira da cristandade frente aos otomanos.":
        "Romanian principality north of the lower Danube on the frontier with the Ottoman Empire.",
    "Principados comerciais da Síria cuja língua, o aramaico, tornou-se a língua franca do Oriente Próximo.":
        "Iron Age Syrian states whose Aramaic language and script became the lingua franca of the Near East.",
    "Principados da Península Arábica.":
        "Tribal emirates and oasis principalities of the Arabian Peninsula.",
    "Principal potência da Reconquista ibérica, unida a Aragão pelos Reis Católicos.":
        "Leading Christian kingdom of the Iberian Reconquista, dynastically united with Aragon under the Catholic Monarchs.",
    "Protetorado espanhol no norte do Marrocos junto ao Estreito de Gibraltar.":
        "Spanish protectorate across northern Morocco along the Rif coast and the Strait of Gibraltar.",
    "Província autônoma otomana no Mediterrâneo Central.":
        "Autonomous Ottoman province under the Husainid beys in the Central Mediterranean.",
    "Pólis gregas (Atenas, Esparta, Corinto, Siracusa) e colônias que espalharam filosofia, comércio e marinha pelo Mediterrâneo.":
        "Greek city-states (Athens, Sparta, Corinth, Syracuse) and colonies that spread civic politics, philosophy, and maritime trade across the Mediterranean.",
    "Ramo anatólio dos seljúcidas, precursor direto dos beilicatos turcos e do Império Otomano.":
        "Anatolian branch of the Seljuk dynasty centered at Konya, forerunner of the Anatolian beyliks and the Ottoman Empire.",
    "Rede cultural da Idade do Cobre e Bronze Inicial que conectou Portugal, Ibéria e Europa Ocidental.":
        "Copper and Early Bronze Age cultural network linking Atlantic Portugal and Iberia with Western and Central Europe.",
    "Rede de cidades-estado costeiras e comerciais do Levante, precursoras diretas dos fenícios.":
        "Network of Bronze Age Levantine coastal and trading city-states, direct predecessors of Iron Age Phoenicia.",
    "Rede marítima fenícia do Levante em pleno apogeu comercial no Mediterrâneo.":
        "Levantine Phoenician maritime network at the height of its Mediterranean commercial expansion.",
    "Redes culturais da Idade do Bronze na Europa.":
        "Interconnected Bronze Age communities and trade networks of northern and central Europe.",
    "Região balcânica disputada entre o Império Otomano e a Áustria-Hungria.":
        "Western Balkan territory contested between the Ottoman Empire and Austria-Hungary.",
    "Região central da Península Arábica.":
        "Central plateau region and oasis emirates of the Arabian Peninsula.",
    "Região costeira da Tripolitânia e Cirenaica.":
        "Central North African territory encompassing Tripolitania, Cyrenaica, and Fezzan.",
    "Região costeira do Mar Vermelho com as cidades sagradas de Meca e Medina.":
        "Western Arabian Red Sea province home to the holy cities of Mecca and Medina.",
    "Região costeira líbia integrada ao Império Otomano até a guerra ítalo-turca de 1911.":
        "Ottoman North African province on the Libyan coast until the Italo-Turkish War of 1911.",
    "Região grega no leste da Líbia centrada em Cirene, exportadora do valioso sílfio.":
        "Greek-colonized region of eastern Libya centered on Cyrene, famed in antiquity for exporting prized silphium.",
    "Região histórica caucasiana.":
        "Historic eastern Caucasian region between the Kura and Aras rivers.",
    "Reino anatólio da Idade do Ferro centrado em Górdio, famoso na lenda do rei Midas.":
        "Iron Age Anatolian kingdom centered at Gordion, celebrated in Greek legend for King Midas.",
    "Reino anatólio sediado em Sardes, inventor das primeiras moedas cunhadas da história.":
        "Western Anatolian kingdom ruled from Sardis, renowned for minting the earliest electrum, gold, and silver coinage.",
    "Reino asmoneu e herodiano na região da Palestina, integrado posteriormente ao Império Romano.":
        "Hasmonean and Herodian Jewish kingdom in Judea, subsequently incorporated into the Roman Empire.",
    "Reino balcânico ao norte da Macedônia, ponte estratégica entre o Adriático e o Danúbio.":
        "Central Balkan kingdom north of Macedon forming a strategic corridor between the Adriatic and the Danube.",
    "Reino berbere montanhês na Argélia que resistiu a vândalos, bizantinos e omíadas.":
        "Berber highland kingdom in eastern Algeria's Aurès Mountains that resisted Vandals, Byzantines, and Umayyads.",
    "Reino berbere no Norte da África (Argélia), célebre por sua cavalaria ligeira nas Guerras Púnicas.":
        "Amazigh kingdom in North Africa (Algeria), renowned for its swift light cavalry during the Punic Wars.",
    "Reino berbere no extremo oeste do Norte da África (Marrocos e Argélia ocidental).":
        "Ancient Berber kingdom of northwestern Africa spanning modern Morocco and western Algeria.",
    "Reino berbere no oeste da Argélia, elo entre o comércio do Saara e os portos mediterrâneos.":
        "Abdalwadid Berber kingdom centered at Tlemcen in western Algeria, linking trans-Saharan caravans with Mediterranean ports.",
    "Reino caucasiano medieval.":
        "Medieval Christian kingdom of the South Caucasus.",
    "Reino cristão caucasiano no leste do Mar Negro.":
        "Christian Caucasian kingdom bordering the eastern shore of the Black Sea.",
    "Reino cristão do noroeste ibérico do qual se destacou o Condado Portucalense.":
        "Christian kingdom of northwestern Iberia from which the County and later Kingdom of Portugal emerged.",
    "Reino cristão núbio ao sul do Egito.":
        "Late antique Christian Nubian kingdom immediately south of Egypt along the Nile.",
    "Reino da Bélgica independente desde 1830.":
        "Constitutional Kingdom of Belgium, independent since 1830.",
    "Reino da Europa Central com forte ligação ao Adriático e à resistência antiotomana.":
        "Central European monarchy closely tied to the Adriatic coast and centuries of frontier warfare against the Ottomans.",
    "Reino da Europa Centro-Oriental.":
        "Major kingdom of East-Central Europe.",
    "Reino da Hungria na Baixa Idade Média.":
        "Late medieval Kingdom of Hungary, a major power of Central and Southeastern Europe.",
    "Reino da Hungria sob Matias Corvino e seus sucessores.":
        "Renaissance Kingdom of Hungary under Matthias Corvinus and the Jagiellonian kings.",
    "Reino da costa adriática entre Bizâncio, Veneza e Hungria.":
        "Medieval Adriatic kingdom poised between Byzantium, Venice, and Hungary.",
    "Reino do sul da Arábia ligado ao comércio marítimo do Mar Vermelho.":
        "South Arabian kingdom dominating the incense trade and Red Sea maritime commerce in Late Antiquity.",
    "Reino do sul da Itália e Sicília sob Frederico II, centro intelectual e naval do Mediterrâneo.":
        "Hohenstaufen Kingdom of Sicily and southern Italy under Frederick II, an intellectual, administrative, and naval center of the Mediterranean.",
    "Reino do sul da Itália, eixo estratégico entre Aragão, Espanha e o Mediterrâneo Central.":
        "Southern Italian kingdom serving as a strategic linchpin of Aragonese and Spanish power in the Central Mediterranean.",
    "Reino dos Sérvios, Croatas e Eslovenos formado após a 1ª Guerra Mundial.":
        "South Slavic monarchy (Kingdom of Serbs, Croats, and Slovenes) established after World War I.",
    "Reino dos dácios nos Cárpatos e norte do Danúbio (Romênia), conquistado por Trajano em 106 d.C.":
        "Carpathian-Danubian kingdom of the Dacians (modern Romania), conquered by Roman Emperor Trajan in AD 106.",
    "Reino e ducado histórico no vale do Ródano.":
        "Historic kingdom and duchy spanning the Saône and Rhône valleys between France, the Alps, and the Mediterranean.",
    "Reino formado após o Congresso de Viena (1815–1830).":
        "Low Countries monarchy uniting the northern Netherlands and Belgium after the Congress of Vienna (1815–1830).",
    "Reino franco que deteve a expansão omíada em Poitiers e precedeu o Império Carolíngio.":
        "Frankish realm that halted Umayyad expansion at Tours-Poitiers (732) and laid the foundation for the Carolingian Empire.",
    "Reino germânico na bacia do Danúbio nos séculos V–VI.":
        "East Germanic kingdom settled in the eastern Carpathian and Danubian basin during the 5th and 6th centuries.",
    "Reino germânico no norte e centro da Itália entre os séculos VI e VIII.":
        "Germanic kingdom ruling northern and parts of central Italy from the late 6th to the late 8th century.",
    "Reino germânico que governou a Península Ibérica (incluindo Portugal) a partir de Toledo até 711.":
        "Germanic kingdom that ruled the Iberian Peninsula (including modern Portugal) from Toledo until 711.",
    "Reino greco-cita na Crimeia, grande exportador de trigo para Atenas e o Mediterrâneo.":
        "Greco-Scythian kingdom around the Kerch Strait and Crimea, vital grain exporter to Athens and the Aegean world.",
    "Reino helenístico da Trácia e Ásia Menor ocidental fundado pelo diádoco Lisímaco.":
        "Hellenistic kingdom spanning Thrace and western Asia Minor founded by Alexander's successor Lysimachus.",
    "Reino helenístico da Ásia Menor famoso pela Biblioteca de Pérgamo, pelo pergaminho e aliança com Roma.":
        "Attalid Hellenistic kingdom of western Asia Minor renowned for its Great Library, parchment production, and alliance with Rome.",
    "Reino helenístico no noroeste da Anatólia às margens do Bósforo e do Mar Negro.":
        "Hellenistic kingdom of northwestern Anatolia bordering the Propontis, Bosporus, and Black Sea.",
    "Reino histórico no Cáucaso oriental.":
        "Historic principality and shahdom of the eastern Caucasus along the Caspian coast.",
    "Reino insular multicultural (normando, suábio, aragonês) no coração geográfico do Mediterrâneo.":
        "Multicultural island and southern Italian kingdom (Norman, Hohenstaufen, and Aragonese) at the geographic crossroads of the Mediterranean.",
    "Reino insular produtor de cobre atacado durante o Colapso da Idade do Bronze.":
        "Copper-producing Cypriot kingdom raided during the upheavals of the Late Bronze Age Collapse.",
    "Reino interior da Anatólia central, encruzilhada entre o mundo helenístico, persa e romano.":
        "Inland kingdom of central Anatolia at the cultural and strategic crossroads of the Persian, Hellenistic, and Roman worlds.",
    "Reino iraniano no atual Azerbaijão, preservado após a conquista de Alexandre.":
        "Iranian kingdom in northwestern Iran and Azerbaijan that preserved local dynastic rule after Alexander's conquests.",
    "Reino liderado por Teodorico na Itália, Dalmácia e Provença antes da reconquista de Justiniano.":
        "Italian kingdom established by Theodoric the Great across Italy, Dalmatia, and Provence prior to Justinian's reconquest.",
    "Reino medieval e Estado balcânico moderno.":
        "Balkan nation-state rooted in a prominent medieval Orthodox kingdom.",
    "Reino mediterrâneo da Sardenha e Piemonte.":
        "Savoyard Mediterranean monarchy uniting the island of Sardinia with Piedmont and Savoy.",
    "Reino merovíngio na Gália que se consolidou como potência da Europa Ocidental.":
        "Merovingian Frankish kingdom in Gaul that emerged as the preeminent power of post-Roman Western Europe.",
    "Reino montanhês em torno do Lago Van (Armênia histórica), rival metalúrgico da Assíria.":
        "Highland Iron Age kingdom centered around Lake Van in the Armenian Highlands, famed for bronze working and rivalry with Assyria.",
    "Reino núbio medieval que manteve o tratado de paz (Baqt) com o Egito por séculos.":
        "Christian Nubian kingdom on the Dongola Reach that upheld the centuries-long Baqt peace and trade treaty with Islamic Egypt.",
    "Reino númida aliado decisivo de Roma contra Cartago na Batalha de Zama.":
        "Massylian Numidian kingdom under Masinissa whose cavalry proved decisive for Rome against Carthage at Zama (202 BC).",
    "Reino númida dos massesílios na Argélia ocidental durante a Segunda Guerra Púnica.":
        "Masaesylian Numidian kingdom in western Algeria ruled by King Syphax during the Second Punic War.",
    "Reino árabe das caravanas sediado em Petra, controlador do comércio de incenso e especiarias.":
        "Arab caravan kingdom centered at rock-cut Petra, controlling overland frankincense, myrrh, and spice routes to the Mediterranean.",
    "Reinos hebreus da Idade do Ferro no Levante meridional, centrados em Jerusalém e Samaria.":
        "Iron Age Hebrew kingdoms of the southern Levant centered at Jerusalem and Samaria.",
    "Reinos romano-berberes da Mauritânia na Antiguidade Tardia.":
        "Late antique Romano-Berber successor kingdoms across Mauretania in northwestern Africa.",
    "República Ucraniana no pós-Primeira Guerra Mundial.":
        "Ukrainian republic formed amid the collapse of the Russian and Austro-Hungarian empires after World War I.",
    "República da Áustria formada após o desmembramento do Império Austro-Húngaro.":
        "Austrian republic established in 1918–1919 after the dissolution of the Austro-Hungarian Empire.",
    "República formada em 1918 após a queda do Império Austro-Húngaro.":
        "Central European republic founded in 1918 following the dissolution of Austria-Hungary.",
    "República marítima da Ligúria em rápida expansão naval durante as Cruzadas.":
        "Ligurian maritime republic undergoing rapid naval and commercial expansion during the First Crusade.",
    "República mercantil e financeira com forte influência na Córsega, Egeu e Mar Negro.":
        "Mercantile and financial republic wielding wide influence across Corsica, the Aegean islands, and the Black Sea.",
    "República senatorial que transformou o Mediterrâneo na esfera de domínio romano.":
        "Senatorial republic whose legions and alliances turned the entire Mediterranean basin into Rome's sphere of hegemony.",
    "Rica civilização metalúrgica do sudoeste ibérico (Andaluzia e sul de Portugal), parceira comercial dos fenícios.":
        "Wealthy metal-rich civilization of southwestern Iberia (Andalusia and southern Portugal), a major trading partner of Phoenicia.",
    "Rico Estado do norte da Itália disputado entre França, Espanha e Áustria.":
        "Prosperous Lombard duchy of northern Italy contested among France, Spain, and Habsburg Austria.",
    "Segunda maior ilha do Mediterrâneo, disputada por fenícios, cartagineses, romanos, aragoneses e saboianos.":
        "Second-largest island of the Mediterranean, successively contested by Phoenicians, Carthaginians, Romans, Aragonese, and Savoyards.",
    "Sereníssima república marítima que dominou o Adriático, Creta, Chipre e o comércio de especiarias com o Levante.":
        "Most Serene Maritime Republic that dominated the Adriatic, Crete, Cyprus, and the lucrative Levantine spice trade.",
    "Sociedade calcolítica do Levante meridional, pioneira na metalurgia do cobre.":
        "Chalcolithic society of the southern Levant renowned for pioneering lost-wax copper metallurgy.",
    "Sultanato do extremo ocidental do Magrebe, guardião do Estreito de Gibraltar.":
        "Sharifian sultanate of the westernmost Maghreb, facing both the Atlantic and the Strait of Gibraltar.",
    "Talassocracia da Idade do Bronze sediada em Creta (Cnossos), potência marítima e comercial do Egeu.":
        "Bronze Age palace civilization centered on Crete (Knossos), premier maritime and commercial power of the Aegean.",
    "Talassocracia ibérica que controlou Catalunha, Valência, Baleares, Sardenha, Sicília e Nápoles.":
        "Iberian-Mediterranean composite monarchy uniting Aragon, Catalonia, Valencia, the Balearics, Sardinia, Sicily, and Naples.",
    "Território basco nos Pireneus ocidentais.":
        "Early medieval Basque duchy straddling the western Pyrenees and Gascony.",
    "Território colonial espanhol na costa atlântica do Saara.":
        "Spanish colonial territory along the northwestern Saharan coast facing the Atlantic.",
    "Território do Levante administrado pelo Reino Unido após a partilha otomana.":
        "Southern Levantine territory administered by Britain under a League of Nations mandate after Ottoman partition.",
    "Território do alto Nilo ao sul do Egito.":
        "Upper Nile region south of Egypt linking the Mediterranean world to interior Africa.",
    "Território dos povos trácios nos Balcãs orientais, vizinho da Macedônia e do Helesponto.":
        "Eastern Balkan homeland of the Thracian tribes bordering Macedon, the Aegean, the Hellespont, and the Black Sea.",
    "Território histórico de Cartago e Ifríquia no Mediterrâneo Central.":
        "Central Mediterranean North African land, historic heartland of ancient Carthage and medieval Ifriqiya.",
    "Território levantino sob mandato francês após 1920.":
        "Northern Levantine territory placed under French League of Nations mandate in 1920.",
    "Território magrebino no Mediterrâneo Ocidental.":
        "Central Maghreb territory bordering the Western Mediterranean and the Sahara.",
    "Território marítimo veneziano no alto Adriático.":
        "Early Venetian lagoon duchy and maritime territory at the head of the Adriatic Sea.",
    "Território mesopotâmico sob administração britânica após a 1ª Guerra Mundial.":
        "Mesopotamian territory placed under British administration following World War I.",
    "Tiro, Sídon e Biblos — navegadores que difundiram o alfabeto e fundaram colônias até Cádis e Cartago.":
        "Tyre, Sidon, and Byblos — master seafarers who diffused the phonetic alphabet and founded colonies as far west as Cádiz and Carthage.",
    "Tribos beduínas e caravaneiras da Arábia ligadas às rotas de incenso.":
        "Pastoralist and caravan-trading tribes of the Arabian Peninsula linked to ancient incense routes.",
    "Tribos e reinos da costa oriental do Mar Adriático, célebres pela navegação e pirataria antiga.":
        "Tribes and kingdoms of the eastern Adriatic seaboard, famed in antiquity for shipbuilding, seafaring, and piracy.",
    "União das tribos trácias sob um poderoso reino aliado e rival de Atenas e da Macedônia.":
        "Major union of Thracian tribes in the eastern Balkans, alternately ally and rival of classical Athens and Macedon.",
    "União polaco-lituana nos séculos XVI–XVIII.":
        "Elective Polish–Lithuanian federal monarchy spanning East-Central Europe from the 16th to the 18th century.",
    "Último grande império persa pré-islâmico, rival estratégico de Roma e Bizâncio por quatro séculos.":
        "Last great pre-Islamic Persian empire and strategic rival of the Roman and Byzantine empires for four centuries.",
    "Último reduto islâmico na Península Ibérica, famoso pelo palácio da Alhambra (até 1492).":
        "Last Islamic state on the Iberian Peninsula (1230–1492), celebrated for the Nasrid palaces of the Alhambra.",
    "Único império a unificar todas as margens do Mediterrâneo (Mare Nostrum), da Lusitânia à Mesopotâmia.":
        "The only empire in history to unite every shore of the Mediterranean (Mare Nostrum), from Lusitania to Mesopotamia.",

    # --- Peripheral Polities: Concise 1-Sentence Historical Descriptions (95) ---
    "Entidade histórica registrada na base cartográfica (Akatziri).":
        "Nomadic steppe confederation north of the Black Sea allied with and later subjugated by the Huns.",
    "Entidade histórica registrada na base cartográfica (Andronovo).":
        "Bronze Age Indo-Iranian steppe archaeological horizon stretching eastward from the Ural-Caspian region.",
    "Entidade histórica registrada na base cartográfica (Anglo-Saxons).":
        "Germanic peoples who migrated to post-Roman Britain and established the early medieval English kingdoms.",
    "Entidade histórica registrada na base cartográfica (Anhalt).":
        "Central German principality along the Elbe and Mulde rivers governed by the House of Ascania.",
    "Entidade histórica registrada na base cartográfica (Armorica).":
        "Late antique Celtic coastal region of northwestern Gaul corresponding to modern Brittany.",
    "Entidade histórica registrada na base cartográfica (Artsakh).":
        "Medieval Armenian highland principality in the eastern Lesser Caucasus.",
    "Entidade histórica registrada na base cartográfica (Astrakhan Khanate).":
        "Tatar khanate at the Volga estuary on the Caspian Sea formed after the fragmentation of the Golden Horde.",
    "Entidade histórica registrada na base cartográfica (Azerbaijan).":
        "Eastern South Caucasus state on the western shore of the Caspian Sea.",
    "Entidade histórica registrada na base cartográfica (Bantu).":
        "Bantu-speaking agricultural and ironworking communities of Sub-Saharan Africa.",
    "Entidade histórica registrada na base cartográfica (Bega).":
        "Cushitic-speaking nomadic pastoralists inhabiting the Red Sea Hills between Upper Egypt and Eritrea.",
    "Entidade histórica registrada na base cartográfica (Blue Horde).":
        "Western Jochid Mongol khanate dominating the Pontic-Caspian steppes within the Golden Horde.",
    "Entidade histórica registrada na base cartográfica (Boihaenum).":
        "Ancient Celtic and early Germanic territory centered in the Bohemian Basin.",
    "Entidade histórica registrada na base cartográfica (Boii).":
        "Prominent Celtic tribe settled across Cisalpine Gaul (northern Italy) and Bohemia.",
    "Entidade histórica registrada na base cartográfica (British Protectorate).":
        "Arab Gulf sheikhdoms under British maritime treaties and imperial protection in eastern Arabia.",
    "Entidade histórica registrada na base cartográfica (Broërec).":
        "Early medieval Breton kingdom along the southern coast of Brittany around Vannes.",
    "Entidade histórica registrada na base cartográfica (Brunswick).":
        "North German duchy ruled by the House of Welf following the Congress of Vienna.",
    "Entidade histórica registrada na base cartográfica (Cantia).":
        "Early Anglo-Saxon kingdom in southeastern Britain facing the Strait of Dover.",
    "Entidade histórica registrada na base cartográfica (Caucasian Alans).":
        "Iranian-speaking Alanian confederation controlling key mountain passes of the North Caucasus.",
    "Entidade histórica registrada na base cartográfica (Celtic kingdoms).":
        "Gaelic provincial kingdoms of medieval Ireland prior to full Anglo-Norman expansion.",
    "Entidade histórica registrada na base cartográfica (Czechs).":
        "Early medieval West Slavic tribes of the Bohemian Basin.",
    "Entidade histórica registrada na base cartográfica (Derbent).":
        "Fortified Islamic emirate guarding the strategic Caspian coastal pass at Derbent in the eastern Caucasus.",
    "Entidade histórica registrada na base cartográfica (Duchy of Swabia).":
        "Medieval German stem duchy spanning southwestern Germany, Alsace, and eastern Switzerland.",
    "Entidade histórica registrada na base cartográfica (Dumnonia).":
        "Post-Roman Brittonic kingdom in southwestern Britain encompassing Cornwall and Devon.",
    "Entidade histórica registrada na base cartográfica (Dumonii).":
        "Brittonic Celtic tribe of southwestern Britain active in ancient tin trade routes.",
    "Entidade histórica registrada na base cartográfica (Durdzuks).":
        "Medieval Nakh highland communities inhabiting the central North Caucasus mountains.",
    "Entidade histórica registrada na base cartográfica (Electoral Hesse).":
        "Central German principality (Hesse-Kassel) restored after the Congress of Vienna.",
    "Entidade histórica registrada na base cartográfica (Emirate of Bin Shal'an).":
        "Bedouin tribal emirate of the Ruwallah confederation in the northern Arabian and Syrian Desert.",
    "Entidade histórica registrada na base cartográfica (English territory).":
        "Territories of the late medieval Kingdom of England.",
    "Entidade histórica registrada na base cartográfica (Essex).":
        "Anglo-Saxon kingdom of the East Saxons north of the Thames estuary.",
    "Entidade histórica registrada na base cartográfica (Franche-Comté).":
        "Free County of Burgundy in eastern France between the Saône Valley and the Jura Mountains.",
    "Entidade histórica registrada na base cartográfica (French Equatorial Africa).":
        "Federation of French colonial possessions extending from Central Africa northward into the Chad-Saharan borderlands.",
    "Entidade histórica registrada na base cartográfica (Frisians).":
        "Early medieval Germanic coastal people along the North Sea renowned for maritime commerce.",
    "Entidade histórica registrada na base cartográfica (Geneva).":
        "Independent Alpine city-republic on Lake Geneva and major intellectual hub of Reformed Protestantism.",
    "Entidade histórica registrada na base cartográfica (Goghtn).":
        "Historic Armenian district along the middle Aras River valley in the South Caucasus.",
    "Entidade histórica registrada na base cartográfica (Grand Duchy of Hesse).":
        "German grand duchy on the middle Rhine governed from Darmstadt.",
    "Entidade histórica registrada na base cartográfica (Habsburg Netherlands).":
        "Low Countries provinces ruled by the Spanish and Austrian Habsburgs, a major hub of European commerce.",
    "Entidade histórica registrada na base cartográfica (Hail).":
        "North Arabian Rashidi emirate of Jabal Shammar centered on the oasis city of Ha'il.",
    "Entidade histórica registrada na base cartográfica (Hohenzollern).":
        "Swabian ancestral principalities of the House of Hohenzollern in southwestern Germany.",
    "Entidade histórica registrada na base cartográfica (Iranian pastoralists).":
        "Nomadic Indo-Iranian pastoralist communities inhabiting the steppes east of the Caspian Sea.",
    "Entidade histórica registrada na base cartográfica (Irlanda).":
        "Early medieval Gaelic kingdoms of the island of Ireland, renowned for monastic scholarship.",
    "Entidade histórica registrada na base cartográfica (Kakheti-Hereti).":
        "Medieval eastern Georgian kingdom in the Alazani and Iori valleys south of the Greater Caucasus.",
    "Entidade histórica registrada na base cartográfica (Karasuk culture).":
        "Late Bronze Age Eurasian steppe metallurgical culture east of the Caspian periphery.",
    "Entidade histórica registrada na base cartográfica (Kelteminar culture).":
        "Neolithic hunting and fishing culture of the lower Amu Darya and Transcaspian desert oases.",
    "Entidade histórica registrada na base cartográfica (Kent).":
        "Anglo-Saxon kingdom in southeastern England closely linked to continental Frankish trade.",
    "Entidade histórica registrada na base cartográfica (Khiva Khanate).":
        "Central Asian Uzbek khanate centered in the Khwarazm oasis east of the Caspian Sea.",
    "Entidade histórica registrada na base cartográfica (Khundzi).":
        "Medieval highland polity (Sarir) in the Avar mountains of Dagestan in the northeastern Caucasus.",
    "Entidade histórica registrada na base cartográfica (Leks).":
        "Lezgian mountain communities of the eastern Greater Caucasus and southern Dagestan.",
    "Entidade histórica registrada na base cartográfica (Lippe-Detmold).":
        "German principality in eastern Westphalia governed from Detmold.",
    "Entidade histórica registrada na base cartográfica (Lithuania).":
        "Expanding Baltic grand duchy that grew into one of late medieval Eastern Europe's largest states.",
    "Entidade histórica registrada na base cartográfica (Maan).":
        "Arabian caravan trading polity along the western Arabian incense route.",
    "Entidade histórica registrada na base cartográfica (Maskat).":
        "Medieval eastern Caucasian coastal district (Maskut/Mushkur) south of Derbent along the Caspian Sea.",
    "Entidade histórica registrada na base cartográfica (Massa).":
        "Northwestern Tuscan coastal duchy famed for the marble quarries of Carrara.",
    "Entidade histórica registrada na base cartográfica (Mecklenburg-Schwerin).":
        "North German grand duchy along the southwestern coast of the Baltic Sea.",
    "Entidade histórica registrada na base cartográfica (Mecklenburg-Strelitz).":
        "North German grand duchy in eastern Mecklenburg established within the German Confederation.",
    "Entidade histórica registrada na base cartográfica (Mercia).":
        "Anglo-Saxon kingdom of the English Midlands that held hegemony over southern England in the 8th century.",
    "Entidade histórica registrada na base cartográfica (Moravians).":
        "West Slavic tribes of the Morava River basin, nucleus of the 9th-century Great Moravian realm.",
    "Entidade histórica registrada na base cartográfica (Mordvinians).":
        "Finno-Ugric Mordvin peoples inhabiting the forest-steppe between the Oka and middle Volga rivers.",
    "Entidade histórica registrada na base cartográfica (Muscat).":
        "Maritime Arab state of southeastern Arabia active across Persian Gulf and Indian Ocean trade networks.",
    "Entidade histórica registrada na base cartográfica (Nassau).":
        "Western German duchy situated between the Rhine, Main, and Lahn rivers.",
    "Entidade histórica registrada na base cartográfica (Nemay).":
        "Sub-Neolithic foraging and pottery-making culture of the Neman and upper Pripyat river basins.",
    "Entidade histórica registrada na base cartográfica (Neustria).":
        "Western Frankish sub-kingdom of Merovingian Gaul between the Loire and the Seine.",
    "Entidade histórica registrada na base cartográfica (Nogai Horde).":
        "Nomadic Kipchak-Nogai confederation roaming the steppes between the north Caucasus, Volga, and Caspian Sea.",
    "Entidade histórica registrada na base cartográfica (Oghuz).":
        "Nomadic Oghuz Turkic confederation of the Transcaspian steppes from which the Seljuks emerged.",
    "Entidade histórica registrada na base cartográfica (Oldenburg).":
        "Northwestern German grand duchy bordering the North Sea and Lower Weser.",
    "Entidade histórica registrada na base cartográfica (Other Rus Principalities).":
        "Appanage East Slavic principalities formed during the political fragmentation of Kievan Rus'.",
    "Entidade histórica registrada na base cartográfica (Palatinate).":
        "Rhenish German territory on the left bank of the middle Rhine.",
    "Entidade histórica registrada na base cartográfica (Polanes).":
        "West Slavic tribe of Greater Poland around Gniezno and Poznań that formed the core of the Polish state.",
    "Entidade histórica registrada na base cartográfica (Pomerania).":
        "West Slavic duchy along the southern shore of the Baltic Sea.",
    "Entidade histórica registrada na base cartográfica (Pomeranian culture).":
        "Early Iron Age archaeological culture of northern Poland famed for face-urn cremation burials.",
    "Entidade histórica registrada na base cartográfica (Pontremoli).":
        "Strategic Apennine pass territory between Tuscany, Emilia, and Liguria.",
    "Entidade histórica registrada na base cartográfica (Principality of Galicia-Volhynia).":
        "Southwestern Rus' principality (later Kingdom of Ruthenia) linking the Carpathians to Black Sea trade.",
    "Entidade histórica registrada na base cartográfica (Principality of Kyiv).":
        "Historic East Slavic core principality on the middle Dnieper centered on Kyiv.",
    "Entidade histórica registrada na base cartográfica (Prussians).":
        "Indigenous Baltic tribes inhabiting the southeastern Baltic region prior to the Northern Crusades.",
    "Entidade histórica registrada na base cartográfica (Republic of Kraków).":
        "Autonomous city-republic established at Kraków by the Congress of Vienna (1815–1846).",
    "Entidade histórica registrada na base cartográfica (Republic of the Seven Zenden).":
        "Independent Alpine federation of Upper Valais allied with the Old Swiss Confederacy, controlling the Simplon Pass.",
    "Entidade histórica registrada na base cartográfica (Ryazan).":
        "East Slavic principality on the Oka River frontier facing the Pontic-Caspian steppes.",
    "Entidade histórica registrada na base cartográfica (Sabirs).":
        "Nomadic Turkic steppe people north of the Caucasus who fought as allies and mercenaries in Byzantine-Sasanian wars.",
    "Entidade histórica registrada na base cartográfica (Severians).":
        "East Slavic tribal union settled along the Desna, Seym, and Sula rivers northeast of Kyiv.",
    "Entidade histórica registrada na base cartográfica (Skirii).":
        "East Germanic tribe between the Carpathians and Black Sea from whose ranks Odoacer later emerged.",
    "Entidade histórica registrada na base cartográfica (Songhai).":
        "West African empire centered on Gao and Timbuktu controlling the southern termini of trans-Saharan trade.",
    "Entidade histórica registrada na base cartográfica (South Russia).":
        "Anti-Bolshevik White Russian administration based in Crimea during the Russian Civil War (1919–1920).",
    "Entidade histórica registrada na base cartográfica (Syunik).":
        "Medieval Armenian highland kingdom in southeastern Armenia known for fortified monasteries such as Tatev.",
    "Entidade histórica registrada na base cartográfica (Tashir).":
        "Medieval Armenian Bagratid Kingdom of Tashir-Dzoraget (Lori) in the northern Armenian-Georgian marchlands.",
    "Entidade histórica registrada na base cartográfica (Thuringia).":
        "Patchwork of Ernestine Saxon and Reuss principalities across Thuringia in central Germany.",
    "Entidade histórica registrada na base cartográfica (Trucial Oman).":
        "Arab sheikhdoms of the southern Persian Gulf coast bound by maritime truces with the British Empire.",
    "Entidade histórica registrada na base cartográfica (Turan).":
        "Transcaspian steppe and desert region east of the Caspian Sea inhabited by Turkmen tribes.",
    "Entidade histórica registrada na base cartográfica (Turingians).":
        "Early medieval Germanic kingdom in central Germany prior to Frankish conquest in 531.",
    "Entidade histórica registrada na base cartográfica (Volga Bulgars).":
        "Islamic Bulgar trading state at the Volga-Kama confluence linking northern forests with Caspian and Near Eastern markets.",
    "Entidade histórica registrada na base cartográfica (Waldeck).":
        "Small central German principality situated between Westphalia and Hesse.",
    "Entidade histórica registrada na base cartográfica (Welsh).":
        "Brittonic kingdoms and principalities of medieval Wales, including Gwynedd, Powys, and Deheubarth.",
    "Entidade histórica registrada na base cartográfica (Wessex).":
        "Anglo-Saxon kingdom of the West Saxons in southern England that later unified the English realm.",
    "Entidade histórica registrada na base cartográfica (Western Gokturk Khaganate).":
        "Western wing of the Göktürk Empire extending across Central Asia to the Caspian-Pontic steppes.",
    "Entidade histórica registrada na base cartográfica (Wetzlar).":
        "Rhenish German principality centered on Aschaffenburg, Frankfurt, and Wetzlar.",
    "Entidade histórica registrada na base cartográfica (White Horde).":
        "Eastern Jochid Mongol khanate across the Kazakh and Ural-Caspian steppes.",
    "Entidade histórica registrada na base cartográfica (White Russia).":
        "Belarusian territory in Eastern Europe following World War I.",
}


def resolve_nome_en(nome_pt: str) -> str:
    if nome_pt in NOME_EN_MAP:
        return NOME_EN_MAP[nome_pt]
    raise KeyError(f"Unmapped territory `nome`: {nome_pt!r}")


def resolve_resumo_en(resumo_pt: str, nome_pt: str) -> str:
    if resumo_pt in RESUMO_EN_MAP:
        return RESUMO_EN_MAP[resumo_pt]
    if resumo_pt.startswith(FALLBACK_PT_PREFIX) and resumo_pt.endswith(")."):
        raw_name = resumo_pt[len(FALLBACK_PT_PREFIX):-2]
        return f"Historical polity recorded in the cartographic dataset ({raw_name})."
    raise KeyError(f"Unmapped territory `resumoLocal` for {nome_pt!r}: {resumo_pt!r}")


def insert_bilingual_props(obj: dict) -> dict:
    """Return a new dict preserving exact key order while placing `nomeEn`
    immediately after `nome` and `resumoLocalEn` immediately after `resumoLocal`.
    All existing keys and values are preserved identically.
    """
    nome_pt = obj["nome"]
    resumo_pt = obj["resumoLocal"]
    nome_en = resolve_nome_en(nome_pt)
    resumo_en = resolve_resumo_en(resumo_pt, nome_pt)

    out = {}
    for k, v in obj.items():
        if k in ("nomeEn", "resumoLocalEn"):
            continue
        out[k] = v
        if k == "nome":
            out["nomeEn"] = nome_en
        elif k == "resumoLocal":
            out["resumoLocalEn"] = resumo_en
    return out


def validate_map_labels() -> None:
    for pt_name, en_name in NOME_EN_MAP.items():
        stripped = re.sub(r"\s*\([^)]*\)", "", en_name).strip()
        if not stripped or "  " in stripped:
            raise ValueError(
                f"Invalid stripped map label for {pt_name!r} -> {en_name!r} (stripped={stripped!r})"
            )


def apply_to_index() -> int:
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        items = json.load(f)

    updated = [insert_bilingual_props(item) for item in items]

    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)

    return len(updated)


def apply_to_eras() -> tuple[int, int]:
    era_files = sorted(ERAS_DIR.glob("*.geojson"), key=lambda p: int(p.stem))
    total_features = 0

    for era_path in era_files:
        with open(era_path, "r", encoding="utf-8") as f:
            geojson = json.load(f)

        for feat in geojson.get("features", []):
            feat["properties"] = insert_bilingual_props(feat["properties"])
            total_features += 1

        # Keep single-line compact GeoJSON matching build_basemaps.py output
        with open(era_path, "w", encoding="utf-8") as f:
            json.dump(geojson, f, ensure_ascii=False)

    return len(era_files), total_features


def main() -> None:
    validate_map_labels()
    idx_count = apply_to_index()
    era_count, feat_count = apply_to_eras()
    print(
        f"Applied bilingual English fields (`nomeEn`, `resumoLocalEn`) to "
        f"{idx_count} index items in {INDEX_PATH.name} and "
        f"{feat_count} features across {era_count} era GeoJSON files."
    )


if __name__ == "__main__":
    main()
