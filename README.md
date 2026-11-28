# Atlas Histórico Interativo do Mediterrâneo

Mapa histórico interativo (7000 a.C. – 1922 d.C.) construído em HTML, CSS, JavaScript modular (ES Modules) e Leaflet, com integração ao vivo à API da Wikipédia (PT-BR / fallback EN) e recorte costeiro via Python.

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

### Atalhos úteis durante os testes
* **`Ctrl + F5`:** recarrega a página limpando o cache (use sempre após editar JS, CSS ou GeoJSON).
* **`Espaço`:** Play / Pause na linha do tempo.
* **`F12` → Console:** verifica se algum arquivo JSON ou módulo JS deu erro de sintaxe.

---

## 2. Como rodar o script de recorte de fronteiras (Python)

O script `scripts/clip_coastlines.py` pega os polígonos brutos de `data/eras_raw/`, recorta automaticamente tudo que vaza para o mar usando o litoral real (Natural Earth 1:50m) e salva os arquivos finais prontos em `data/eras/`.

### Instalação da dependência (só precisa fazer uma vez)
```powershell
pip install shapely
```

### Executar o recorte sempre que editar um território
```powershell
python scripts/clip_coastlines.py
```

### Fluxo correto para corrigir ou criar territórios
1. **Edite sempre em `data/eras_raw/<ano>.geojson`** (nunca direto em `data/eras/`, senão o script sobrescreve sua edição na próxima execução).
2. Pode desenhar o polígono folgado por cima do mar (para garantir que ilhas e penínsulas entrem inteiras — ex.: Creta, Chipre, Sicília).
3. Rode `python scripts/clip_coastlines.py`.
4. Atualize o navegador com **`Ctrl + F5`**.

*Dica:* para editar polígonos visualmente, arraste o arquivo de `data/eras_raw/` para [geojson.io](https://geojson.io/), ajuste os vértices, baixe de volta para `data/eras_raw/` e rode o script.

---

## 3. Estrutura do projeto

```text
atlas-mediterraneo/
├── index.html              # Estrutura da página e painéis
├── README.md               # Este guia
├── css/
│   └── styles.css          # Visual de mapa antigo (sépia, vinheta, painéis)
├── src/
│   ├── main.js             # Inicialização e estado global
│   ├── config.js           # Eras, âncoras do slider, paleta e URLs
│   ├── dataRegistry.js     # Carregamento sob demanda (lazy load) e busca
│   ├── wikiService.js      # Consulta à Wikipédia PT-BR + fallback EN + cache
│   ├── timelineEngine.js   # Escala não-linear do slider e Play/Pause
│   ├── mapEngine.js        # Renderização no Leaflet (territórios, rotas, setas)
│   └── uiController.js     # Eventos de botões, filtros, busca e painel lateral
├── data/
│   ├── cities.json         # Cidades, sítios arqueológicos e batalhas
│   ├── campaigns.json      # Setas animadas de guerras e invasões
│   ├── trade_routes.json   # Rotas comerciais (graos, metais, especiarias)
│   ├── eras_raw/           # Polígonos brutos editáveis (fonte para o script)
│   └── eras/               # Polígonos finais recortados pela costa (lidos pelo site)
└── scripts/
    ├── clip_coastlines.py  # Recorta data/eras_raw/ -> data/eras/
    └── cache/              # Malha costeira baixada automaticamente (ne_50m_land)
```

---

## 4. Como adicionar conteúdo novo

* **Todas as coordenadas nos arquivos JSON/GeoJSON seguem o padrão `[longitude, latitude]`** (ex.: Troia = `[26.24, 39.96]`).
* **Anos a.C.** são sempre números negativos (`1200 a.C.` = `-1200`).
* **`wikiSlug`** é o final exato da URL do artigo na Wikipédia em português (ex.: `Guerra_de_Troia`).

### Adicionar cidade, sítio ou batalha (`data/cities.json`)
```json
{
  "id": "exemplo-id",
  "tipo": "cidade",
  "nome": "Nome Antigo",
  "nomeAtual": "Local Atual",
  "anoInicio": -1200,
  "anoFim": -500,
  "wikiSlug": "Artigo_na_Wikipedia",
  "wikiSlugEn": "English_Article",
  "resumoLocal": "Resumo curto exibido caso fique offline.",
  "coordenadas": [23.73, 37.98]
}
```
*(Em `"tipo"`, use `"cidade"`, `"sitio"` ou `"batalha"`.)*

### Adicionar uma nova era no mapa
1. Crie o GeoJSON bruto em `data/eras_raw/<ano>.geojson`.
2. Rode `python scripts/clip_coastlines.py` para gerar `data/eras/<ano>.geojson`.
3. Registre a era em `TIMELINE_STOPS` e `ERA_GEOJSON_INDEX` dentro de `src/config.js`.

---

## 5. Comandos úteis de conferência e Git (GitHub)

### Listar todos os arquivos e tamanhos (PowerShell)
```powershell
Get-ChildItem -Recurse -File | Where-Object { $_.FullName -notmatch '\\\.git\\' } | Select-Object @{N='Arquivo';E={$_.FullName.Replace((Get-Location).Path + '\','')}}, Length | Format-Table -AutoSize
```

### Subir alterações para o GitHub (depois de criar o repositório)
```powershell
git status
git add .
git commit -m "Descreva o que foi alterado"
git push
```

> **Dica de `.gitignore`:** crie um arquivo `.gitignore` na raiz contendo `scripts/cache/` para não subir o arquivo pesado de malha costeira para o GitHub (o script baixa novamente se precisar).