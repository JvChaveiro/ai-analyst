# Habilidade: Gráfico de Linhas e Colunas Clusterizadas no Power BI (PBIP)

## Objetivo
Adicionar um gráfico combinado de linhas e colunas clusterizadas (`lineClusteredColumnComboChart`) a uma página já existente de um relatório PBIP, com eixo Y primário (colunas agrupadas), eixo Y2 secundário (linha), marcadores, curva suave e overrides sobre o `default_theme`.

## Pré-requisitos
- Projeto PBIP com `default_theme` já aplicado
- Página de destino já existente em `Report/definition/pages/<PAGE_ID>/`
- Tabela e colunas já presentes no modelo semântico
- Um ID hexadecimal de 20 caracteres gerado para `<VISUAL_NAME>`

## O que o tema cobre

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O `default_theme` define automaticamente as propriedades abaixo. O template traz só conteúdo (campos, posição, ordenação); a formatação vem do tema, então um visual novo já nasce com as propriedades abaixo, sem ajuste manual.

| Área | Propriedades cobertas pelo tema |
|---|---|
| `padding` do container | 16px em todos os lados |
| `categoryAxis` | `showAxisTitle:false`, `labelColor:#707070` |
| `valueAxis` | `showAxisTitle:false`, `labelColor:#BDBDBD`, gridlines (`#EBEBEB`, solid, visível) |
| `title` | `bold:true`, `fontSize:12`, `fontColor:#707070`, `alignment:left`, `titleWrap:false` |
| `subTitle` | `show:false` |
| `spacing` | `spaceBelowTitle:0`, `spaceBelowSubTitle:0`, `spaceBelowTitleArea:10` |
| `general` (container) | `keepLayerOrder:true` |

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<CATEGORY_PROPERTY>` | Coluna do eixo X (categoria ou período) | `country_name` |
| `<Y_PROPERTY_1>` | Primeira coluna do eixo Y primário (colunas clusterizadas) | `sales_amount` |
| `<Y_PROPERTY_2>` | Segunda coluna do eixo Y primário (colunas clusterizadas) | `discount_amount` |
| `<Y2_PROPERTY>` | Coluna do eixo Y secundário (linha) | `profit_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `12.77` |
| `<VISUAL_Y>` | Posição Y na página | `233.46` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276` |
| `<VISUAL_WIDTH>` | Largura em pixels | `1224.24` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Diferenças em relação ao `lineStackedColumnComboChart`:**
> - `visualType`: `lineClusteredColumnComboChart`
> - `totals`: **ausente** — colunas clusterizadas não exibem total acumulado

> **Eixo Y primário vs Y secundário:**
> `Y` alimenta as colunas clusterizadas (eixo esquerdo, agrupadas lado a lado). `Y2` alimenta a linha (eixo direito). Sem `Series` no `queryState`.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- Colunas clusterizadas aparecem lado a lado no eixo Y esquerdo, por categoria
- Linha suave com marcadores aparece no eixo Y direito (secundário)
- **Sem** total acumulado (diferença do lineStackedColumnComboChart)
- Legenda visível na parte inferior
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
