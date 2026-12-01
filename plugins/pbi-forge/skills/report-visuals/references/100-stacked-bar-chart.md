# Habilidade: Gráfico de Barras 100% Empilhadas no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de barras 100% empilhadas (`hundredPercentStackedBarChart`) a uma página já existente de um relatório PBIP, com posição, séries, rótulos de percentual dentro dos segmentos, legenda e overrides sobre o `default_theme`.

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
| `<CATEGORY_PROPERTY>` | Coluna do eixo de categorias (texto, eixo Y) | `region_name` |
| `<SERIES_PROPERTY>` | Coluna de série (texto, agrupamento dos segmentos) | `segment_name` |
| `<VALUE_PROPERTY>` | Coluna de valor (numérico, agregada por soma) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `203.26` |
| `<VISUAL_Y>` | Posição Y na página | `260.18` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `340.32` |
| `<VISUAL_WIDTH>` | Largura em pixels | `673.68` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Diferenças em relação ao barChart empilhado:**
> - `labels`: exibe o percentual dentro de cada segmento (`enableValueDataLabel: true`, `labelPosition: 'InsideCenter'`)
> - `legend`: sempre visível (`show: true` explícito) e com gradiente habilitado (`showGradientLegend: true`)
> - `zoom`: objeto adicional com `show: false`

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece na página com barras horizontais onde cada barra soma 100%
- O percentual de cada segmento aparece centralizado dentro da barra
- A legenda está visível na parte inferior com os valores de série
- Barras ordenadas em ordem decrescente pelo valor total original
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
