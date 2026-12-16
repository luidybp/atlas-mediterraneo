"""Remove territórios fora do escopo histórico do Mediterrâneo dos 33 GeoJSONs e do índice global."""

import glob
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ERAS_DIR = ROOT_DIR / "data" / "eras"
INDEX_PATH = ROOT_DIR / "data" / "territories_index.json"

EXCLUDE_POLITIES = {
    # 1. Ilhas Britânicas, Mar do Norte e Europa Atlântica Norte (fora do Mediterrâneo)
    "Mercia",
    "Wessex",
    "Essex",
    "Kent",
    "Cantia",
    "Anglo-Saxons",
    "Dumnonia",
    "Dumonii",
    "Welsh",
    "Irlanda",
    "Celtic kingdoms",
    "English territory",
    "Reino da Inglaterra",
    "Inglaterra e Irlanda",
    "Frisians",
    "Habsburg Netherlands",
    "Países Baixos",
    "República Holandesa",
    "Reino Unido dos Países Baixos",
    "Bélgica",
    "Luxemburgo",
    "Armorica",
    "Broërec",
    "Ducado da Bretanha",
    "Neustria",

    # 2. Alemanha do Norte/Centro, Suíça, Báltico, Polônia e Boêmia
    "Mecklenburg-Schwerin",
    "Mecklenburg-Strelitz",
    "Oldenburg",
    "Lippe-Detmold",
    "Anhalt",
    "Brunswick",
    "Waldeck",
    "Electoral Hesse",
    "Wetzlar",
    "Nassau",
    "Grand Duchy of Hesse",
    "Palatinate",
    "Hohenzollern",
    "Thuringia",
    "Turingians",
    "Duchy of Swabia",
    "Franche-Comté",
    "Geneva",
    "Republic of the Seven Zenden",
    "Suíça",
    "Confederação Suíça",
    "Reino de Hanôver",
    "Reino da Prússia",
    "Reino da Saxônia",
    "Reino da Baviera",
    "Reino de Württemberg",
    "Grão-Ducado de Baden",
    "Saxões",
    "Alamanos",
    "Império Alemão",
    "Alemanha",
    "Boihaenum",
    "Czechs",
    "Moravians",
    "Tchecoslováquia",
    "Polanes",
    "Prussians",
    "Pomerania",
    "Pomeranian culture",
    "Lithuania",
    "Republic of Kraków",
    "Reino da Polônia",
    "República das Duas Nações",
    "República das Duas Nações (Polônia-Lituânia)",
    "Cultura Masuriana Ocidental",
    "Cultura Masuriana Oriental",
    "Cultura da Cerâmica Estriada",
    "Cultura de Milograd",
    "Cultura de Únětice",
    "Cultura Lusaciana",
    "Cultura dos Vasos Funiliformes",
    "Culturas Neolíticas/Ferro do Leste",
    "Culturas da Idade do Ferro (Europa Oriental)",
    "Idade do Bronze Europeia",
    "Nemay",

    # 3. Estepes Russas profundas, Volga, Cáspio, Ásia Central e Sibéria
    "Volga Bulgars",
    "Mordvinians",
    "White Russia",
    "Other Rus Principalities",
    "Severians",
    "Ryazan",
    "White Horde",
    "Blue Horde",
    "Nogai Horde",
    "Astrakhan Khanate",
    "Principality of Kyiv",
    "Principality of Galicia-Volhynia",
    "Western Gokturk Khaganate",
    "Andronovo",
    "Karasuk culture",
    "Kelteminar culture",
    "Turan",
    "Khiva Khanate",
    "Oghuz",
    "Iranian pastoralists",
    "Skirii",
    "Akatziri",
    "Sabirs",
    "Durdzuks",
    "Khundzi",
    "Derbent",
    "Kakheti-Hereti",
    "Leks",
    "Maskat",
    "Tashir",
    "Artsakh",
    "Syunik",
    "Goghtn",
    "Albânia Caucasiana",
    "Xirvão",
    "Arrã",
    "Emirado de Tiflis",
    "Azerbaijan",
    "Média Atropatene",
    "Caucasian Alans",
    "South Russia",
    "Ucrânia",
    "Czarado da Rússia (Moscóvia)",
    "Rússia Soviética / URSS",
    "Cultura de Chernoles",

    # 4. África Subsaariana, Saara Ocidental/Equatorial e Canárias
    "Bantu",
    "Songhai",
    "French Equatorial Africa",
    "África Ocidental Francesa",
    "Saara Espanhol",
    "Rio do Ouro (Saara Espanhol)",
    "Guanches (Ilhas Canárias)",
    "Bega",
    "Sudão",
    "Sudão Anglo-Egípcio",

    # 5. Golfo Pérsico e Interior/Sul da Península Arábica
    "Kuwait",
    "Catar",
    "Trucial Oman",
    "Muscat",
    "British Protectorate",
    "Hail",
    "Emirate of Bin Shal'an",
    "Maan",
    "Négede (Arábia)",
    "Sultanato de Négede (Arábia)",
    "Arábia",
    "Reino Himiarita",
    "Império Elamita",
}


def main():
    era_files = sorted(ERAS_DIR.glob("*.geojson"), key=lambda p: int(p.stem))
    total_before = 0
    total_after = 0
    removed_names = set()

    global_index = {}

    for ef in era_files:
        year = int(ef.stem)
        data = json.loads(ef.read_text(encoding="utf-8"))
        feats = data.get("features", [])
        total_before += len(feats)

        kept = []
        for feat in feats:
            props = feat.get("properties") or {}
            nome = props.get("nome")
            if nome in EXCLUDE_POLITIES:
                removed_names.add(nome)
                continue
            kept.append(feat)

            area = float(props.get("area") or 0)
            if nome not in global_index:
                global_index[nome] = {
                    "nome": props["nome"],
                    "nomeEn": props.get("nomeEn", props["nome"]),
                    "tipo": "territorio",
                    "cor": props.get("cor", "#6366f1"),
                    "wikiSlug": props.get("wikiSlug", ""),
                    "wikiSlugEn": props.get("wikiSlugEn", ""),
                    "resumoLocal": props.get("resumoLocal", ""),
                    "resumoLocalEn": props.get("resumoLocalEn", ""),
                    "anoInicio": props["anoInicio"],
                    "anoFim": props["anoFim"],
                    "anoDestaque": year,
                    "peakArea": area,
                    "coordenadas": props.get("centro", [18.0, 37.5]),
                }
            else:
                entry = global_index[nome]
                entry["anoInicio"] = min(entry["anoInicio"], props["anoInicio"])
                entry["anoFim"] = max(entry["anoFim"], props["anoFim"])
                if area > entry["peakArea"]:
                    entry["peakArea"] = area
                    entry["anoDestaque"] = year
                    entry["coordenadas"] = props.get("centro", entry["coordenadas"])

        total_after += len(kept)
        data["features"] = kept
        ef.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    index_list = sorted(global_index.values(), key=lambda x: (-x["peakArea"], x["nome"]))
    for item in index_list:
        item.pop("peakArea", None)

    INDEX_PATH.write_text(
        json.dumps(index_list, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Polígonos nas 33 eras: {total_before} -> {total_after} (removidos: {total_before - total_after})")
    print(f"Territórios únicos removidos: {len(removed_names)}")
    print(f"Territórios únicos restantes no índice: {len(index_list)}")


if __name__ == "__main__":
    main()
