# Habilidade: Gráfico de Barras Empilhadas no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de barras empilhadas (`barChart`) a uma página já existente de um relatório PBIP, com posição, séries, ordenação, rótulos de dados, totais e overrides sobre o `default_theme`.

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
| `legend` | Desabilitada por padrão — aparece automaticamente quando um campo está na série |

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<CATEGORY_PROPERTY>` | Coluna do eixo de categorias (texto, eixo Y) | `product_name` |
| `<SERIES_PROPERTY>` | Coluna de série (texto, agrupamento das pilhas) | `product_name` |
| `<VALUE_PROPERTY>` | Coluna de valor (numérico, agregada por soma) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `389ff9da0a731ed0f162` |
| `<VISUAL_X>` | Posição X na página | `326.38` |
| `<VISUAL_Y>` | Posição Y na página | `188.16` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276.44` |
| `<VISUAL_WIDTH>` | Largura em pixels | `651.61` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Legenda:** O objeto `legend` no template define apenas formatação (posição, fonte, cor), sem controlar visibilidade. A legenda aparece quando há campo na série e é controlada pelo tema. Em casos onde dois gráficos compartilham uma legenda externa, desabilitar explicitamente com `"show": false` dentro de `legend[0].properties`.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece na página com barras horizontais empilhadas por série
- A legenda aparece na parte inferior quando há campo de série preenchido
- O total aparece no final de cada barra empilhada
- Barras ordenadas em ordem decrescente de valor total
- Rótulos de dados visíveis nas seções das barras
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
