# Atlas Histórico Interativo do Mediterrâneo (V2.0 Enciclopédica)

Mapa histórico interativo (**7000 a.C. – 1922 d.C.**) construído em HTML, CSS, JavaScript modular (ES Modules) e Leaflet, com **33 recortes cartográficos século a século**, integração ao vivo à API da Wikipédia (PT-BR / fallback EN) e pipeline de recorte costeiro e curadoria em Python.

### Destaques da V2.0
- **33 Eras Históricas (`data/eras/`):** fronteiras históricas reais da base aberta `historical-basemaps`, recortadas pelo litoral real (Natural Earth 1:50m), traduzidas para PT-BR, com paleta consistente por civilização e **388 impérios, reinos e povos únicos** pesquisáveis globalmente (`data/territories_index.json`).
- **276 Pontos Históricos (`data/cities.json`):** divididos em **4 filtros independentes** — **Cidades**, **Sítios Arqueológicos**, **Batalhas** e **Monumentos & Maravilhas** (com hierarquia inteligente por zoom e atenção especial à Península Ibérica e Portugal).
- **34 Campanhas Militares (`data/campaigns.json`):** da Batalha de Megido e Troia até as Guerras Púnicas, Expansão Omíada, Reconquista Portuguesa, Lepanto, Napoleão e Galípoli.
- **22 Rotas Comerciais (`data/trade_routes.json`):** distribuídas em **5 categorias filtráveis** (`Grãos`, `Metais`, `Especiarias & Seda`, `Vinho & Azeite`, `Luxo, Púrpura & Sal`).

---

## 1. Como abrir o site no computador

> **Importante:** nunca abra o `index.html` dando dois cliques na pasta. O navegador bloqueia módulos JS e arquivos `.json` por segurança (CORS) e o mapa fica vazio/preto.

1. Abra o **PowerShell** (ou o terminal do VS Code) na pasta do projeto:
   ```powershell
   cd C:\Users\Luidy\Desktop\atlas-mediterraneo
   ```
2. Suba o servidor local com Python:
   ```powershell
   python -m http.server 8000
   ```
   *(Mantenha o terminal aberto enquanto usa o site. Para encerrar, aperte `Ctrl + C`.)*
3. Acesse no navegador:
   ```text
   http://localhost:8000
   ```

**Alternativa no VS Code:** clique em **Go Live** (extensão *Live Server*) no canto inferior direito.

### Atalhos úteis
* **`Ctrl + F5`:** recarrega a página limpando o cache.
* **`Espaço`:** Play / Pause na linha do tempo.
* **Zoom no mapa:** aproxime para revelar cidades secundárias, sítios regionais e reinos menores sem poluir a visão geral.

---

## 2. Pipeline Cartográfico (Python)

Os mapas de territórios em `data/eras/` são gerados automaticamente a partir da base aberta [`aourednik/historical-basemaps`](https://github.com/aourednik/historical-basemaps) + litoral real Natural Earth 1:50m + suplementos históricos mediterrâneos (ex.: Grécia Micênica, Alasiya/Chipre, Fenícios, Tartessos, Lídia, Estados Cruzados, Normandos da Sicília e República de Gênova).

### Instalação da dependência (uma vez)
```powershell
pip install shapely
```

### Reconstruir as 33 eras e o índice global de busca
```powershell
python scripts/download_basemaps.py
python scripts/build_basemaps.py
```

* O script `scripts/build_basemaps.py` recorta cada era para o Mediterrâneo amplo (`-15°` a `52°` lon / `21°` a `53°` lat), intersecta com a malha costeira, traduz para PT-BR, atribui cores consistentes e gera `data/territories_index.json`.
* O script legado `scripts/clip_coastlines.py` e a pasta `data/eras_raw/` permanecem preservados caso queira recortar polígonos autorais customizados.

---

## 3. Estrutura do projeto

```text
atlas-mediterraneo/
├── index.html                        # Interface, filtros e Inspetor Histórico
├── README.md                         # Este guia
├── css/
│   └── styles.css                    # Visual de mapa antigo (sépia, vinheta, painéis)
├── src/
│   ├── main.js                       # Inicialização, estado global e controle de renderização
│   ├── config.js                     # 33 eras, âncoras do slider, paleta e rótulos
│   ├── dataRegistry.js               # Lazy load, filtros independentes e busca global
│   ├── wikiService.js                # Consulta à Wikipédia PT-BR + fallback EN + cache
│   ├── timelineEngine.js             # Escala não-linear do slider e Play/Pause
│   ├── mapEngine.js                  # Renderização Leaflet, hierarquia por zoom e otimização de Play
│   └── uiController.js               # Eventos, filtros, busca com badges e Inspetor
├── data/
│   ├── cities.json                   # 276 pontos (cidades, sítios, batalhas e monumentos)
│   ├── campaigns.json                # 34 campanhas militares animadas
│   ├── trade_routes.json             # 22 rotas comerciais em 5 categorias
│   ├── territories_index.json        # Índice global dos 388 territórios para busca instantânea
│   ├── eras/                         # 33 GeoJSONs recortados pela costa (lidos pelo site)
│   └── eras_raw/                     # Backup dos polígonos autorais da V1
└── scripts/
    ├── download_basemaps.py          # Baixa os 32 recortes base do historical-basemaps
    ├── build_basemaps.py             # Filtra, traduz PT-BR, recorta pela costa e gera índice
    ├── clip_coastlines.py            # Recorte costeiro para polígonos autorais
    └── cache/                        # Cache local (ignorado pelo Git)
```

---

## 4. Créditos e Licenças de Dados

- **Fronteiras Históricas:** [`historical-basemaps`](https://github.com/aourednik/historical-basemaps) por André Ourednik e colaboradores (licenciado sob GPL-3.0 / CC-BY).
- **Litoral e Países Atuais:** [Natural Earth](https://www.naturalearthdata.com/) (Domínio Público).
- **Mapa Base Físico:** Esri / US National Park Service.
- **Resumos e Imagens:** API REST da [Wikipédia](https://pt.wikipedia.org/) (CC BY-SA).
