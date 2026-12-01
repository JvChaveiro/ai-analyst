# Habilidade: Gráfico de Colunas Clusterizado no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de colunas clusterizado (`clusteredColumnChart`) a uma página já existente de um relatório PBIP, com posição, rótulos de valor acima das colunas e overrides sobre o `default_theme`.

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
| `<CATEGORY_PROPERTY>` | Coluna do eixo de categorias (texto, eixo X) | `region_name` |
| `<VALUE_PROPERTY>` | Coluna de valor (numérico, agregada por soma) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `16.26` |
| `<VISUAL_Y>` | Posição Y na página | `181.19` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `276.44` |
| `<VISUAL_WIDTH>` | Largura em pixels | `1224.24` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Diferença em relação ao `clusteredBarChart`:**
> A orientação é vertical (categorias no eixo X, valores no eixo Y). O column chart inclui `legend` e `zoom` em `objects`.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece na página com colunas verticais ordenadas em ordem decrescente
- Os rótulos de valor aparecem dentro das colunas (centralizados)
- Sem borda, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação

## Armadilhas conhecidas

- **Filtro Top N precisa do corpo `filter`.** Declarado em `filterConfig.filters` só com o tipo e o
  campo, sem o objeto `filter` (a condição), ele aparece no painel e **não limita nada**. Causa
  típica: o corpo se perdeu ao clonar o visual. Correção: copiar o bloco inteiro de um Top N que
  funciona e conferir Top N em toda auditoria de visual. Vale para qualquer gráfico cartesiano.

  Registro: 2026-08 · observado, sem reprodução
