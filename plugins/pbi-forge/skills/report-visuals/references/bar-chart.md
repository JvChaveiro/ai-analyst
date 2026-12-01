# Habilidade: Gráfico de Barras Clusterizado no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de barras clusterizado (`clusteredBarChart`) a uma página já existente de um relatório PBIP, com posição, ordenação, rótulos de dados e overrides sobre o `default_theme`.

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
| `<CATEGORY_PROPERTY>` | Coluna do eixo de categorias (texto) | `product_name` |
| `<VALUE_PROPERTY>` | Coluna de valor (numérico, agregada por soma) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `389ff9da0a731ed0f162` |
| `<VISUAL_X>` | Posição X na página | `326.38` |
| `<VISUAL_Y>` | Posição Y na página | `188.16` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276.44` |
| `<VISUAL_WIDTH>` | Largura em pixels | `651.61` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece na página com barras horizontais
- Barras ordenadas em ordem decrescente de valor
- Rótulos de dados visíveis nas barras
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação

## Armadilhas conhecidas

- **"Valor (percentual)" no rótulo é recurso nativo.** O rótulo "N (P%)" não exige medida de texto:
  o rótulo de detalhe nativo (`labels.enableDetailDataLabel`) entrega o segundo valor. Regra geral:
  antes de concluir que "não existe", procurar o recurso novo do produto; formatação nativa vence
  medida de texto.

  Registro: 2026-08 · observado, sem reprodução
- **Cor de `labels` não vai em `{solid:{color:…}}`.** `titleColor`, `detailColor` e
  `backgroundColor` em `labels` escritos como `{"solid":{"color":{…}}}` dão
  `PBIR_FORMATTING_PROP_NESTED` e são inertes: remover (a cor do rótulo vem do tema, ou de
  `color`, na forma que o Desktop grava). Vale para toda a família cartesiana.

  Registro: 2026-08 · observado, sem reprodução
- **Top N sem corpo `filter` não limita nada.** Ver [column-chart.md](column-chart.md).
