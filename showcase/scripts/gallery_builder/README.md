# gallery_builder

Suíte de geração do relatório **`showcase/visual_gallery.pbip`**. A configuração das páginas vive em
`gallery_config.py`; os specs dos visuais, em `build_visuals.py`. Página ou visual novo = entrada nova
na configuração. Os scripts são **idempotentes**: não sobrescrevem o que existe (`--force` regera).

| Script | O que faz |
|---|---|
| `gallery_config.py` | Registro das páginas (ids, SVG, navegador, altura, blocos brancos) |
| `make_project.py` | `.pbip`, `.platform`, `definition.pbir`, `report.json` (tema + SVGs + ícones), bookmarks |
| `make_svgs.py` | Fundos SVG em `StaticResources/RegisteredResources/` e a imagem de exemplo |
| `make_pages.py` | `page.json` + `pageNavigator` de cada página e `pages.json` |
| `builder.py` | Biblioteca: monta `visual.json` a partir de `report-visuals/templates/<visual>/` |
| `build_visuals.py` | Specs de todos os visuais da galeria e execução |
| `apply_interactions.py` | `visualInteractions` (`NoFilter`) das páginas Filtros e Alternância |
| `audit.py` | BOM, parse JSON, token restante, `name` × pasta. Aceita `<Report> [<SemanticModel>]` |

## Como o builder monta um visual

Dois modos, ambos partindo do template da pasta do visual (ex.: `bar-chart`):

- **wells** (gráficos, tabelas, matrizes): neutraliza os tokens `<...>` para o JSON fazer parse,
  reconstrói `queryState` e `sortDefinition` com os helpers `col()`, `meas()` e `sort_by()`, injeta
  título e subtítulo. O argumento `post` de cada spec aplica extras (formatação condicional, linhas
  de análise, field parameter, tooltip).
- **tokens** (cartões, segmentações, botões, texto, imagem): substitui `<TOKEN>` direto no texto e
  falha se sobrar algum.

Também gera grupos (`visualGroup`, `groupMode: ScaleMode`) e o `bookmarkNavigator`.

## Uso

```bash
cd showcase/scripts/gallery_builder
python make_project.py
python make_svgs.py
python make_pages.py        # --force regera páginas existentes
python build_visuals.py     # --force regera visuais existentes
python apply_interactions.py
python audit.py
```

Use `python` (não `python -I`): os scripts importam `gallery_config` e `builder` da própria pasta.

Os dados do modelo são gerados à parte por [`../generate_gallery_data/`](../generate_gallery_data/).

## Armadilhas

- Bookmark escrito à mão exige a propriedade `visualContainers` (mesmo vazia) em cada seção de
  `explorationState`; sem ela o Desktop rejeita. `make_project.py` já a inclui.
- Todos os arquivos saem em UTF-8 **sem BOM**: o Desktop rejeita BOM em qualquer arquivo do projeto.
- Os limites da formatação condicional e da linha de referência (`FAIXA_ALTA`, `FAIXA_MEDIA`,
  `LINHA_REFERENCIA`) dependem da escala dos dados de `generate_gallery_data.py`; mudou a escala,
  reajuste.
