import hashlib
import json
from pathlib import Path

from shapely.geometry import GeometryCollection, MultiPolygon, Polygon, box, mapping, shape
from shapely.ops import unary_union
from shapely.validation import make_valid

ROOT_DIR = Path(__file__).resolve().parent.parent
BASEMAPS_DIR = ROOT_DIR / "scripts" / "cache" / "historical_basemaps"
LAND_CACHE = ROOT_DIR / "scripts" / "cache" / "ne_50m_land.geojson"
ERAS_DIR = ROOT_DIR / "data" / "eras"
INDEX_OUT = ROOT_DIR / "data" / "territories_index.json"

# Recorte amplo do Mediterrâneo (Portugal/Atlântico até Mesopotâmia/Mar Negro)
MED_BBOX = box(-15.0, 21.0, 52.0, 53.0)

# 33 recortes históricos de 7000 a.C. a 1922 d.C.
ERA_SPECS = [
    {"id": "neolitico",      "year": -5000, "src": "world_bc5000.geojson", "anoInicio": -7000, "anoFim": -3501, "eraName": "Neolítico Mediterrâneo"},
    {"id": "bronze_antigo",  "year": -3000, "src": "world_bc3000.geojson", "anoInicio": -3500, "anoFim": -2401, "eraName": "Bronze Antigo"},
    {"id": "bronze_medio",   "year": -2000, "src": "world_bc2000.geojson", "anoInicio": -2400, "anoFim": -1651, "eraName": "Bronze Médio"},
    {"id": "bronze_recente", "year": -1500, "src": "world_bc1500.geojson", "anoInicio": -1650, "anoFim": -1301, "eraName": "Bronze Recente"},
    {"id": "troia",          "year": -1200, "src": "world_bc1500.geojson", "anoInicio": -1300, "anoFim": -1101, "eraName": "Era de Troia"},
    {"id": "ferro_inicial",  "year": -1000, "src": "world_bc1000.geojson", "anoInicio": -1100, "anoFim": -801,  "eraName": "Idade do Ferro"},
    {"id": "arcaica",        "year": -700,  "src": "world_bc700.geojson",  "anoInicio": -800,  "anoFim": -581,  "eraName": "Expansão Fenícia e Grega"},
    {"id": "classica",       "year": -500,  "src": "world_bc500.geojson",  "anoInicio": -580,  "anoFim": -351,  "eraName": "Grécia Clássica & Pérsia"},
    {"id": "alexandre",      "year": -323,  "src": "world_bc323.geojson",  "anoInicio": -350,  "anoFim": -311,  "eraName": "Alexandre, o Grande"},
    {"id": "helenistico",    "year": -300,  "src": "world_bc300.geojson",  "anoInicio": -310,  "anoFim": -241,  "eraName": "Reinos Helenísticos"},
    {"id": "punicas",        "year": -200,  "src": "world_bc200.geojson",  "anoInicio": -240,  "anoFim": -141,  "eraName": "Guerras Púnicas"},
    {"id": "republica",      "year": -100,  "src": "world_bc100.geojson",  "anoInicio": -140,  "anoFim": -31,   "eraName": "República Romana Tardia"},
    {"id": "augusto",        "year": -1,    "src": "world_bc1.geojson",    "anoInicio": -30,   "anoFim": 50,    "eraName": "Império de Augusto"},
    {"id": "imperio_auge",   "year": 100,   "src": "world_100.geojson",    "anoInicio": 51,    "anoFim": 250,   "eraName": "Auge de Roma (Mare Nostrum)"},
    {"id": "tetrarquia",     "year": 300,   "src": "world_300.geojson",    "anoInicio": 251,   "anoFim": 360,   "eraName": "Tetrarquia & Sassânidas"},
    {"id": "divisao_roma",   "year": 400,   "src": "world_400.geojson",    "anoInicio": 361,   "anoFim": 460,   "eraName": "Divisão do Império Romano"},
    {"id": "reinos_germ",    "year": 500,   "src": "world_500.geojson",    "anoInicio": 461,   "anoFim": 540,   "eraName": "Reinos Germânicos & Bizâncio"},
    {"id": "bizantino",      "year": 600,   "src": "world_600.geojson",    "anoInicio": 541,   "anoFim": 640,   "eraName": "Império Bizantino (Justiniano)"},
    {"id": "omiada",         "year": 700,   "src": "world_700.geojson",    "anoInicio": 641,   "anoFim": 755,   "eraName": "Califado Omíada"},
    {"id": "carolingio",     "year": 800,   "src": "world_800.geojson",    "anoInicio": 756,   "anoFim": 920,   "eraName": "Carolíngios, Abássidas & Al-Andalus"},
    {"id": "ano_mil",        "year": 1000,  "src": "world_1000.geojson",   "anoInicio": 921,   "anoFim": 1060,  "eraName": "Califado de Córdoba & Fatímidas"},
    {"id": "cruzadas_1",     "year": 1100,  "src": "world_1100.geojson",   "anoInicio": 1061,  "anoFim": 1160,  "eraName": "Primeira Cruzada & Almorávidas"},
    {"id": "cruzadas_2",     "year": 1200,  "src": "world_1200.geojson",   "anoInicio": 1161,  "anoFim": 1260,  "eraName": "Portugal, Almôadas & Aiúbidas"},
    {"id": "mamelucos",      "year": 1300,  "src": "world_1300.geojson",   "anoInicio": 1261,  "anoFim": 1360,  "eraName": "Mamelucos, Aragão & Veneza"},
    {"id": "pre_otomano",    "year": 1400,  "src": "world_1400.geojson",   "anoInicio": 1361,  "anoFim": 1452,  "eraName": "Ascensão Otomana & Avis"},
    {"id": "renascimento",   "year": 1492,  "src": "world_1492.geojson",   "anoInicio": 1453,  "anoFim": 1515,  "eraName": "Queda de Constantinopla & Navegações"},
    {"id": "solimao",        "year": 1530,  "src": "world_1530.geojson",   "anoInicio": 1516,  "anoFim": 1570,  "eraName": "Solimão & Carlos V"},
    {"id": "lepanto",        "year": 1600,  "src": "world_1600.geojson",   "anoInicio": 1571,  "anoFim": 1660,  "eraName": "Pós-Lepanto & União Ibérica"},
    {"id": "barroco",        "year": 1700,  "src": "world_1700.geojson",   "anoInicio": 1661,  "anoFim": 1788,  "eraName": "Impérios Barrocos"},
    {"id": "viena",          "year": 1815,  "src": "world_1815.geojson",   "anoInicio": 1789,  "anoFim": 1859,  "eraName": "Pós-Napoleão (Congresso de Viena)"},
    {"id": "nacionalismos",  "year": 1880,  "src": "world_1880.geojson",   "anoInicio": 1860,  "anoFim": 1910,  "eraName": "Unificação Italiana & Colonialismo"},
    {"id": "primeira_guerra","year": 1914,  "src": "world_1914.geojson",   "anoInicio": 1911,  "anoFim": 1918,  "eraName": "Primeira Guerra Mundial"},
    {"id": "fim_otomano",    "year": 1920,  "src": "world_1920.geojson",   "anoInicio": 1919,  "anoFim": 1922,  "eraName": "Fim do Império Otomano"},
]

# Dicionário curado PT-BR: nome original -> (nome_pt, cor_hex, wikiSlug_pt, wikiSlug_en, resumoLocal)
POLITY_META = {
    # --- Civilizações Pré-Históricas e Idade do Bronze ---
    "Cardial Ware culture": ("Cultura da Cerâmica Cardial", "#c08457", "Cerâmica_cardial", "Cardium_pottery", "Primeiros agricultores neolíticos a navegar e colonizar a costa norte e ocidental do Mediterrâneo."),
    "Stentinello culture": ("Cultura de Stentinello", "#b4784c", "Sicília", "Stentinello_culture", "Cultura neolítica do sul da Itália e Sicília ligada às redes marítimas da obsidiana."),
    "La Almagra culture": ("Cultura de La Almagra", "#a86b42", "Pré-história_da_Península_Ibérica", "Prehistoric_Iberia", "Cultura neolítica da Andaluzia e sul ibérico marcada pela cerâmica polida vermelha."),
    "Dimini": ("Cultura de Dimini (Tessália)", "#d49b54", "Dimini", "Dimini", "Comunidades neolíticas fortificadas na Tessália, precursoras das sociedades do Egeu."),
    "Amuq D": ("Cultura de Amuq (Levante)", "#c88a4b", "Levante_(geografia)", "Amuq", "Povoamentos neolíticos e calcolíticos no vale do Orontes, entre a Síria e a Anatólia."),
    "Ghassul": ("Cultura Ghassuliana (Levante)", "#d19c52", "Calcolítico", "Ghassulian", "Sociedade calcolítica do Levante meridional, pioneira na metalurgia do cobre."),
    "Naquada I": ("Cultura de Nacada (Pré-Dinástico)", "#d9a441", "Cultura_de_Nacada", "Naqada", "Cultura pré-dinástica do Alto Egito que lançou as bases da unificação faraônica."),
    "Ubaid": ("Período de Ubaid (Mesopotâmia)", "#b8860b", "Período_de_Ubaid", "Ubaid_period", "Primeiras grandes aldeias irrigadas e templos monumentais da Mesopotâmia."),
    "Beaker": ("Cultura Campaniforme", "#b45309", "Cultura_campaniforme", "Bell_Beaker_culture", "Rede cultural da Idade do Cobre e Bronze Inicial que conectou Portugal, Ibéria e Europa Ocidental."),
    "Minoan": ("Civilização Minoica (Creta)", "#0ea5e9", "Civilização_minoica", "Minoan_civilization", "Talassocracia da Idade do Bronze sediada em Creta (Cnossos), potência marítima e comercial do Egeu."),
    "Cycladic": ("Civilização Cicládica", "#38bdf8", "Civilização_cicládica", "Cycladic_culture", "Cultura insular do Mar Egeu célebre pela navegação precoce e esculturas em mármore."),
    "Egypt": ("Egito Antigo", "#d97706", "Egito_Antigo", "Ancient_Egypt", "Civilização do Vale do Nilo, potência agrícola, arquitetônica e comercial do Mediterrâneo Oriental."),
    "Hittites": ("Império Hitita", "#92400e", "Império_Hitita", "Hittites", "Grande potência indo-europeia da Anatólia central, rival do Egito pelo controle da Síria e Levante."),
    "Hurrian Kingdoms": ("Reinos Hurritas / Mitani", "#b45309", "Mitani", "Mitanni", "Confederação hurrita no norte da Mesopotâmia e Síria, renomada pela cavalaria de carros de guerra."),
    "Canaan": ("Canaã (Cidades Cananeias)", "#0d9488", "Canaã", "Canaan", "Rede de cidades-estado costeiras e comerciais do Levante, precursoras diretas dos fenícios."),
    "Ur": ("Terceira Dinastia de Ur (Suméria)", "#ca8a04", "Terceira_dinastia_de_Ur", "Third_Dynasty_of_Ur", "Império sumério no sul da Mesopotâmia, marcado por zigurates, leis escritas e amplo comércio."),
    "Elam": ("Império Elamita", "#a16207", "Elão", "Elam", "Antiga civilização no sudoeste do Irã, vizinha e rival da Suméria, Babilônia e Assíria."),
    "Assyria": ("Império Assírio", "#7f1d1d", "Assíria", "Assyria", "Potência militar mesopotâmica que dominou do Crescente Fértil ao Levante e ao Egito."),
    "Babylonia": ("Império Babilônico", "#b91c1c", "Babilônia", "Babylonia", "Grande civilização da Mesopotâmia célebre por Hamurabi, Nabucodonosor e astronomia avançada."),
    "Urartu": ("Reino de Urartu", "#9a3412", "Urartu", "Urartu", "Reino montanhês em torno do Lago Van (Armênia histórica), rival metalúrgico da Assíria."),
    "Phrygians": ("Reino da Frígia", "#c2410c", "Frígia", "Phrygia", "Reino anatólio da Idade do Ferro centrado em Górdio, famoso na lenda do rei Midas."),
    "Arameans": ("Reinos Arameus", "#0f766e", "Arameus", "Arameans", "Principados comerciais da Síria cuja língua, o aramaico, tornou-se a língua franca do Oriente Próximo."),
    "state societies and Aramaean kingdoms": ("Cidades Fenícias e Reinos do Levante", "#0f766e", "Fenícios", "Phoenicia", "Portos fenícios (Tiro, Sídon, Biblos) e reinos sírio-hititas que criaram o alfabeto e navegaram até o Atlântico."),
    "Kingdom of David and Solomon": ("Reinos de Israel e Judá", "#2563eb", "Reino_de_Israel", "Kingdom_of_Israel_(united_monarchy)", "Reinos hebreus da Idade do Ferro no Levante meridional, centrados em Jerusalém e Samaria."),
    "Kush": ("Reino de Cuxe (Núbia)", "#b45309", "Reino_de_Cuxe", "Kingdom_of_Kush", "Civilização núbia no alto Nilo que chegou a governar o Egito na 25ª Dinastia."),
    "Meroe": ("Reino de Méroe", "#a16207", "Méroe", "Meroë", "Centro real cuxita no Sudão antigo, famoso pelas pirâmides núbias e metalurgia do ferro."),
    "Anatolian tribes": ("Povos da Anatólia", "#9a3412", "Anatólia", "Ancient_Anatolia", "Confederações anatólio-luvitas da Idade do Bronze no oeste e sul da Ásia Menor."),
    "Semites": ("Povos Semitas do Levante", "#0f766e", "Semitas", "Semitic_people", "Comunidades semitas urbanas e pastoris distribuídas entre o Levante e a Mesopotâmia."),

    # --- Mundo Clássico e Helenístico ---
    "Greek city-states": ("Cidades-Estado Gregas", "#2563eb", "Grécia_Antiga", "Ancient_Greece", "Pólis gregas (Atenas, Esparta, Corinto, Siracusa) e colônias que espalharam filosofia, comércio e marinha pelo Mediterrâneo."),
    "Achaemenid Empire": ("Império Persa Aquemênida", "#059669", "Império_Aquemênida", "Achaemenid_Empire", "Primeiro grande império transcontinental da Antiguidade, de Ciro e Dario até as Guerras Médicas."),
    "Carthaginian Empire": ("Império Cartaginês", "#7c3aed", "Cartago", "Ancient_Carthage", "Potência marítima fenício-púnica que dominou o Mediterrâneo Ocidental, Sicília, Sardenha e sul ibérico."),
    "Carthage": ("Império Cartaginês", "#7c3aed", "Cartago", "Ancient_Carthage", "Potência marítima fenício-púnica rival de Roma nas Guerras Púnicas."),
    "Etrurians": ("Civilização Etrusca", "#c2410c", "Etruscos", "Etruscan_civilization", "Confederação de cidades na Toscana e Itália central que influenciou profundamente a fundação de Roma."),
    "Sabines": ("Sabinos", "#d97706", "Sabinos", "Sabines", "Povo itálico dos Apeninos centrais historicamente entrelaçado com as origens de Roma."),
    "Sabini": ("Sabinos", "#d97706", "Sabinos", "Sabines", "Povo itálico dos Apeninos centrais historicamente entrelaçado com as origens de Roma."),
    "Samnites": ("Samnitas", "#b45309", "Samnitas", "Samnites", "Confederação guerreira do sul da Itália que travou três grandes guerras contra a expansão romana."),
    "Illyrians": ("Ilírios", "#0284c7", "Ilírios", "Illyrians", "Tribos e reinos da costa oriental do Mar Adriático, célebres pela navegação e pirataria antiga."),
    "Thrace": ("Trácia (Reino Odrísio)", "#6d28d9", "Trácia", "Thrace", "Território dos povos trácios nos Balcãs orientais, vizinho da Macedônia e do Helesponto."),
    "Odrysian Kingdom": ("Reino Odrísio da Trácia", "#6d28d9", "Reino_Odrísio", "Odrysian_kingdom", "União das tribos trácias sob um poderoso reino aliado e rival de Atenas e da Macedônia."),
    "Celtiberians": ("Celtiberos e Povos Ibéricos", "#ea580c", "Celtiberos", "Celtiberians", "Povos da Península Ibérica (iberos, celtiberos e lusitanos) que resistiram a Cartago e a Roma."),
    "Celts": ("Povos Celtas (Gália e Europa)", "#16a34a", "Celtas", "Celts", "Conjunto de povos indo-europeus da Europa Ocidental e Central, ligados à cultura de La Tène."),
    "La Tène culture": ("Cultura de La Tène (Celtas)", "#16a34a", "Cultura_de_La_Tène", "La_Tène_culture", "Apogeu artístico e metalúrgico dos povos celtas da Idade do Ferro na Europa."),
    "Empire of Alexander": ("Império de Alexandre, o Grande", "#9333ea", "Alexandre,_o_Grande", "Alexander_the_Great", "Império macedônico que unificou Grécia, Egito, Levante e Pérsia, inaugurando a Era Helenística."),
    "Macedon and Hellenic League": ("Reino da Macedônia e Liga Helênica", "#4f46e5", "Reino_da_Macedônia", "Macedonia_(ancient_kingdom)", "Monarquia macedônica sucessora de Filipe II e Alexandre que liderou a Grécia helenística."),
    "Ptolemaic Kingdom": ("Egito Ptolemaico", "#eab308", "Reino_Ptolemaico", "Ptolemaic_Kingdom", "Dinastia helenística sediada em Alexandria (de Ptolomeu I a Cleópatra VII), potência naval e científica."),
    "Seleucid Kingdom": ("Império Selêucida", "#0d9488", "Império_Selêucida", "Seleucid_Empire", "Maior dos reinos helenísticos sucessores de Alexandre, estendendo-se da Síria à Pérsia."),
    "Kingdom of Antigonus": ("Reino de Antígono", "#6366f1", "Antígono_Monoftalmo", "Antigonus_I_Monophthalmus", "Domínio do general macedônio Antígono Monoftalmo na Anatólia e Levante durante as Guerras dos Diádocos."),
    "Kingdom of Lysimachus": ("Reino de Lisímaco", "#4338ca", "Lisímaco", "Lysimachus", "Reino helenístico da Trácia e Ásia Menor ocidental fundado pelo diádoco Lisímaco."),
    "Kingdom of Kassander": ("Macedônia de Cassandro", "#4f46e5", "Cassandro", "Cassander", "Domínio macedônio na Grécia governado por Cassandro após a fragmentação do império de Alexandre."),
    "Pergamon": ("Reino de Pérgamo", "#0891b2", "Pérgamo", "Pergamon", "Reino helenístico da Ásia Menor famoso pela Biblioteca de Pérgamo, pelo pergaminho e aliança com Roma."),
    "Bithynia": ("Reino da Bitínia", "#0e7490", "Bitínia", "Bithynia", "Reino helenístico no noroeste da Anatólia às margens do Bósforo e do Mar Negro."),
    "Cappadocia": ("Reino da Capadócia", "#b45309", "Capadócia", "Cappadocia", "Reino interior da Anatólia central, encruzilhada entre o mundo helenístico, persa e romano."),
    "Bosporan Kingdom": ("Reino do Bósforo (Crimeia)", "#0369a1", "Reino_do_Bósforo", "Bosporan_Kingdom", "Reino greco-cita na Crimeia, grande exportador de trigo para Atenas e o Mediterrâneo."),
    "Bosporian Kingdom": ("Reino do Bósforo (Crimeia)", "#0369a1", "Reino_do_Bósforo", "Bosporan_Kingdom", "Reino greco-cita na Crimeia, grande exportador de trigo para Atenas e o Mediterrâneo."),
    "Colchis": ("Reino da Cólquida", "#047857", "Cólquida", "Colchis", "Antigo reino na costa oriental do Mar Negro (Geórgia), célebre na mitologia pelo Velocino de Ouro."),
    "Cyrenaica": ("Cirenaica", "#0284c7", "Cirenaica", "Cyrenaica", "Região grega no leste da Líbia centrada em Cirene, exportadora do valioso sílfio."),
    "Nabatean Kingdom": ("Reino Nabateu (Petra)", "#c2410c", "Reino_Nabateu", "Nabataean_Kingdom", "Reino árabe das caravanas sediado em Petra, controlador do comércio de incenso e especiarias."),
    "Judea": ("Reino da Judeia", "#2563eb", "Judeia", "Judea", "Reino asmoneu e herodiano na região da Palestina, integrado posteriormente ao Império Romano."),
    "Numidia": ("Reino da Numídia", "#ca8a04", "Numídia", "Numidia", "Reino berbere no Norte da África (Argélia), célebre por sua cavalaria ligeira nas Guerras Púnicas."),
    "Kingdom of Syphax": ("Numídia Ocidental (Sífax)", "#ca8a04", "Sífax", "Syphax", "Reino númida dos massesílios na Argélia ocidental durante a Segunda Guerra Púnica."),
    "Kingdom of Gala": ("Numídia Oriental (Massinissa)", "#d97706", "Massinissa", "Masinissa", "Reino númida aliado decisivo de Roma contra Cartago na Batalha de Zama."),
    "Mauretania": ("Reino da Mauritânia", "#b45309", "Mauritânia_(antiguidade)", "Mauretania", "Reino berbere no extremo oeste do Norte da África (Marrocos e Argélia ocidental)."),
    "Dacia": ("Reino da Dácia", "#15803d", "Dácia", "Dacia", "Reino dos dácios nos Cárpatos e norte do Danúbio (Romênia), conquistado por Trajano em 106 d.C."),
    "Dacians": ("Dácios", "#15803d", "Dácios", "Dacians", "Povos traco-dácios do baixo Danúbio."),
    "Dardania": ("Reino da Dardânia", "#0284c7", "Dardânia_(Europa)", "Dardani", "Reino balcânico ao norte da Macedônia, ponte estratégica entre o Adriático e o Danúbio."),
    "Armenia": ("Reino da Armênia", "#b91c1c", "Reino_da_Armênia", "Kingdom_of_Armenia_(antiquity)", "Antigo reino caucasiano entre Roma/Bizâncio e os impérios persa e parta; primeiro Estado cristão (301 d.C.)."),
    "Atropatene": ("Média Atropatene", "#059669", "Atropatene", "Atropatene", "Reino iraniano no atual Azerbaijão, preservado após a conquista de Alexandre."),

    # --- Roma e Impérios Rivais da Antiguidade Tardia ---
    "Rome": ("República Romana", "#dc2626", "República_Romana", "Roman_Republic", "Estado romano em expansão acelerada que unificou a Itália e venceu Cartago e os reinos helenísticos."),
    "Roman Republic": ("República Romana", "#dc2626", "República_Romana", "Roman_Republic", "República senatorial que transformou o Mediterrâneo na esfera de domínio romano."),
    "Roman Empire": ("Império Romano", "#b91c1c", "Império_Romano", "Roman_Empire", "Único império a unificar todas as margens do Mediterrâneo (Mare Nostrum), da Lusitânia à Mesopotâmia."),
    "Rome (Diocletianus)": ("Império Romano (Oriente — Diocleciano)", "#991b1b", "Diocleciano", "Diocletian", "Metade oriental da Tetrarquia governada por Diocleciano a partir de Nicomédia."),
    "Rome (Galerius)": ("Império Romano (Balcãs — Galério)", "#b91c1c", "Galério", "Galerius", "Domínio balcânico-danubiano sob o césar Galério durante a Tetrarquia."),
    "Rome (Maximian)": ("Império Romano (Itália e África — Maximiano)", "#dc2626", "Maximiano", "Maximian", "Domínio ocidental central (Itália, África e Hispânia) sob o augusto Maximiano."),
    "Rome (Constantinus)": ("Império Romano (Gália e Britânia — Constâncio)", "#ef4444", "Constâncio_Cloro", "Constantius_Chlorus", "Prefeitura das Gálias e Britânia governada por Constâncio Cloro durante a Tetrarquia."),
    "Western Roman Empire": ("Império Romano do Ocidente", "#dc2626", "Império_Romano_do_Ocidente", "Western_Roman_Empire", "Metade ocidental após a divisão definitiva de 395 d.C., abrangendo Itália, Hispânia, Gália e Norte da África."),
    "Eastern Roman Empire": ("Império Romano do Oriente (Bizantino)", "#7e22ce", "Império_Bizantino", "Byzantine_Empire", "Continuidade oriental de Roma sediada em Constantinopla, guardiã do Mediterrâneo Oriental."),
    "Byzantine Empire": ("Império Bizantino", "#7e22ce", "Império_Bizantino", "Byzantine_Empire", "Império Romano medieval sediado em Constantinopla, baluarte cultural, ortodoxo e naval por mil anos."),
    "Trebizond": ("Império de Trebizonda", "#9333ea", "Império_de_Trebizonda", "Empire_of_Trebizond", "Estado sucessor bizantino na costa sul do Mar Negro que sobreviveu até 1461."),
    "Parthian Empire": ("Império Parta", "#047857", "Império_Parta", "Parthian_Empire", "Grande rival oriental de Roma, controlador das rotas terrestres da seda entre a Mesopotâmia e a Ásia Central."),
    "Sasanian Empire": ("Império Sassânida (Pérsia)", "#059669", "Império_Sassânida", "Sasanian_Empire", "Último grande império persa pré-islâmico, rival estratégico de Roma e Bizâncio por quatro séculos."),
    "Persia": ("Império Persa", "#059669", "Império_Persa", "Persia", "Império iraniano com forte influência sobre a Mesopotâmia, o Cáucaso e o comércio oriental."),
    "Safavid Empire": ("Império Safávida (Pérsia)", "#047857", "Império_Safávida", "Safavid_Iran", "Dinastia persa da Idade Moderna, grande rival oriental do Império Otomano."),
    "Iran": ("Irã / Pérsia", "#059669", "Irã", "Iran", "Estado persa-iraniano moderno."),
    "Hunnic Empire": ("Império Huno", "#57534e", "Império_Huno", "Huns", "Confederação nômade liderada por Átila que acelerou as grandes migrações e a queda de Roma no Ocidente."),
    "Huns": ("Hunos", "#57534e", "Hunos", "Huns", "Povos cavaleiros das estepes que avançaram sobre o Danúbio e o Mar Negro."),

    # --- Reinos Germânicos e Alta Idade Média ---
    "Visigoths": ("Reino Visigodo", "#ea580c", "Reino_Visigótico", "Visigothic_Kingdom", "Reino germânico que governou a Península Ibérica (incluindo Portugal) a partir de Toledo até 711."),
    "Visigothic Kingdom": ("Reino Visigodo", "#ea580c", "Reino_Visigótico", "Visigothic_Kingdom", "Monarquia ibérica sucessora de Roma em Toledo, encerrada com a chegada dos omíadas em 711."),
    "Suebi": ("Reino Suevo (Galaécia)", "#0284c7", "Reino_Suevo", "Kingdom_of_the_Suebi", "Primeiro reino germânico medieval da Europa, sediado em Braga (norte de Portugal e Galiza)."),
    "Ostrogoths": ("Reino Ostrogodo (Itália)", "#d97706", "Reino_Ostrogótico", "Ostrogothic_Kingdom", "Reino liderado por Teodorico na Itália, Dalmácia e Provença antes da reconquista de Justiniano."),
    "Vandals": ("Reino Vândalo (Cartago)", "#9333ea", "Reino_Vândalo", "Vandal_Kingdom", "Potência naval germânica sediada em Cartago que controlou o Norte da África, Sardenha, Córsega e Baleares."),
    "Lombardy": ("Reino Lombardo", "#b45309", "Reino_Lombardo", "Kingdom_of_the_Lombards", "Reino germânico no norte e centro da Itália entre os séculos VI e VIII."),
    "Lombard principalities": ("Principados Lombardos", "#b45309", "Lombardos", "Lombards", "Ducados lombardos na Península Itálica (Pávia, Spoleto e Benevento)."),
    "Lombard duchies": ("Ducados Lombardos", "#b45309", "Lombardos", "Lombards", "Ducados lombardos do centro-sul da Itália, entre Bizâncio e o Império Carolíngio."),
    "Duchy of Benevento": ("Ducado de Benevento", "#c2410c", "Ducado_de_Benevento", "Duchy_of_Benevento", "Principado lombardo mais duradouro do sul da Itália."),
    "Franks": ("Reino Franco", "#2563eb", "Reino_Franco", "Francia", "Reino merovíngio na Gália que se consolidou como potência da Europa Ocidental."),
    "Frankish Kingdom": ("Reino Franco", "#2563eb", "Reino_Franco", "Francia", "Reino franco que deteve a expansão omíada em Poitiers e precedeu o Império Carolíngio."),
    "Carolingian Empire": ("Império Carolíngio (Carlos Magno)", "#1d4ed8", "Império_Carolíngio", "Carolingian_Empire", "Império fundado por Carlos Magno em 800, unificando França, Itália setentrional, Alemanha e Marca Hispânica."),
    "Holy Roman Empire": ("Sacro Império Romano-Germânico", "#eab308", "Sacro_Império_Romano-Germânico", "Holy_Roman_Empire", "Confederação imperial da Europa Central e Norte da Itália, protagonista medieval e renascentista."),

    # --- Mundo Islâmico Mediterrâneo ---
    "Umayyad Caliphate": ("Califado Omíada", "#15803d", "Califado_Omíada", "Umayyad_Caliphate", "Primeiro grande califado hereditário (Damasco), que integrou Levante, Egito, Norte da África e Península Ibérica."),
    "Abbasid Caliphate": ("Califado Abássida", "#047857", "Califado_Abássida", "Abbasid_Caliphate", "Califado sediado em Bagdá, motor da Idade de Ouro Islâmica nas ciências, astronomia e comércio."),
    "Emirate of Córdoba": ("Emirado de Córdoba (Al-Andalus)", "#10b981", "Emirado_de_Córdoba", "Emirate_of_Córdoba", "Estado omíada independente na Península Ibérica, centro de florescimento urbano e científico em Al-Andalus."),
    "Caliphate of Córdoba": ("Califado de Córdoba (Al-Andalus)", "#059669", "Califado_de_Córdoba", "Caliphate_of_Córdoba", "Apogeu político, cultural e comercial de Al-Andalus, com Córdoba entre as maiores cidades do mundo."),
    "Aghlabid Emirate": ("Emirado Aglábida (Ifríquia)", "#0d9488", "Aglábidas", "Aghlabids", "Dinastia árabe na Tunísia que conquistou a Sicília e dominou o Mediterrâneo Central no século IX."),
    "Idrisid Caliphate": ("Dinastia Idríssida (Marrocos)", "#0f766e", "Idríssidas", "Idrisid_dynasty", "Primeiro Estado islâmico independente do Marrocos, fundador da cidade de Fez."),
    "Emirate of Sicily": ("Emirado da Sicília", "#14b8a6", "Emirado_da_Sicília", "Emirate_of_Sicily", "Estado islâmico na Sicília entre 831 e 1091, ponte cultural e agrícola entre o Magrebe e a Itália."),
    "Fatimid Caliphate": ("Califado Fatímida", "#0d9488", "Califado_Fatímida", "Fatimid_Caliphate", "Califado xiita que fundou o Cairo e controlou o Norte da África, Sicília, Egito e Levante."),
    "Ayyubid Sultanate": ("Sultanato Aiúbida (Saladino)", "#ca8a04", "Império_Aiúbida", "Ayyubid_dynasty", "Dinastia fundada por Saladino que unificou Egito e Síria e retomou Jerusalém em 1187."),
    "Almoravid dynasty": ("Império Almorávida", "#15803d", "Almorávidas", "Almoravid_dynasty", "Império berbere do Magrebe e de Al-Andalus que controlava as rotas transaarianas do ouro."),
    "Almohad Caliphate": ("Califado Almôada", "#166534", "Califado_Almôada", "Almohad_Caliphate", "Império magrebino-andalusino que construiu a Giralda e enfrentou os reinos cristãos na Reconquista."),
    "Hafsid Caliphate": ("Sultanato Háfsida (Túnis)", "#0f766e", "Háfsidas", "Hafsid_dynasty", "Dinastia tunisiana que transformou Túnis em grande entreposto comercial com Aragão, Gênova e Veneza."),
    "Zayyanid Caliphate": ("Reino Ziânida (Tremecém)", "#0d9488", "Ziânidas", "Zayyanid_Kingdom_of_Tlemcen", "Reino berbere no oeste da Argélia, elo entre o comércio do Saara e os portos mediterrâneos."),
    "Wattasid Caliphate": ("Sultanato Oatácida (Marrocos)", "#047857", "Oatácidas", "Wattasid_dynasty", "Dinastia marroquina que disputou praças costeiras com Portugal e Espanha no século XVI."),
    "Watassid Morocco": ("Sultanato Oatácida (Marrocos)", "#047857", "Oatácidas", "Wattasid_dynasty", "Dinastia marroquina contemporânea da expansão marítima portuguesa."),
    "Granada": ("Emirado Nacérida de Granada", "#10b981", "Reino_Nacérida_de_Granada", "Emirate_of_Granada", "Último reduto islâmico na Península Ibérica, famoso pelo palácio da Alhambra (até 1492)."),
    "Mamluke Sultanate": ("Sultanato Mameluco (Egito e Síria)", "#ca8a04", "Sultanato_Mameluco", "Mamluk_Sultanate", "Potência militar do Cairo que deteve os mongóis, encerrou os Estados Cruzados e controlou o comércio de especiarias."),
    "Seljuk Empire": ("Império Seljúcida", "#0284c7", "Império_Seljúcida", "Seljuk_Empire", "Império turco-persa que abriu a Anatólia à presença turca após a Batalha de Manzicerta (1071)."),
    "Seljuk Caliphate": ("Sultanato de Rum (Seljúcidas)", "#0284c7", "Sultanato_de_Rum", "Sultanate_of_Rum", "Ramo anatólio dos seljúcidas, precursor direto dos beilicatos turcos e do Império Otomano."),
    "Beylik of Aydin": ("Beilicato de Aidim", "#0369a1", "Beilicatos_da_Anatólia", "Aydinids", "Principado marítimo turco na costa do Mar Egeu antes da unificação otomana."),
    "Buwayhid Emirates": ("Emirados Buídas", "#047857", "Buídas", "Buyid_dynasty", "Dinastia iraniana que controlou a Pérsia e a Mesopotâmia nos séculos X e XI."),
    "Ilkhanate": ("Ilcanato (Mongóis da Pérsia)", "#6d28d9", "Ilcanato", "Ilkhanate", "Canato mongol sediado na Pérsia que governou do Cáucaso à Anatólia e Mesopotâmia."),
    "Timurid Empire": ("Império Timúrida (Tamerlão)", "#7c3aed", "Império_Timúrida", "Timurid_Empire", "Império centro-asiático de Tamerlão que derrotou os otomanos em Ancara (1402)."),
    "Emirate of the White Sheep Turks": ("Confederação Aq Qoyunlu", "#0369a1", "Confederação_do_Carneiro_Branco", "Aq_Qoyunlu", "Confederação turcomana da Anatólia Oriental, Mesopotâmia e Irã ocidental."),
    "Ottoman Empire": ("Império Otomano", "#16a34a", "Império_Otomano", "Ottoman_Empire", "Grande império transcontinental (1299–1922) que dominou Anatólia, Balcãs, Levante, Egito e Norte da África."),
    "Ottoman Sultanate": ("Sultanato Otomano", "#16a34a", "Império_Otomano", "Ottoman_Empire", "Estado otomano na fase final após a Primeira Guerra Mundial (até 1922)."),
    "Crimean Khanate": ("Canato da Crimeia", "#15803d", "Canato_da_Crimeia", "Crimean_Khanate", "Estado tártaro no Mar Negro, vassalo estratégico do Império Otomano."),
    "Algiers": ("Regência de Argel", "#059669", "Regência_de_Argel", "Regency_of_Algiers", "Base corsária e naval otomana no Mediterrâneo Ocidental."),
    "Tunis": ("Beilicato de Túnis", "#0d9488", "História_da_Tunísia", "Beylik_of_Tunis", "Província autônoma otomana no Mediterrâneo Central."),
    "Tripolitania": ("Tripolitânia (Líbia)", "#0f766e", "Tripolitânia", "Ottoman_Tripolitania", "Região costeira líbia integrada ao Império Otomano até a guerra ítalo-turca de 1911."),

    # --- Península Ibérica & Portugal ---
    "Portugal": ("Reino de Portugal", "#1d4ed8", "Reino_de_Portugal", "Kingdom_of_Portugal", "Nação ibérica fundada em 1143, pioneira nas navegações atlânticas, na cartografia e na rota marítima para a Índia."),
    "Asturias": ("Reino das Astúrias", "#2563eb", "Reino_das_Astúrias", "Kingdom_of_Asturias", "Primeiro reino cristão do norte ibérico após 711, ponto de partida da Reconquista."),
    "León": ("Reino de Leão", "#3b82f6", "Reino_de_Leão", "Kingdom_of_León", "Reino cristão do noroeste ibérico do qual se destacou o Condado Portucalense."),
    "Castilla": ("Reino de Castela", "#dc2626", "Reino_de_Castela", "Kingdom_of_Castile", "Principal potência da Reconquista ibérica, unida a Aragão pelos Reis Católicos."),
    "Castile": ("Reino de Castela", "#dc2626", "Reino_de_Castela", "Kingdom_of_Castile", "Coroa de Castela, motor da Reconquista e da expansão ultramarina espanhola."),
    "Castille": ("Reino de Castela", "#dc2626", "Reino_de_Castela", "Kingdom_of_Castile", "Coroa de Castela no ano decisivo de 1492 (queda de Granada e chegada à América)."),
    "Aragón": ("Coroa de Aragão", "#ea580c", "Coroa_de_Aragão", "Crown_of_Aragon", "Talassocracia ibérica que controlou Catalunha, Valência, Baleares, Sardenha, Sicília e Nápoles."),
    "Navarre": ("Reino de Navarra", "#b91c1c", "Reino_de_Navarra", "Kingdom_of_Navarre", "Antigo reino pirenaico entre a Península Ibérica e a França."),
    "Spain": ("Império Espanhol (Espanha)", "#f59e0b", "Império_Espanhol", "Spanish_Empire", "Monarquia hispânica que dominou o Mediterrâneo Ocidental (Nápoles, Sicília, Milão) e liderou a Liga Santa em Lepanto."),

    # --- Repúblicas Marítimas e Estados Italianos ---
    "Venice": ("República de Veneza", "#e11d48", "República_de_Veneza", "Republic_of_Venice", "Sereníssima república marítima que dominou o Adriático, Creta, Chipre e o comércio de especiarias com o Levante."),
    "Venetia": ("Vêneto / Veneza", "#e11d48", "República_de_Veneza", "Republic_of_Venice", "Território marítimo veneziano no alto Adriático."),
    "Genoa": ("República de Gênova", "#be123c", "República_de_Gênova", "Republic_of_Genoa", "Potência naval rival de Veneza, com colônias da Córsega ao Mar Negro (Caffa) e grande centro financeiro."),
    "Papal States": ("Estados Papais", "#facc15", "Estados_Papais", "Papal_States", "Domínio temporal do Papado em Roma e na Itália central (756–1870)."),
    "Florence": ("República de Florença", "#c026d3", "República_de_Florença", "Republic_of_Florence", "Berço do Renascimento italiano e potência bancária sob a família Médici."),
    "Tuscany": ("Grão-Ducado da Toscana", "#c026d3", "Grão-Ducado_da_Toscana", "Grand_Duchy_of_Tuscany", "Estado renascentista e moderno sediado em Florença, com o porto livre de Livorno."),
    "Milan": ("Ducado de Milão", "#0284c7", "Ducado_de_Milão", "Duchy_of_Milan", "Rico Estado do norte da Itália disputado entre França, Espanha e Áustria."),
    "Naples": ("Reino de Nápoles", "#d97706", "Reino_de_Nápoles", "Kingdom_of_Naples", "Reino do sul da Itália, eixo estratégico entre Aragão, Espanha e o Mediterrâneo Central."),
    "Sicily": ("Reino da Sicília", "#f59e0b", "Reino_da_Sicília", "Kingdom_of_Sicily", "Reino insular multicultural (normando, suábio, aragonês) no coração geográfico do Mediterrâneo."),
    "Kingdom of the Two Sicilies": ("Reino das Duas Sicílias", "#f59e0b", "Reino_das_Duas_Sicílias", "Kingdom_of_the_Two_Sicilies", "Maior Estado italiano pré-unificação, reunindo Nápoles e a ilha da Sicília."),
    "Savoy": ("Ducado de Saboia", "#3b82f6", "Ducado_de_Saboia", "Duchy_of_Savoy", "Estado alpino-mediterrâneo cuja dinastia liderou a unificação italiana (Risorgimento)."),
    "Sardinia-Piedmont": ("Reino da Sardenha-Piemonte", "#2563eb", "Reino_da_Sardenha", "Kingdom_of_Sardinia", "Monarquia da Casa de Saboia que unificou a Itália em 1861."),
    "Kingdom of Sardinia": ("Reino da Sardenha", "#2563eb", "Reino_da_Sardenha", "Kingdom_of_Sardinia", "Reino mediterrâneo da Sardenha e Piemonte."),
    "Sardinia": ("Sardenha", "#38bdf8", "Sardenha", "Sardinia", "Segunda maior ilha do Mediterrâneo, disputada por fenícios, cartagineses, romanos, aragoneses e saboianos."),
    "Corsica": ("Córsega", "#0ea5e9", "Córsega", "Corsica", "Ilha estratégica do Mar Tirreno sob influência genovesa e depois francesa."),
    "Crete": ("Creta", "#0ea5e9", "Creta", "Crete", "Maior ilha da Grécia, berço minoico e bastião veneziano (Reino de Cândia) até 1669."),
    "Cyprus": ("Reino de Chipre", "#14b8a6", "Reino_do_Chipre", "Kingdom_of_Cyprus", "Ilha estratégica do Mediterrâneo Oriental, reino cruzado, base veneziana e depois província otomana/britânica."),
    "Malta": ("Malta (Ordem de São João)", "#e11d48", "Malta", "Malta", "Fortaleza naval dos Cavaleiros de Malta (Grande Cerco de 1565) e posterior base britânica."),
    "Italy": ("Reino da Itália", "#16a34a", "Reino_da_Itália_(1861–1946)", "Kingdom_of_Italy", "Itália unificada após o Risorgimento (1861), potência mediterrânea moderna."),
    "Kingdom of Italy": ("Reino da Itália", "#16a34a", "Reino_da_Itália_(1861–1946)", "Kingdom_of_Italy", "Estado italiano unificado no século XIX e início do século XX."),
    "San Marino": ("San Marino", "#38bdf8", "San_Marino", "San_Marino", "Uma das repúblicas mais antigas do mundo, encravada nos Apeninos italianos."),

    # --- Europa, Balcãs, Mar Negro e Norte da África Modernos ---
    "France": ("França", "#2563eb", "França", "France", "Potência atlântica e mediterrânea (Marselha, Toulon, Córsega) com papel central da Idade Média ao século XX."),
    "Kingdom of France": ("Reino da França", "#2563eb", "Reino_da_França", "Kingdom_of_France", "Monarquia francesa medieval e moderna."),
    "Austrian Empire": ("Império Austríaco", "#f59e0b", "Império_Austríaco", "Austrian_Empire", "Império dos Habsburgo com saída estratégica no Mar Adriático (Trieste e Veneza)."),
    "Austro-Hungarian Empire": ("Império Austro-Húngaro", "#f59e0b", "Áustria-Hungria", "Austria-Hungary", "Monarquia dual da Europa Central e Adriático (1867–1918)."),
    "Austria Hungary": ("Império Austro-Húngaro", "#f59e0b", "Áustria-Hungria", "Austria-Hungary", "Monarquia dual da Europa Central e Adriático (1867–1918)."),
    "Austria": ("Áustria", "#f59e0b", "Áustria", "Austria", "República da Áustria formada após o desmembramento do Império Austro-Húngaro."),
    "United Kingdom of Great Britain and Ireland": ("Império Britânico (Reino Unido)", "#dc2626", "Império_Britânico", "United_Kingdom_of_Great_Britain_and_Ireland", "Potência naval que controlou Gibraltar, Malta, Chipre e o Canal de Suez no Mediterrâneo."),
    "England": ("Reino da Inglaterra", "#dc2626", "Reino_da_Inglaterra", "Kingdom_of_England", "Monarquia inglesa com atuação nas Cruzadas e no comércio europeu."),
    "England and Ireland": ("Inglaterra e Irlanda", "#dc2626", "Reino_da_Inglaterra", "Kingdom_of_England", "Coroa inglesa nos séculos XVI–XVII."),
    "Angevin Empire": ("Império Angevino", "#e11d48", "Império_Angevino", "Angevin_Empire", "Domínio dos Plantagenetas (Inglaterra e oeste da França) liderado por Ricardo Coração de Leão."),
    "German Empire": ("Império Alemão", "#475569", "Império_Alemão", "German_Empire", "Império unificado em 1871, aliado do Império Otomano e da Áustria-Hungria na 1ª Guerra Mundial."),
    "Germany": ("Alemanha", "#475569", "República_de_Weimar", "Germany", "Alemanha no pós-Primeira Guerra Mundial."),
    "Prussia": ("Reino da Prússia", "#334155", "Reino_da_Prússia", "Kingdom_of_Prussia", "Potência militar alemã protagonista no século XIX."),
    "Russian Empire": ("Império Russo", "#15803d", "Império_Russo", "Russian_Empire", "Potência do Mar Negro que disputou os Estreitos e os Balcãs com o Império Otomano."),
    "USSR": ("Rússia Soviética / URSS", "#b91c1c", "União_Soviética", "Soviet_Union", "Estado soviético surgido após a Revolução Russa de 1917."),
    "Greece": ("Reino da Grécia", "#0ea5e9", "Reino_da_Grécia", "Kingdom_of_Greece", "Estado grego moderno independente do Império Otomano desde 1830."),
    "Bulgaria": ("Bulgária", "#16a34a", "Bulgária", "Bulgaria", "Estado búlgaro nos Balcãs, com litoral no Mar Negro e histórica rivalidade com Bizâncio e os otomanos."),
    "Bulgar Khanate": ("Império Búlgaro", "#16a34a", "Primeiro_Império_Búlgaro", "First_Bulgarian_Empire", "Potência eslavo-búlgara dos Balcãs, principal rival europeu do Império Bizantino."),
    "Danube Bulgars": ("Búlgaros do Danúbio", "#16a34a", "Primeiro_Império_Búlgaro", "First_Bulgarian_Empire", "Canato búlgaro estabelecido ao sul do Danúbio no século VII."),
    "Serbia": ("Sérvia", "#4f46e5", "Sérvia", "Serbia", "Reino medieval e Estado balcânico moderno."),
    "Raška": ("Principado da Sérvia (Ráscia)", "#4f46e5", "Ráscia", "Grand_Principality_of_Serbia", "Núcleo medieval do Estado sérvio nos Balcãs."),
    "Croatia": ("Croácia", "#2563eb", "Reino_da_Croácia_(925–1102)", "Kingdom_of_Croatia_(925–1102)", "Reino da costa adriática entre Bizâncio, Veneza e Hungria."),
    "Bosnia": ("Reino da Bósnia", "#0284c7", "Reino_da_Bósnia", "Kingdom_of_Bosnia", "Estado balcânico medieval entre a Croácia, a Sérvia e o Adriático."),
    "Bosnia-Herzegovina": ("Bósnia e Herzegovina", "#0284c7", "Bósnia_e_Herzegovina", "Bosnia_and_Herzegovina", "Região balcânica disputada entre o Império Otomano e a Áustria-Hungria."),
    "Albania": ("Albânia", "#dc2626", "Albânia", "Albania", "Nação adriática independente do Império Otomano em 1912."),
    "Montenegro": ("Montenegro", "#b91c1c", "Montenegro", "Montenegro", "Principado montanhês do Adriático que resistiu ao domínio otomano."),
    "Yugoslavia": ("Reino da Iugoslávia", "#4f46e5", "Reino_da_Iugoslávia", "Kingdom_of_Yugoslavia", "Reino dos Sérvios, Croatas e Eslovenos formado após a 1ª Guerra Mundial."),
    "Romania": ("Romênia", "#eab308", "Reino_da_Romênia", "Kingdom_of_Romania", "Estado danubiano e do Mar Negro nascido da união da Valáquia e Moldávia."),
    "Principality of Wallachia": ("Principado da Valáquia", "#ca8a04", "Valáquia", "Wallachia", "Principado romeno ao norte do Danúbio, fronteira da cristandade frente aos otomanos."),
    "Moldova": ("Principado da Moldávia", "#d97706", "Principado_da_Moldávia", "Moldavia", "Principado medieval entre os Cárpatos e o Mar Negro."),
    "Hungary": ("Reino da Hungria", "#15803d", "Reino_da_Hungria", "Kingdom_of_Hungary", "Reino da Europa Central com forte ligação ao Adriático e à resistência antiotomana."),
    "Kingdom of Hungary": ("Reino da Hungria", "#15803d", "Reino_da_Hungria", "Kingdom_of_Hungary", "Reino da Hungria na Baixa Idade Média."),
    "Imperial Hungary": ("Reino da Hungria", "#15803d", "Reino_da_Hungria", "Kingdom_of_Hungary", "Reino da Hungria sob Matias Corvino e seus sucessores."),
    "Poland": ("Reino da Polônia", "#e11d48", "Reino_da_Polônia", "Kingdom_of_Poland", "Reino da Europa Centro-Oriental."),
    "Poland-Lithuania": ("República das Duas Nações (Polônia-Lituânia)", "#e11d48", "República_das_Duas_Nações", "Polish–Lithuanian_Commonwealth", "Grande potência da Europa Oriental que bloqueou o avanço otomano em Viena (1683)."),
    "Polish–Lithuanian Commonwealth": ("República das Duas Nações", "#e11d48", "República_das_Duas_Nações", "Polish–Lithuanian_Commonwealth", "União polaco-lituana nos séculos XVI–XVIII."),
    "Georgia": ("Reino da Geórgia", "#dc2626", "Reino_da_Geórgia", "Kingdom_of_Georgia", "Reino cristão caucasiano no leste do Mar Negro."),
    "Kingdom of Georgia": ("Reino da Geórgia", "#dc2626", "Reino_da_Geórgia", "Kingdom_of_Georgia", "Idade de Ouro da Geórgia medieval no Cáucaso."),
    "Georgian Kingdom": ("Reino da Geórgia", "#dc2626", "Reino_da_Geórgia", "Kingdom_of_Georgia", "Reino caucasiano medieval."),
    "Switzerland": ("Suíça", "#ef4444", "Suíça", "Switzerland", "Confederação alpina neutra."),
    "Swiss Confederation": ("Confederação Suíça", "#ef4444", "Antiga_Confederação_Suíça", "Old_Swiss_Confederacy", "Confederação dos cantões suíços."),
    "Morocco": ("Marrocos", "#15803d", "Marrocos", "Morocco", "Sultanato do extremo ocidental do Magrebe, guardião do Estreito de Gibraltar."),
    "Algeria": ("Argélia", "#16a34a", "Argélia", "Algeria", "Território magrebino no Mediterrâneo Ocidental."),
    "Algeria (FR)": ("Argélia Francesa", "#2563eb", "Argélia_Francesa", "French_Algeria", "Colônia francesa no Norte da África (1830–1962)."),
    "Tunisia": ("Tunísia", "#0d9488", "Tunísia", "Tunisia", "Território histórico de Cartago e Ifríquia no Mediterrâneo Central."),
    "Libya": ("Líbia", "#047857", "Líbia", "Libya", "Região costeira da Tripolitânia e Cirenaica."),
    "Libya (IT)": ("Líbia Italiana", "#16a34a", "Líbia_Italiana", "Italian_Libya", "Colônia italiana conquistada ao Império Otomano em 1911–1912."),
    "Spanish Morocco": ("Marrocos Espanhol", "#f59e0b", "Protetorado_Espanhol_de_Marrocos", "Spanish_protectorate_in_Morocco", "Protetorado espanhol no norte do Marrocos junto ao Estreito de Gibraltar."),
    "Mandatory Palestine (GB)": ("Mandato Britânico da Palestina", "#dc2626", "Mandato_Britânico_da_Palestina", "Mandatory_Palestine", "Território do Levante administrado pelo Reino Unido após a partilha otomana."),
    "Syria (France)": ("Mandato Francês da Síria e Líbano", "#2563eb", "Mandato_Francês_da_Síria_e_do_Líbano", "Mandate_for_Syria_and_the_Lebanon", "Território levantino sob mandato francês após 1920."),
    "Mesopotamia (GB)": ("Mandato Britânico da Mesopotâmia", "#dc2626", "Mandato_Britânico_da_Mesopotâmia", "Mandatory_Iraq", "Território mesopotâmico sob administração britânica após a 1ª Guerra Mundial."),
    "Hejaz": ("Hejaz (Arábia Ocidental)", "#ca8a04", "Hejaz", "Hejaz", "Região costeira do Mar Vermelho com as cidades sagradas de Meca e Medina."),
    "Berbers": ("Povos Berberes (Amazigh)", "#d97706", "Berberes", "Berbers", "Populações autóctones do Norte da África e do Magrebe."),
    "Berber Tribes": ("Tribos Berberes", "#d97706", "Berberes", "Berbers", "Confederações berberes do Magrebe."),
    "Guanches": ("Guanches (Ilhas Canárias)", "#a16207", "Guanches", "Guanches", "Povo autóctone de origem berbere das Ilhas Canárias."),
    "Blemmyes": ("Blêmios (Deserto Oriental)", "#92400e", "Blêmios", "Blemmyes", "Povo nômade núbio entre o Alto Egito e o Mar Vermelho."),
    "Nobatia": ("Reino de Nobácia", "#b45309", "Nobácia", "Nobatia", "Reino cristão núbio ao sul do Egito."),
    "Makkura": ("Reino de Macúria", "#a16207", "Macúria", "Makuria", "Reino núbio medieval que manteve o tratado de paz (Baqt) com o Egito por séculos."),
    "Khazars": ("Canato Cazar", "#0891b2", "Cazares", "Khazars", "Canato comercial das estepes entre o Mar Negro e o Mar Cáspio."),
    "Avars": ("Canato Avar", "#78716c", "Ávaros_da_Eurásia", "Pannonian_Avars", "Confederação nômade na Panônia que cercou Constantinopla em 626."),
    "Scythians": ("Citas (Mar Negro)", "#0f766e", "Citas", "Scythians", "Povos cavaleiros das estepes do norte do Mar Negro, parceiros comerciais das colônias gregas."),
    "Alans": ("Alanos", "#0891b2", "Alanos", "Alans", "Povo iraniano das estepes do Cáucaso que migrou até a Península Ibérica e Norte da África."),
    "Golden Horde": ("Horda de Ouro", "#ca8a04", "Horda_de_Ouro", "Golden_Horde", "Canato mongol do norte do Mar Negro e estepes russas."),
    "Khanate of the Golden Horde": ("Horda de Ouro", "#ca8a04", "Horda_de_Ouro", "Golden_Horde", "Canato mongol do norte do Mar Negro."),
    "Kievan Rus": ("Rus de Kiev", "#2563eb", "Rus_de_Kiev", "Kievan_Rus'", "Federação eslava ligada a Constantinopla pela rota comercial dos varegues aos gregos."),
    "Kyivan Rus": ("Rus de Kiev", "#2563eb", "Rus_de_Kiev", "Kievan_Rus'", "Federação eslava ligada a Constantinopla pela rota do Dniepre e Mar Negro."),
    "Tsardom of Muscovy": ("Czarado da Rússia (Moscóvia)", "#15803d", "Czarado_da_Rússia", "Tsardom_of_Russia", "Estado russo em ascensão em direção ao Mar Negro."),
    "Netherlands": ("Países Baixos", "#ea580c", "Países_Baixos", "Netherlands", "Potência marítima e comercial europeia."),
    "Dutch Republic": ("República Holandesa", "#ea580c", "República_das_Sete_Províncias_Unidas_dos_Países_Baixos", "Dutch_Republic", "Potência mercantil holandesa com presença naval no Mediterrâneo."),
    "United Kingdom of Netherlands": ("Reino Unido dos Países Baixos", "#ea580c", "Reino_Unido_dos_Países_Baixos", "United_Kingdom_of_the_Netherlands", "Reino formado após o Congresso de Viena (1815–1830)."),
    "Belgium": ("Bélgica", "#eab308", "Bélgica", "Belgium", "Reino da Bélgica independente desde 1830."),
    "Czechoslovakia": ("Tchecoslováquia", "#3b82f6", "Checoslováquia", "Czechoslovakia", "República formada em 1918 após a queda do Império Austro-Húngaro."),
    "Ukraine": ("Ucrânia", "#eab308", "Ucrânia", "Ukraine", "República Ucraniana no pós-Primeira Guerra Mundial."),
    "Saharan pastoral nomads": ("Pastores Nômades do Saara", "#a16207", "Deserto_do_Saara", "Sahara", "Comunidades pastoris e caravaneiras que conectavam o Mediterrâneo à África Subsaariana."),
    "Saharan Nomadic Tribes": ("Tribos Nômades do Saara", "#a16207", "Deserto_do_Saara", "Sahara", "Povos caravaneiros das rotas transaarianas."),
    "Tuareg Nomadic Tribes": ("Povos Tuaregues", "#0284c7", "Tuaregues", "Tuareg_people", "Povos berberes nômades do Saara central, condutores das rotas do ouro e do sal."),
    "Arabian pastoral nomads": ("Tribos Árabes (Península Arábica)", "#ca8a04", "Península_Arábica", "Arabian_Peninsula", "Tribos beduínas e caravaneiras da Arábia ligadas às rotas de incenso."),
    "Arabs": ("Povos Árabes", "#ca8a04", "Árabes", "Arabs", "Povos árabes do Levante e da Península Arábica."),
    "Himyarite Kingdom": ("Reino Himiarita", "#b45309", "Reino_Himiarita", "Himyarite_Kingdom", "Reino do sul da Arábia ligado ao comércio marítimo do Mar Vermelho."),
    "Britany": ("Ducado da Bretanha", "#475569", "Ducado_da_Bretanha", "Duchy_of_Brittany", "Ducado celta-atlântico no oeste da França."),
    "Burgandy": ("Borgonha", "#7e22ce", "Reino_da_Borgonha", "Kingdom_of_Burgundy", "Reino e ducado histórico no vale do Ródano."),
    "Burgundians": ("Burgúndios", "#7e22ce", "Burgúndios", "Burgundians", "Povo germânico estabelecido no vale do Ródano."),
    "Comté de Toulouse": ("Condado de Toulouse (Occitânia)", "#dc2626", "Condado_de_Toulouse", "County_of_Toulouse", "Principado occitano do sul da França e litoral mediterrâneo (Languedoc)."),
    "Vasconia": ("Ducado da Vascônia (Bascos)", "#b91c1c", "Ducado_da_Vascônia", "Duchy_of_Vasconia", "Território basco nos Pireneus ocidentais."),
    "Basques": ("Povos Bascos", "#b91c1c", "Bascos", "Basques", "Povo pré-indo-europeu dos Pireneus ocidentais."),
    "Saxons": ("Saxões", "#475569", "Saxões", "Saxons", "Confederação germânica do norte da Europa."),
    "Slavs": ("Povos Eslavos", "#4f46e5", "Eslavos", "Slavs", "Expansão dos povos eslavos pela Europa Oriental e Balcãs."),
    "Slavonic tribes": ("Tribos Eslavas", "#4f46e5", "Eslavos", "Slavs", "Comunidades eslavas da Alta Idade Média."),
    "Magyars": ("Magiares (Húngaros)", "#15803d", "Húngaros", "Hungarians", "Povo que se estabeleceu na bacia dos Cárpatos e fundou a Hungria."),
    "Bulgars": ("Búlgaros", "#16a34a", "Protobúlgaros", "Bulgars", "Povo seminômade fundador do Primeiro Império Búlgaro."),
    "Goths": ("Godos", "#d97706", "Godos", "Goths", "Povo germânico oriental que migrou do Mar Negro para o Mediterrâneo."),
    "Gepids": ("Gépidas", "#9a3412", "Gépidas", "Gepids", "Reino germânico na bacia do Danúbio nos séculos V–VI."),
    "Alamans": ("Alamanos", "#64748b", "Alamanos", "Alemanni", "Confederação germânica do alto Reno."),
    "Bavaria": ("Reino da Baviera", "#0284c7", "Reino_da_Baviera", "Kingdom_of_Bavaria", "Estado alemão meridional."),
    "Saxony": ("Reino da Saxônia", "#0f766e", "Reino_da_Saxônia", "Kingdom_of_Saxony", "Estado alemão da Europa Central."),
    "Württemberg": ("Reino de Württemberg", "#b45309", "Reino_de_Württemberg", "Kingdom_of_Württemberg", "Estado do sudoeste alemão."),
    "Baden": ("Grão-Ducado de Baden", "#ca8a04", "Grão-Ducado_de_Baden", "Grand_Duchy_of_Baden", "Estado alemão às margens do Reno."),
    "Hanover": ("Reino de Hanôver", "#b91c1c", "Reino_de_Hanôver", "Kingdom_of_Hanover", "Estado do norte da Alemanha."),
    "Parma": ("Ducado de Parma", "#0369a1", "Ducado_de_Parma_e_Placência", "Duchy_of_Parma", "Ducado italiano da Emília."),
    "Modena": ("Ducado de Módena", "#0e7490", "Ducado_de_Módena_e_Reggio", "Duchy_of_Modena_and_Reggio", "Ducado italiano governado pela Casa d'Este."),
    "Lucca": ("República de Lucca", "#6366f1", "República_de_Lucca", "Republic_of_Lucca", "Cidade-estado independente na Toscana."),
    "Luxembourg": ("Luxemburgo", "#38bdf8", "Luxemburgo", "Luxembourg", "Ducado europeu entre França e Alemanha."),
    "Hunters-gatherers": ("Caçadores-Coletores", "#78716c", "Mesolítico", "Hunter-gatherer", "Comunidades mesolíticas e neolíticas de caçadores-coletores e pescadores."),
    "Cimerians": ("Cimérios", "#64748b", "Cimérios", "Cimmerians", "Povo nômade do norte do Mar Negro que invadiu a Anatólia na Idade do Ferro."),
    "Sarmates": ("Sármatas", "#0e7490", "Sármatas", "Sarmatians", "Povos iranianos cavaleiros das estepes pônticas ao norte do Mar Negro."),
    "Urnfield cultures": ("Cultura dos Campos de Urnas", "#92400e", "Cultura_dos_Campos_de_Urnas", "Urnfield_culture", "Cultura da Idade do Bronze Tardio na Europa Central."),
    "N. European Bronze Age cultures": ("Idade do Bronze Europeia", "#a16207", "Idade_do_Bronze", "Bronze_Age_Europe", "Redes culturais da Idade do Bronze na Europa."),
    "Lusatian culture": ("Cultura Lusaciana", "#78716c", "Cultura_lusaciana", "Lusatian_culture", "Cultura da Idade do Bronze e Ferro na Europa Central."),
    "Únětice": ("Cultura de Únětice", "#b45309", "Cultura_de_Unetice", "Unetice_culture", "Importante centro metalúrgico da Idade do Bronze na Europa Central."),
    "Yamnaya culture": ("Cultura Yamnaya", "#9a3412", "Cultura_Yamna", "Yamnaya_culture", "Pastores das estepes pônticas ligados à difusão das línguas indo-europeias."),
    "Catacomb culture": ("Cultura das Catacumbas", "#78716c", "Cultura_das_catacumbas", "Catacomb_culture", "Cultura da Idade do Bronze ao norte do Mar Negro."),
    "Funnel-Beaker": ("Cultura dos Vasos Funiliformes", "#78716c", "Neolítico", "Funnelbeaker_culture", "Cultura neolítica da Europa Centro-Setentrional."),
    "Bell-shaped burials culture": ("Culturas da Idade do Ferro (Europa Oriental)", "#64748b", "Idade_do_Ferro", "Iron_Age_Europe", "Comunidades da Idade do Ferro na Europa Centro-Oriental."),
    "Brushed Pottery culture": ("Cultura da Cerâmica Estriada", "#64748b", "Idade_do_Ferro", "Brushed_Pottery_culture", "Cultura da Idade do Ferro na Europa Oriental."),
    "Milograd culture": ("Cultura de Milograd", "#64748b", "Idade_do_Ferro", "Milograd_culture", "Cultura da Idade do Ferro no leste europeu."),
    "Plain-Pottery culture": ("Culturas Neolíticas/Ferro do Leste", "#64748b", "Idade_do_Ferro", "Iron_Age_Europe", "Comunidades agrícolas da Europa Oriental."),
    "Eastern Masurian culture": ("Cultura Masuriana Oriental", "#64748b", "Idade_do_Ferro", "Iron_Age_Europe", "Cultura regional do norte europeu."),
    "Western Masurian culture": ("Cultura Masuriana Ocidental", "#64748b", "Idade_do_Ferro", "Iron_Age_Europe", "Cultura regional do norte europeu."),
    "Chernoles culture": ("Cultura de Chernoles", "#475569", "Idade_do_Ferro", "Chernoles_culture", "Cultura proto-eslava da floresta-estepe ao norte do Mar Negro."),
    "Proto-Scythian culture": ("Cultura Proto-Cita", "#0f766e", "Citas", "Scythians", "Precursores dos citas nas estepes do Mar Negro."),
    "Proto-Slavs": ("Proto-Eslavos", "#4f46e5", "Eslavos", "Early_Slavs", "Comunidades eslavas antes da grande expansão nos Balcãs."),
    "Cuman-Kipchak confederation": ("Confederação Cumana-Quipchaque", "#0e7490", "Cumanos", "Cumania", "Confederação túrquica das estepes ao norte do Mar Negro."),
    "Cuman Khanates": ("Canatos Cumanos", "#0e7490", "Cumanos", "Cumania", "Canatos nômades ao norte do Mar Negro."),
    "Peshemegs": ("Pechenegues", "#0284c7", "Pechenegues", "Pechenegs", "Povo seminômade túrquico das estepes pônticas, rival de Bizâncio e Kiev."),
    "Mauri": ("Reinos Mauros (Berberes)", "#b45309", "Mauros", "Mauri", "Reinos romano-berberes da Mauritânia na Antiguidade Tardia."),
    "Aures": ("Reino do Aurès", "#ca8a04", "Aurès", "Kingdom_of_the_Aurès", "Reino berbere montanhês na Argélia que resistiu a vândalos, bizantinos e omíadas."),
    "Warsenis": ("Reino de Ouarsenis", "#a16207", "Berberes", "Kingdom_of_the_Ouarsenis", "Principado romano-berbere no Norte da África."),
    "Barghawata": ("Confederação Barguata", "#0f766e", "Barguatas", "Barghawata", "Confederação berbere independente na costa atlântica do Marrocos."),
    "Ibadites": ("Comunidades Ibaditas (Magrebe)", "#0d9488", "Ibadismo", "Ibadi_Islam", "Comunidades ibaditas dos oásis do Magrebe."),
    "Caucasian Albania": ("Albânia Caucasiana", "#0891b2", "Albânia_Caucasiana", "Caucasian_Albania", "Antigo reino caucasiano entre a Armênia e o Mar Cáspio."),
    "Shirvan": ("Xirvão", "#0f766e", "Xirvão", "Shirvan", "Reino histórico no Cáucaso oriental."),
    "Arran": ("Arrã", "#0e7490", "Arrã", "Arran_(Caucasus)", "Região histórica caucasiana."),
    "Emirate of Tiflis": ("Emirado de Tiflis", "#047857", "Emirado_de_Tiflis", "Emirate_of_Tbilisi", "Emirado islâmico medieval centrado em Tbilisi."),
    "Spanish Sahara": ("Saara Espanhol", "#f59e0b", "Saara_Espanhol", "Spanish_Sahara", "Território colonial espanhol na costa atlântica do Saara."),
    "Rio De Oro": ("Rio do Ouro (Saara Espanhol)", "#f59e0b", "Saara_Espanhol", "Río_de_Oro", "Colônia espanhola no litoral atlântico do Saara."),
    "French West Africa": ("África Ocidental Francesa", "#2563eb", "África_Ocidental_Francesa", "French_West_Africa", "Federação colonial francesa no oeste africano e Saara."),
    "Anglo-Egyptian Sudan": ("Sudão Anglo-Egípcio", "#dc2626", "Sudão_Anglo-Egípcio", "Anglo-Egyptian_Sudan", "Condomínio britânico-egípcio no vale do Nilo."),
    "Sudan": ("Sudão", "#b45309", "Sudão", "Sudan", "Território do alto Nilo ao sul do Egito."),
    "Arabia": ("Arábia", "#ca8a04", "Arábia", "Arabia", "Principados da Península Arábica."),
    "Arabia (Nejd)": ("Sultanato de Négede (Arábia)", "#ca8a04", "Négede", "Sultanate_of_Nejd", "Estado árabe central precursor da Arábia Saudita."),
    "Nejd": ("Négede (Arábia)", "#ca8a04", "Négede", "Nejd", "Região central da Península Arábica."),
    "Kuwait": ("Kuwait", "#0d9488", "Kuwait", "Kuwait", "Emirado no topo do Golfo Pérsico."),
    "Qatar": ("Catar", "#0f766e", "Catar", "Qatar", "Emirado do Golfo Pérsico."),
}

# Polígonos suplementares históricos para preencher lacunas conhecidas da base aberta no Mediterrâneo
# (ex.: Era de Troia -1200 com Grécia Micênica + Alasiya, Fenícios em -1000/-700, Estados Cruzados em 1100,
#  Reino Normando da Sicília em 1100/1200, República de Gênova em 1200–1492, Reino da Lídia em -700)
SUPPLEMENTAL_POLITIES = {
    -1500: [
        {
            "nome": "Grécia Micênica (Aqueus)",
            "cor": "#2563eb",
            "wikiSlug": "Civilização_micênica",
            "wikiSlugEn": "Mycenaean_Greece",
            "resumoLocal": "Primeira civilização grega da Idade do Bronze, centrada em Micenas, Pilos, Tirinto e Tebas.",
            "coords": [[[19.8, 40.3], [24.2, 40.5], [26.0, 38.0], [26.8, 35.0], [23.0, 34.8], [20.0, 37.5], [19.8, 40.3]]]
        },
        {
            "nome": "Reino de Alasiya (Chipre)",
            "cor": "#14b8a6",
            "wikiSlug": "Alasiya",
            "wikiSlugEn": "Alashiya",
            "resumoLocal": "Grande fornecedor de cobre do Mediterrâneo Oriental na Idade do Bronze.",
            "coords": [[[32.0, 34.4], [34.8, 34.4], [34.8, 35.9], [32.0, 35.9], [32.0, 34.4]]]
        },
    ],
    -1200: [
        {
            "nome": "Grécia Micênica (Aqueus)",
            "cor": "#2563eb",
            "wikiSlug": "Civilização_micênica",
            "wikiSlugEn": "Mycenaean_Greece",
            "resumoLocal": "Coalizão dos reinos micênicos (Micenas, Esparta, Pilos, Creta micênica) na época da Guerra de Troia.",
            "coords": [[[19.8, 40.3], [24.2, 40.5], [26.2, 38.2], [26.8, 35.0], [23.0, 34.8], [20.0, 37.5], [19.8, 40.3]]]
        },
        {
            "nome": "Reino de Alasiya (Chipre)",
            "cor": "#14b8a6",
            "wikiSlug": "Alasiya",
            "wikiSlugEn": "Alashiya",
            "resumoLocal": "Reino insular produtor de cobre atacado durante o Colapso da Idade do Bronze.",
            "coords": [[[32.0, 34.4], [34.8, 34.4], [34.8, 35.9], [32.0, 35.9], [32.0, 34.4]]]
        },
        {
            "nome": "Wilusa / Troia (Confederação Assuwa)",
            "cor": "#eab308",
            "wikiSlug": "Troia",
            "wikiSlugEn": "Wilusa",
            "resumoLocal": "Estado luvita no noroeste da Anatólia (Trôade), vassalo estratégico do Império Hitita nos Dardanelos.",
            "coords": [[[25.8, 39.2], [28.0, 39.2], [28.2, 40.4], [26.0, 40.5], [25.8, 39.2]]]
        },
    ],
    -1000: [
        {
            "nome": "Cidades-Estado Fenícias",
            "cor": "#9333ea",
            "wikiSlug": "Fenícios",
            "wikiSlugEn": "Phoenicia",
            "resumoLocal": "Tiro, Sídon e Biblos — navegadores que difundiram o alfabeto e fundaram colônias até Cádis e Cartago.",
            "coords": [[[34.9, 32.8], [36.3, 32.8], [36.4, 35.8], [35.4, 35.8], [34.9, 32.8]]]
        },
        {
            "nome": "Tartessos (Sul Ibérico)",
            "cor": "#d97706",
            "wikiSlug": "Tartessos",
            "wikiSlugEn": "Tartessos",
            "resumoLocal": "Rica civilização metalúrgica do sudoeste ibérico (Andaluzia e sul de Portugal), parceira comercial dos fenícios.",
            "coords": [[[-9.2, 36.2], [-4.8, 36.2], [-4.5, 38.4], [-9.2, 38.4], [-9.2, 36.2]]]
        },
    ],
    -700: [
        {
            "nome": "Cidades-Estado Fenícias",
            "cor": "#9333ea",
            "wikiSlug": "Fenícios",
            "wikiSlugEn": "Phoenicia",
            "resumoLocal": "Rede marítima fenícia do Levante em pleno apogeu comercial no Mediterrâneo.",
            "coords": [[[34.9, 32.8], [36.3, 32.8], [36.4, 35.8], [35.4, 35.8], [34.9, 32.8]]]
        },
        {
            "nome": "Reino da Lídia",
            "cor": "#eab308",
            "wikiSlug": "Lídia",
            "wikiSlugEn": "Lydia",
            "resumoLocal": "Reino anatólio sediado em Sardes, inventor das primeiras moedas cunhadas da história.",
            "coords": [[[26.6, 37.3], [30.2, 37.3], [30.2, 39.6], [26.6, 39.6], [26.6, 37.3]]]
        },
        {
            "nome": "Tartessos (Sul Ibérico)",
            "cor": "#d97706",
            "wikiSlug": "Tartessos",
            "wikiSlugEn": "Tartessos",
            "resumoLocal": "Civilização ibérica famosa pelas minas de prata, cobre e estanho em contato com fenícios e gregos.",
            "coords": [[[-9.2, 36.2], [-4.8, 36.2], [-4.5, 38.4], [-9.2, 38.4], [-9.2, 36.2]]]
        },
        {
            "nome": "Império Cartaginês (Inicial)",
            "cor": "#7c3aed",
            "wikiSlug": "Cartago",
            "wikiSlugEn": "Ancient_Carthage",
            "resumoLocal": "Colônia fenícia fundada em 814 a.C. na Tunísia que começava a liderar o Mediterrâneo Ocidental.",
            "coords": [[[8.2, 35.2], [11.6, 35.2], [11.6, 37.5], [8.2, 37.5], [8.2, 35.2]]]
        },
    ],
    1100: [
        {
            "nome": "Reino de Jerusalém (Estados Cruzados)",
            "cor": "#f59e0b",
            "wikiSlug": "Reino_de_Jerusalém",
            "wikiSlugEn": "Kingdom_of_Jerusalem",
            "resumoLocal": "Estados latinos fundados no Levante após a Primeira Cruzada (1099): Jerusalém, Antioquia, Trípoli e Edessa.",
            "coords": [[[34.2, 30.9], [36.2, 30.9], [37.0, 36.6], [35.5, 36.6], [34.2, 30.9]]]
        },
        {
            "nome": "Condado Normando da Sicília",
            "cor": "#ea580c",
            "wikiSlug": "Reino_da_Sicília",
            "wikiSlugEn": "County_of_Sicily",
            "resumoLocal": "Domínio normando na Sicília e sul da Itália, síntese única das culturas latina, bizantina e árabe.",
            "coords": [[[12.2, 36.5], [18.6, 36.5], [18.6, 40.9], [14.0, 40.9], [12.2, 38.2], [12.2, 36.5]]]
        },
        {
            "nome": "República de Gênova",
            "cor": "#be123c",
            "wikiSlug": "República_de_Gênova",
            "wikiSlugEn": "Republic_of_Genoa",
            "resumoLocal": "República marítima da Ligúria em rápida expansão naval durante as Cruzadas.",
            "coords": [[[7.5, 43.7], [10.0, 43.7], [10.0, 44.8], [7.5, 44.8], [7.5, 43.7]]]
        },
    ],
    1200: [
        {
            "nome": "Reino da Sicília (Hohenstaufen)",
            "cor": "#f59e0b",
            "wikiSlug": "Reino_da_Sicília",
            "wikiSlugEn": "Kingdom_of_Sicily",
            "resumoLocal": "Reino do sul da Itália e Sicília sob Frederico II, centro intelectual e naval do Mediterrâneo.",
            "coords": [[[12.2, 36.5], [18.6, 36.5], [18.6, 41.8], [13.5, 41.8], [12.2, 38.2], [12.2, 36.5]]]
        },
        {
            "nome": "República de Gênova",
            "cor": "#be123c",
            "wikiSlug": "República_de_Gênova",
            "wikiSlugEn": "Republic_of_Genoa",
            "resumoLocal": "Potência naval rival de Veneza e Pisa, dominante no Mar Tirreno e no comércio levantino.",
            "coords": [[[7.5, 43.7], [10.0, 43.7], [10.0, 44.8], [7.5, 44.8], [7.5, 43.7]]]
        },
    ],
    1300: [
        {
            "nome": "República de Gênova",
            "cor": "#be123c",
            "wikiSlug": "República_de_Gênova",
            "wikiSlugEn": "Republic_of_Genoa",
            "resumoLocal": "No auge comercial, controlando a Ligúria, Córsega, Quios e entrepostos no Mar Negro (Caffa).",
            "coords": [[[7.5, 43.7], [10.0, 43.7], [10.0, 44.8], [7.5, 44.8], [7.5, 43.7]]]
        },
    ],
    1400: [
        {
            "nome": "República de Gênova",
            "cor": "#be123c",
            "wikiSlug": "República_de_Gênova",
            "wikiSlugEn": "Republic_of_Genoa",
            "resumoLocal": "República mercantil e financeira com forte influência na Córsega, Egeu e Mar Negro.",
            "coords": [[[7.5, 43.7], [10.0, 43.7], [10.0, 44.8], [7.5, 44.8], [7.5, 43.7]]]
        },
    ],
    1492: [
        {
            "nome": "República de Gênova",
            "cor": "#be123c",
            "wikiSlug": "República_de_Gênova",
            "wikiSlugEn": "Republic_of_Genoa",
            "resumoLocal": "Grande centro bancário e marítimo mediterrâneo no limiar da Idade Moderna.",
            "coords": [[[7.5, 43.7], [10.0, 43.7], [10.0, 44.8], [7.5, 44.8], [7.5, 43.7]]]
        },
    ],
}

PALETTE_FALLBACK = [
    "#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6",
    "#06b6d4", "#ec4899", "#84cc16", "#f97316", "#14b8a6",
    "#6366f1", "#d97706", "#059669", "#dc2626", "#7c3aed"
]


def deterministic_color(key: str) -> str:
    digest = hashlib.md5(key.encode("utf-8")).hexdigest()
    return PALETTE_FALLBACK[int(digest[:8], 16) % len(PALETTE_FALLBACK)]


def extract_polygonal(geom):
    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, (Polygon, MultiPolygon)):
        return geom
    if isinstance(geom, GeometryCollection):
        polys = []
        for g in geom.geoms:
            if isinstance(g, Polygon):
                polys.append(g)
            elif isinstance(g, MultiPolygon):
                polys.extend(g.geoms)
        if not polys:
            return None
        return polys[0] if len(polys) == 1 else MultiPolygon(polys)
    return None


def round_coords(obj, decimals=3):
    if isinstance(obj, float):
        return round(obj, decimals)
    if isinstance(obj, list):
        return [round_coords(item, decimals) for item in obj]
    if isinstance(obj, tuple):
        return [round_coords(item, decimals) for item in obj]
    return obj


def largest_part_rep_point(geom):
    if isinstance(geom, MultiPolygon):
        largest = max(geom.geoms, key=lambda p: p.area)
        pt = largest.representative_point()
    else:
        pt = geom.representative_point()
    return [round(pt.x, 3), round(pt.y, 3)]


def load_land_mask():
    with open(LAND_CACHE, "r", encoding="utf-8") as f:
        land_geojson = json.load(f)
    parts = []
    for feat in land_geojson.get("features", []):
        geom = make_valid(shape(feat["geometry"]))
        clipped = geom.intersection(MED_BBOX)
        if not clipped.is_empty:
            parts.append(clipped)
    return unary_union(parts)


def resolve_raw_name(props: dict, year: int):
    raw = (props.get("NAME") or "").strip()
    if not raw or raw in ("?", "minor states", "city-states"):
        partof = (props.get("PARTOF") or "").strip()
        subject = (props.get("SUBJECTO") or "").strip()
        if partof in POLITY_META:
            raw = partof
        elif subject in POLITY_META:
            raw = subject
        else:
            return None

    # Correções históricas pontuais da base aberta
    if year in (-1500, -1200) and raw == "Kingdom of David and Solomon":
        return None  # Anacrônico antes de ~1050 a.C.
    if year in (-1500, -1200) and raw == "Greek city-states":
        return None  # Substituído por Grécia Micênica suplementar
    if year == 1200 and raw == "Fatimid Caliphate":
        return "Ayyubid Sultanate"  # Em 1200 era o Sultanato Aiúbida (sucessores de Saladino)
    if year == 1100 and raw in ("Duchy of Benevento",):
        return None  # Incorporado ao domínio normando da Sicília

    return raw


def translate_polity(raw_name: str):
    if raw_name in POLITY_META:
        nome, cor, wiki_pt, wiki_en, resumo = POLITY_META[raw_name]
        return {
            "nome": nome,
            "cor": cor,
            "wikiSlug": wiki_pt,
            "wikiSlugEn": wiki_en,
            "resumoLocal": resumo,
        }

    # Fallback elegante para povos/estados menores da periferia
    slug_en = raw_name.replace(" ", "_")
    return {
        "nome": raw_name,
        "cor": deterministic_color(raw_name),
        "wikiSlug": slug_en,
        "wikiSlugEn": slug_en,
        "resumoLocal": f"Entidade histórica registrada na base cartográfica ({raw_name}).",
    }


def main():
    ERAS_DIR.mkdir(parents=True, exist_ok=True)
    land_mask = load_land_mask()

    # Remove arquivos antigos que não pertencem ao conjunto atual de eras
    expected_names = {f"{spec['year']}.geojson" for spec in ERA_SPECS}
    for old_file in ERAS_DIR.glob("*.geojson"):
        if old_file.name not in expected_names:
            try:
                old_file.unlink()
            except OSError:
                pass

    # Índice global de territórios para busca instantânea em qualquer era
    # nome -> { nome, cor, wikiSlug, wikiSlugEn, resumoLocal, anoInicio, anoFim, peakYear, peakArea, centro }
    global_index = {}

    for spec in ERA_SPECS:
        src_path = BASEMAPS_DIR / spec["src"]
        with open(src_path, "r", encoding="utf-8") as f:
            raw_geo = json.load(f)

        grouped_geoms = {}
        grouped_meta = {}

        for feat in raw_geo.get("features", []):
            geom_raw = feat.get("geometry")
            if not geom_raw:
                continue
            props = feat.get("properties") or {}
            raw_name = resolve_raw_name(props, spec["year"])
            if not raw_name:
                continue

            geom = make_valid(shape(geom_raw))
            if not geom.intersects(MED_BBOX):
                continue

            clipped = extract_polygonal(geom.intersection(land_mask))
            if clipped is None or clipped.area < 0.012:
                continue

            meta = translate_polity(raw_name)
            canon_name = meta["nome"]
            grouped_geoms.setdefault(canon_name, []).append(clipped)
            grouped_meta[canon_name] = meta

        # Aplica suplementos históricos curados (e recorta conflito de sobreposição nos vizinhos)
        supplements = SUPPLEMENTAL_POLITIES.get(spec["year"], [])
        if supplements:
            supp_union_list = []
            for sup in supplements:
                s_geom = extract_polygonal(make_valid(shape({"type": "Polygon", "coordinates": sup["coords"]})).intersection(land_mask))
                if s_geom is None or s_geom.area < 0.01:
                    continue
                supp_union_list.append(s_geom)
                grouped_geoms[sup["nome"]] = [s_geom]
                grouped_meta[sup["nome"]] = {
                    "nome": sup["nome"],
                    "cor": sup["cor"],
                    "wikiSlug": sup["wikiSlug"],
                    "wikiSlugEn": sup["wikiSlugEn"],
                    "resumoLocal": sup["resumoLocal"],
                }
            # Subtrai área suplementar de outros polígonos para encaixe perfeito sem sobreposição
            if supp_union_list:
                sup_names = {s["nome"] for s in supplements}
                supp_mask = unary_union(supp_union_list)
                for k in list(grouped_geoms.keys()):
                    if k in sup_names:
                        continue
                    diff_parts = []
                    for g in grouped_geoms[k]:
                        d = extract_polygonal(g.difference(supp_mask))
                        if d is not None and d.area >= 0.015:
                            diff_parts.append(d)
                    if diff_parts:
                        grouped_geoms[k] = diff_parts
                    else:
                        del grouped_geoms[k]
                        del grouped_meta[k]

        features = []
        for canon_name, geoms in grouped_geoms.items():
            merged = extract_polygonal(unary_union(geoms))
            if merged is None or merged.area < 0.015:
                continue

            area_deg2 = round(merged.area, 3)
            simplified = merged.simplify(0.025, preserve_topology=True)
            simplified = extract_polygonal(make_valid(simplified))
            if simplified is None:
                continue

            centro = largest_part_rep_point(simplified)
            geom_dict = mapping(simplified)
            geom_dict["coordinates"] = round_coords(geom_dict["coordinates"], 3)

            meta = grouped_meta[canon_name]
            props_out = {
                "nome": meta["nome"],
                "cor": meta["cor"],
                "wikiSlug": meta["wikiSlug"],
                "wikiSlugEn": meta["wikiSlugEn"],
                "resumoLocal": meta["resumoLocal"],
                "anoInicio": spec["anoInicio"],
                "anoFim": spec["anoFim"],
                "eraId": spec["id"],
                "centro": centro,
                "area": area_deg2,
            }

            features.append({
                "type": "Feature",
                "properties": props_out,
                "geometry": geom_dict,
            })

            # Atualiza índice global de busca
            if canon_name not in global_index:
                global_index[canon_name] = {
                    "nome": meta["nome"],
                    "tipo": "territorio",
                    "cor": meta["cor"],
                    "wikiSlug": meta["wikiSlug"],
                    "wikiSlugEn": meta["wikiSlugEn"],
                    "resumoLocal": meta["resumoLocal"],
                    "anoInicio": spec["anoInicio"],
                    "anoFim": spec["anoFim"],
                    "anoDestaque": spec["year"],
                    "peakArea": area_deg2,
                    "coordenadas": centro,
                }
            else:
                entry = global_index[canon_name]
                entry["anoInicio"] = min(entry["anoInicio"], spec["anoInicio"])
                entry["anoFim"] = max(entry["anoFim"], spec["anoFim"])
                if area_deg2 > entry["peakArea"]:
                    entry["peakArea"] = area_deg2
                    entry["anoDestaque"] = spec["year"]
                    entry["coordenadas"] = centro

        # Ordena do maior para o menor para manter territórios menores clicáveis por cima
        features.sort(key=lambda ft: ft["properties"]["area"], reverse=True)

        out_path = ERAS_DIR / f"{spec['year']}.geojson"
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)

        size_kb = out_path.stat().st_size // 1024
        print(f"OK: {out_path.name:14s} | {len(features):2d} territórios | {size_kb:3d} KB | {spec['eraName']}")

    index_list = sorted(global_index.values(), key=lambda x: (-x["peakArea"], x["nome"]))
    for item in index_list:
        item.pop("peakArea", None)

    with open(INDEX_OUT, "w", encoding="utf-8") as f:
        json.dump(index_list, f, ensure_ascii=False, indent=2)

    print(f"\nÍndice global salvo em {INDEX_OUT.name}: {len(index_list)} impérios/povos únicos!")


if __name__ == "__main__":
    main()
