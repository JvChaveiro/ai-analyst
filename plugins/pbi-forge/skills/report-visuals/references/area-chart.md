# Habilidade: Gráfico de Área no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de área (`areaChart`) a uma página já existente de um relatório PBIP, com posição, marcadores, área preenchida com curva suave e overrides sobre o `default_theme`.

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
| `<VALUE_PROPERTY>` | Coluna de valor (numérico, primeira ou única métrica) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `12.77` |
| `<VISUAL_Y>` | Posição Y na página | `233.46` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276` |
| `<VISUAL_WIDTH>` | Largura em pixels | `1224.24` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Múltiplas métricas no eixo Y:**
> Para adicionar mais áreas, inclua projeções adicionais na lista `Y.projections`. Cada métrica extra precisa de seu próprio `queryRef`, `nativeQueryRef` e `displayName`.

> **Diferença em relação ao `lineChart`:**
> Apenas dois pontos diferem: `visualType` é `areaChart` e `lineStyles.areaShow` é `true`. O `areaChart` também não inclui a chave `Series` no `queryState` — ao contrário do `lineChart` que registra `"Series": { "projections": [] }` explicitamente.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece na página com área(s) preenchida(s) sob a curva suave, ordenadas temporalmente
- Marcadores visíveis em cada ponto de dado
- Legenda visível na parte inferior
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
