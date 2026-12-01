# Habilidade: Gráfico de Linhas e Colunas Empilhadas no Power BI (PBIP)

## Objetivo
Adicionar um gráfico combinado de linhas e colunas empilhadas (`lineStackedColumnComboChart`) a uma página já existente de um relatório PBIP, com eixo Y primário (colunas empilhadas), eixo Y2 secundário (linha), marcadores, curva suave e overrides sobre o `default_theme`.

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
| `<CATEGORY_PROPERTY>` | Coluna do eixo X (geralmente data ou período) | `order_date` |
| `<Y_PROPERTY_1>` | Primeira coluna do eixo Y primário (colunas empilhadas) | `sales_amount` |
| `<Y_PROPERTY_2>` | Segunda coluna do eixo Y primário (colunas empilhadas) | `discount_amount` |
| `<Y2_PROPERTY>` | Coluna do eixo Y secundário (linha) | `profit_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `12.77` |
| `<VISUAL_Y>` | Posição Y na página | `233.46` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276` |
| `<VISUAL_WIDTH>` | Largura em pixels | `1224.24` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Eixo Y primário vs Y secundário:**
> `Y` alimenta as colunas empilhadas (eixo esquerdo). `Y2` alimenta a linha (eixo direito). Ambos são múltiplos Y sem chave `Series` no `queryState`.

> **Adicionando mais colunas empilhadas:**
> Inclua projeções adicionais em `Y.projections`. Cada métrica extra precisa de seu próprio `queryRef`, `nativeQueryRef` e `displayName`.

> **Diferenças em relação ao `lineChart`:**
> - `visualType`: `lineStackedColumnComboChart`
> - `queryState` tem `Y2` (eixo secundário) além de `Y`
> - `valueAxis` tem propriedades extras de eixo secundário: `secShow`, `secLabelColor`, `secFontFamily`, `secLabelDisplayUnits`, `secFontSize`, `secBold`
> - `labels` tem **dois objetos**: o global (para Y primário) e um com `selector` por `queryRef` do Y2 — define `enableBackground:true` e `backgroundColor: ThemeDataColor ColorId 4`
> - `dataPoint` define a cor da linha Y2 via `selector` (ThemeDataColor ColorId 4)
> - `totals`: `show: true` (exibe total nas colunas empilhadas)
> - `lineStyles.areaShow`: `false` (não preenche área)
> - `labels` global não tem `horizontalAlignment` (ausente no arquivo de referência)

> **Diferenças em relação ao `stackedColumnChart`:**
> - Adiciona eixo Y2 com linha sobreposta
> - `valueAxis` tem propriedades de eixo secundário (`sec*`)
> - `labels` tem segundo objeto com `selector` para estilizar o rótulo da linha
> - `dataPoint` presente para cor da linha
> - `lineStyles`, `markers`, `seriesLabels` presentes (herdados da linha)

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- Colunas empilhadas aparecem no eixo Y esquerdo, ordenadas temporalmente
- Linha suave com marcadores aparece no eixo Y direito (secundário)
- Total das colunas visível no topo de cada barra
- Legenda visível na parte inferior
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
