# Tipos de visual: classificação

Referência para classificar cada `visualType` encontrado nos `visual.json`. Usada na Etapa 1
(inventário) e no vocabulário dos tipos legíveis da documentação.

---

## 1. Tabela de classificação

| `visualType` | Classificação | Nome na documentação |
|---|---|---|
| `clusteredColumnChart`, `columnChart` | Gráfico | gráfico de colunas clusterizadas |
| `clusteredBarChart`, `barChart` | Gráfico | gráfico de barras clusterizadas |
| `stackedColumnChart` | Gráfico | gráfico de colunas empilhadas |
| `stackedBarChart` | Gráfico | gráfico de barras empilhadas |
| `hundredPercentStackedColumnChart` | Gráfico | gráfico de colunas 100% empilhadas |
| `hundredPercentStackedBarChart` | Gráfico | gráfico de barras 100% empilhadas |
| `lineChart` | Gráfico | gráfico de linhas |
| `lineClusteredColumnComboChart` | Gráfico | gráfico combinado (linhas + colunas) |
| `pieChart` | Gráfico | gráfico de pizza |
| `donutChart` | **Depende** (§2) | gráfico de rosca |
| `funnel` | Gráfico | gráfico de funil |
| `treemap` | Gráfico | mapa de árvore |
| `scatterChart` | Gráfico | gráfico de dispersão |
| `waterfallChart` | Gráfico | gráfico cascata |
| `map`, `filledMap`, `azureMap` | Gráfico | mapa |
| `tableEx` | Tabela | tabela |
| `matrix` | Tabela | matriz |
| `pivotTable` | Tabela | tabela dinâmica |
| `cardVisual`, `card` | Indicador | cartão |
| `multiRowCard` | Indicador | cartão de múltiplas linhas |
| `kpiVisual` | Indicador | KPI |
| `slicer`, `advancedSlicerVisual` | Filtro | filtro |
| `image` | Verificar (§3) | |
| `textbox` | Verificar (§4) | |
| `actionButton`, `shape`, `basicShape` | Ignorar | |
| `scorecard` | Caso a caso | |
| (arquivo com `visualGroup`) | Grupo (§5) | |

---

## 2. `donutChart` depende do uso

- **Proporção única** sem categoria (por exemplo, % atingido × restante): documentar como
  **indicador**.
- **Distribuição** com várias categorias e legenda: documentar como **gráfico**.

## 3. `image`: verificar o tooltip

- Com `visualLink.tooltip` apontando para uma medida: é um **Informativo (i)**
  (`content-rules.md §6`).
- Sem isso: imagem decorativa, **ignorar**.

## 4. `textbox`: verificar o grupo

- Com `parentGroupName`: **título de grupo** (de indicadores ou de seção de gráficos). Extrair o
  texto.
- Sem: título decorativo ou de página, **ignorar**.

## 5. Contêiner de grupo

O `visual.json` de um grupo traz `visualGroup` no lugar de `visual`. É **grupo**, não visual de
tipo desconhecido: não entra no documento como visual, mas fornece a posição que se soma à dos
filhos e, em `visualGroup.displayName`, o nome do grupo.

## 6. Página de tooltip

Todo visual de uma página de tooltip (`"type": "Tooltip"` no `page.json`) é classificado como
gráfico, qualquer que seja o `visualType` (`document-format.md §3`).
