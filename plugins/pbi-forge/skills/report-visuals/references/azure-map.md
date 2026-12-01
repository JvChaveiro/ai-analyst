# Habilidade: Mapa Azure no Power BI (PBIP)

## Objetivo
Adicionar um mapa de bolhas Azure (`azureMap`) a uma página já existente de um relatório PBIP, com localização por geocoding ou por coordenadas lat/lng explícitas, série opcional para colorir as bolhas, e overrides sobre o `default_theme`.

`azureMap` é o visual de mapa. O `map` (Bing) legado deve ser migrado para ele: a Microsoft trocou o mapa nativo pelo Azure Maps e relatórios herdados ainda têm o `map`, inclusive dentro de bookmarks. Em auditoria de relatório herdado, procurar `"visualType": "map"` (e `filledMap`).

## Modos de localização

O Azure Map suporta dois modos. **Escolher o modo antes de preencher o template.**

### Modo geocoding — `visual.json`
Usa uma coluna de texto com nome geográfico (país, cidade, estado). O Azure Maps interpreta o texto e posiciona a bolha.
- `queryState`: chave `Category` (coluna de localização) + `Series` (opcional) + `Size` (valor numérico)
- `categoryLabels.show: true` — rótulos visíveis sobre as bolhas
- Requer `sortDefinition`
- `mapControls.geocodingCulture` (ex.: `pt-BR`)

### Modo lat/lng — `visual-latlong.json`
Usa colunas de latitude e longitude diretamente: `X` = longitude e `Y` = latitude.
- Sem `Size`, sem `sortDefinition`
- `categoryLabels.show: false` — não há rótulo de categoria no modo coordenadas
- A coluna pode ser `dataType: string` no TMDL — o visual aceita

**Forma do `queryState` em lat/lng:** só `X` (longitude) e `Y` (latitude), mais `Series` se houver,
com `queryRef` `entidade.coluna` (coluna sem agregação), **sem** os poços `Latitude`/`Longitude`
(que o `validate` acusa como `PBIR_ROLE_UNKNOWN`). O template `visual-latlong.json` segue essa forma.
A forma antiga do template (`queryRef` `Avg(...)` + poços `Latitude`/`Longitude` vazios) não tem prova
de render e foi abandonada.

Registro: 2026-12 · testado no Desktop (galeria de visuais, página Mapas)

## O que o tema cobre

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O `default_theme` define automaticamente as propriedades abaixo. O template traz só conteúdo (campos, posição, ordenação); a formatação vem do tema.

| Área | Propriedades cobertas pelo tema |
|---|---|
| `title` | `bold:true`, `fontSize:12`, `fontColor:#707070`, `alignment:left`, `titleWrap:false` |
| `subTitle` | `show:false` |
| `spacing` | `spaceBelowTitle:8`, `spaceBelowSubTitle:0`, `spaceBelowTitleArea:10` |
| `general` (container) | `keepLayerOrder:true` |
| rótulos | `#242424`, 1 casa; `categoryLabels` em negrito |

> **Estilo do mapa — diferenças em relação aos outros visuais:**
> - `padding`: todos 0D — o mapa ocupa o container sem espaçamento interno
> - `border`: visível com cor `#E0E0E0` e radius 6 — único visual com borda ativa por padrão
> - `background`: `show:true` — fundo visível
> - `title.show: false` — o título do container é oculto
>
> `zoom`, centro e `geocodingCulture` ficam só na instância.

## Configuração de referência

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- Faixa de filtros num grupo `filters` acima de um mapa largo.
- `mapControls`: `defaultStyle` fixo (ex.: `road`), navegação e seleção ligadas,
  `showStylePicker`/`showNavigationControls`/`showSelectionControl` conforme o caso (estilo:
  seletor desligado), `worldWrap`. Estilos disponíveis: grayscale light/dark, road, satellite,
  satellite com ruas.
- `bubbleLayer`: raio 8, mínimo 10, máximo 32, traço 1, `autoStrokeColor`, `mapTransparency 30`,
  `clusteringEnabled: false`. Camadas possíveis: bolha, cluster, mapa de calor, coluna 3D. Mapa por
  estado: `shapeMap` × `filledMap` do Azure.
- Cor da bolha por valor de série: `dataPoint` com seletor `Comparison` por valor.
- **Ficha do ponto como página de dica de ferramenta:** uma página `type: Tooltip` (~330×200, com um
  `cardVisual` multi-valor) ligada por `visualTooltip.section`, reaproveitada no hover de todas as
  páginas de mapa. O padrão de tooltip por página é geral; os valores acima são escolha de design.

Registro: 2026-11 · observado, sem reprodução

## Tokens

### Tokens comuns (ambos os modos)

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `16` |
| `<VISUAL_Y>` | Posição Y na página | `151.78` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `400` |
| `<VISUAL_WIDTH>` | Largura em pixels | `1240` |
| `<MAP_ZOOM>` | Nível de zoom inicial do mapa | `3` |
| `<MAP_CENTER_LATITUDE>` | Latitude do centro inicial do mapa | `-15.0` |
| `<MAP_CENTER_LONGITUDE>` | Longitude do centro inicial do mapa | `-50.0` |
| `<MAP_GEOCODING_CULTURE>` | Cultura usada para interpretar os nomes geográficos | `pt-BR` |

> **`mapControls` — o Power BI Desktop ajusta zoom e centro automaticamente ao abrir o arquivo.** Os valores definidos aqui são apenas o ponto de partida antes da primeira abertura.

### Tokens do modo geocoding (`visual.json`)

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<LOCATION_PROPERTY>` | Coluna de localização geográfica (geocoding) | `country_name` |
| `<SERIES_PROPERTY>` | Coluna de série (cor das bolhas) — remover `Series` do queryState se não usar | `segment_name` |
| `<SIZE_PROPERTY>` | Coluna de valor numérico (tamanho das bolhas) | `sales_amount` |

### Tokens do modo lat/lng (`visual-latlong.json`)

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<COORD_ENTITY>` | Tabela com as colunas de coordenadas | `fact_visits` |
| `<LAT_PROPERTY>` | Coluna de latitude | `latitude` |
| `<LNG_PROPERTY>` | Coluna de longitude | `longitude` |
| `<SERIES_ENTITY>` | Tabela com a coluna de série | `dim_status` |
| `<SERIES_PROPERTY>` | Coluna de série (cor das bolhas) | `status` |
| `<SERIES_VALUE_N>` | Valor textual de cada entrada da série | `Planejado` |
| `<SERIES_COLOR_ID_N>` | ColorId do `ThemeDataColor` para cada valor (índice em `dataColors` + 2) | `3` |

> **`dataPoint` por valor de série:** Replicar o bloco com `scopeId.Comparison` para cada valor da série. O seletor usa `ComparisonKind: 0` (igual), `Left` com a coluna e `Right` com o valor literal. Não usar `expr.In` — esse formato é rejeitado pelo parser do PBIP. O `scopeId` compara string exata, com caixa.

> **`Series` é opcional:** Se o mapa não precisar diferenciar cores por categoria, remover a chave `"Series"` completa do `queryState` e todos os blocos de `dataPoint` com seletor.

## Arquivos a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Usar `visual.json` para geocoding ou `visual-latlong.json` para lat/lng. Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerada e gerenciada pelo Power BI Desktop após a primeira abertura — a skill não cria nem edita essa seção.

## Validação

**Modo geocoding:**
- O mapa aparece com bolhas nas localizações geocodificadas
- Tamanho das bolhas proporcional ao valor da coluna `<SIZE_PROPERTY>`
- Rótulos de localização visíveis e em negrito sobre as bolhas (`categoryLabels.show: true`)

**Modo lat/lng:**
- O mapa aparece com bolhas nas coordenadas corretas (sem geocoding)
- Sem rótulos sobre as bolhas (`categoryLabels.show: false`)

**Ambos:**
- Cores das bolhas diferenciadas por `<SERIES_PROPERTY>` (se usado)
- Legenda visível na parte inferior com as séries
- Borda `#E0E0E0` visível ao redor do container
- Sem título no container (oculto por padrão — definir via header no Power BI Desktop)

## Armadilhas conhecidas

- **Nome de propriedade: o schema de tema embarcado é a melhor fonte**
  (`definitions.visual-azureMap`, 125 propriedades) — melhor que o Learn, que só descreve o
  painel. Confirmadas: `autoZoom`, `autoZoomIncludesReferenceLayer`, `defaultStyle`,
  `polygonFillColor`/`polygonStrokeColor`/`polygonStrokeWidth`/`polygonStrokeTransparency`,
  `unmappedObjectVisibility`/`unmappedObjectFillColor`/`unmappedObjectUseCustomColors`.
- **`autoZoom` vem ligado** e ignora `zoom`/`centerLatitude`/`centerLongitude` até ser posto em
  `false`.
- **Propriedade no card errado mata o render, e o `reload` não recupera.** `polygonFillColor`
  dentro de `referenceLayer` deixou o mapa só com os controles, sem tiles nem dados; reverter e
  recarregar não trouxe de volta — só fechar e reabrir o Desktop. Ao caçar o card de uma
  propriedade: configurar uma vez pela interface, salvar e ler o JSON gerado; entre tentativas,
  fechar e reabrir.
- **O save do Desktop regrava `zoom` e centro** (`centerLatitude`/`centerLongitude`) do mapa. Aparece
  no diff de qualquer save; não é mudança pedida — avaliar se vai no commit (restaurar ou
  reposicionar).
- **Limite do visual:** 30.000 feições e 30.000 pontos (filtro de página para ficar abaixo).

  Registro: 2026-10 · observado, sem reprodução
- **Papel Tooltips não aceita coluna crua:** embrulhar em `Aggregation(Function=Min)` (seguro para
  texto com uma linha por ponto).
- **Papéis duplicados:** o mesmo campo em dois papéis do visual exige o mesmo nome de exibição — erro
  do Desktop que o `validate` não pega.
- **Rótulo de localização:** mostra o valor do papel Localização (pôr uma ordem ali fez o mapa não
  desenhar nada); número sobre a bolha vai para o tooltip.
- **Visual copiado herda a página de tooltip** (`visualTooltip.section`) e o filtro salvo do slicer de
  origem.
- **DAX recusa variável chamada `post`** ("syntax for 'post' is incorrect"): renomear a `VAR`.

  Registro: 2026-11 · observado, sem reprodução

## Polígonos: camada de referência GeoJSON

Contornos (áreas, regiões) entram como **camada de referência GeoJSON empacotada**:
`objects.referenceLayer[0].properties.additionalDatasource.geoJson` com
`type: Literal 'packaged'`, `name: Literal '<arquivo>.geojson'` e `content: ResourcePackageItem`
(`RegisteredResources`, `PackageType 1`, `ItemName`), mais `polygonFillColor`/`polygonStrokeColor`
(`ThemeDataColor`) e `polygonStrokeTransparency`. O `.geojson` fica registrado em
`RegisteredResources` como qualquer recurso — **deixar o Desktop registrar o arquivo uma vez** antes
de referenciar à mão (o nome final é dele). Funciona com `Category` (geocoding) ou `X/Y/Series`.
Também testado: `filledMap{show, mapTransparency}`.

- **Ligada a dado:** o GeoJSON tem uma propriedade-chave por feição (texto) que casa com a coluna
  posta na `Category`; `unmappedObjectVisibility` esconde as feições sem dado no filtro atual (o
  slicer filtra os polígonos). **A chave da feição é o id da menor unidade**: casar pelo nome do pai
  acende todos os filhos.
- **Quando a `Category` é ponto**, os polígonos entram como feições não mapeadas.
- **É fotografia:** o GeoJSON é embutido no relatório e não atualiza com o refresh. GeoJSON grande
  (centenas de polígonos, vários MB) funciona.
- **Por URL (`datasourceType = url`, `referenceLayerUrl`):** achado no schema embarcado: o mapa leria
  a versão atual publicada num endereço. Sem reprodução.
- **Riscos a confirmar:** cor do preenchimento por dado (só cor fixa confirmada) e ponto (lat/long)
  mais polígono no mesmo visual.
- **Dado:** o que vai para o git (GeoJSON, `#table`) leva só ids, área e geometria; nomes de local e
  de pessoa viram código (`Unidade A`, `Área 01`); os nomes reais chegam pelo refresh, não pelo
  arquivo.
- **NDVI/raster** não se calcula com visual nativo; a via seria a camada de *tiles* do Azure Maps
  apontando para imagens publicadas por um servidor externo (`tileLayer`). Nunca testado.

Registro: 2026-11 · observado, sem reprodução

## Pipeline de geometria

Extração única da geometria do banco transacional (ex.: `ST_AsGeoJSON(polygon)` com id, área e
chave do pai) para um arquivo **fora do repositório**; o relatório **não** consulta o banco de
produção no refresh. Um script (biblioteca padrão) gera uma `FeatureCollection` com propriedades
mínimas (polígono de várias partes = `MultiPolygon`; GeoJSON é `[lng, lat]`). Ponto-no-polígono
(*ray casting*, anel externo menos furos) de cada ponto contra os polígonos **do próprio pai** →
tabela ponto × polígono (em empate, o de menor área; ponto fora de todo contorno é achado, não erro;
coordenada com vírgula decimal vira ponto). Saída como `#table(type table [...], {...})` em M, em
TMDL **sem `lineageTag`** (o Desktop gera). A tabela geográfica **não** se relaciona com a dimensão que
já filtra o fato (evita caminho ambíguo). Dados de exibição (nomes) vêm do banco do cliente, não do
arquivo versionado. Ponto-no-polígono também valida se a chave da coleta bate com o cadastro
geográfico.

Registro: 2026-11 · observado, sem reprodução

## Camada de caminho e cor da bolha pelo dado

- **Caminho** = `PathID` (trajeto) + `PointOrder` (ordem). Campo em **Legenda** (`Series`) abre um
  caminho por valor e parte o trajeto. Para colorir sem partir, tirar a legenda e pintar a bolha por
  formatação condicional em *Camada de marcadores → cor de preenchimento* (`bubbleLayer.fillColor`,
  valor do campo) com uma medida tipo `MIN(cor)`. Escrita à mão em `dataPoint.fill`, a cor renderiza
  mas fica invisível no painel de formato: **fazer pela interface**.
- A legenda nativa some (usar legenda em texto).
- Sequências que se intercalam com a mesma chave (dois coletores ao mesmo tempo) dão zigue-zague:
  separar abrindo trajeto novo sempre que a ordem volta para trás.
- Se a camada de caminho (preview) não existe no Desktop, a página não existe.

Registro: 2026-11 · observado, sem reprodução

## Mapa de calor é densidade, não interpolação

O calor soma o peso dos pontos dentro do raio; não preenche o espaço como krigagem. Para parecer um
mapa de intensidade:
- raio **em metros** maior que o espaçamento entre pontos (em pixels sai um anel por ponto);
- `heatMapUseSize` para pesar pelo `Size`;
- peso normalizado 0–1 numa medida (faixa categórica → 0,25/0,5/0,75/1; quantidade ÷ P90 da variável,
  para escalas comparáveis);
- filtrar só a última coleta por local (senão as datas somam);
- escala fixa `minDataScalingRange 0` / `maxDataScalingRange 1`; a cor é densidade somada (ponto
  isolado de peso 1 não chega ao vermelho → intensidade ~3);
- o calor não convive com a camada de caminho (fica cinza); convive com marcadores;
- sobre satélite, evitar verde no gradiente; contorno de referência com borda clara e interior
  escurecido dá contraste;
- slicer de parâmetro numa **tabela desconectada** é lido pela medida via `TREATAS` (o slicer não
  filtra o mapa).

A página deve dizer que o mapa de calor aproxima uma interpolação sem sê-lo. Foto em URL de storage
que exige login **não** é exibível em visual nativo.

Registro: 2026-11 · observado, sem reprodução

## Dados geográficos de campo

- Tabela de ocorrência que grava só **presença** (não há linha com quantidade zero): ponto "limpo" =
  ponto sem linha; o mapa parte do ponto com *left join* e trata ausência como zero (melhor: gravar a
  linha do ponto limpo na origem).
- Medir a qualidade da coordenada antes de desenhar: % de coordenadas válidas e % de GPS distintos por
  ponto (cadastro que usa a coordenada da sede repete o mesmo ponto); coordenada em texto vira
  decimal validado na origem.
- Um "mapa interpolado" desenhado por um app pode ser calculado na tela e não existir gravado.
- Duas caminhadas sob a mesma chave de publicação: separar pela chave da coleta.

Registro: 2026-11 · observado, sem reprodução
