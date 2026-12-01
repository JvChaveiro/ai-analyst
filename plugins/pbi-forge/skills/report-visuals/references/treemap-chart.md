# Habilidade: Gráfico de Mapa de Árvore no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de mapa de árvore (`treemap`) a uma página já existente de um relatório PBIP, com rótulos de valor, rótulos de categoria em negrito, legenda e overrides sobre o `default_theme`.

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
| `title` | `bold:true`, `fontSize:12`, `fontColor:#707070`, `alignment:left`, `titleWrap:false` |
| `subTitle` | `show:false` |
| `spacing` | `spaceBelowTitle:8`, `spaceBelowSubTitle:0`, `spaceBelowTitleArea:10` |
| `general` (container) | `keepLayerOrder:true` |

> O treemap **não possui** `categoryAxis` nem `valueAxis` — os eixos não se aplicam a esse tipo de visual.

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<GROUP_PROPERTY>` | Coluna que define os blocos (agrupamento) | `country_name` |
| `<VALUE_PROPERTY>` | Coluna de valor numérico (tamanho de cada bloco) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `258.02` |
| `<VISUAL_Y>` | Posição Y na página | `108.77` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `275.73` |
| `<VISUAL_WIDTH>` | Largura em pixels | `432.57` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Diferença de nomenclatura no `queryState`:**
> O treemap usa `"Group"` (não `"Category"`) para a coluna de agrupamento e `"Values"` (não `"Y"`) para a coluna de valor. Esses são os nomes de campo esperados pelo `visualType: "treemap"`.

> **Entradas com `selector` em `labels` e `categoryLabels`:**
> Cada uma dessas seções tem duas entradas: a primeira define as propriedades padrão, a segunda (com `selector.data.dataViewWildcard`) aplica a cor do tema a cada item individualmente. Essas entradas são geradas pelo Power BI e devem ser mantidas como estão.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece com blocos retangulares proporcionais ao valor
- Rótulos de valor visíveis dentro de cada bloco
- Rótulos de categoria em negrito sobre cada bloco
- Legenda visível na parte inferior com as categorias
- Sem borda no container, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação
