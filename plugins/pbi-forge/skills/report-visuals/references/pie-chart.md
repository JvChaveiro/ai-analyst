# Habilidade: Gráfico de Pizza no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de pizza (`pieChart`) a uma página já existente de um relatório PBIP, com rótulos de percentual e valor, legenda e overrides sobre o `default_theme`.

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
| `spacing` | `spaceBelowTitle:0`, `spaceBelowSubTitle:0`, `spaceBelowTitleArea:10` |
| `general` (container) | `keepLayerOrder:true` |

> O pie chart **não possui** `categoryAxis` nem `valueAxis` — os eixos não se aplicam a esse tipo de visual.

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<CATEGORY_PROPERTY>` | Coluna que define os fatias (categorias da legenda) | `country_name` |
| `<VALUE_PROPERTY>` | Coluna de valor numérico (tamanho de cada fatia) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `258.02` |
| `<VISUAL_Y>` | Posição Y na página | `108.77` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `275.73` |
| `<VISUAL_WIDTH>` | Largura em pixels | `432.57` |

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Estrutura simplificada em relação aos outros visuais:**
> - Sem `categoryAxis`, `valueAxis`, `zoom`, `lineStyles`, `markers` ou `seriesLabels`
> - `general` em `objects` existe mas com propriedades vazias (`{}`)
> - `dataPoint` define o estilo de borda das fatias (sem borda por padrão)
> - `slices` define o ângulo de início da primeira fatia (`startAngle: 0`)
> - `labels` exibe o valor com 1 casa decimal e o percentual sem casas decimais

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece com fatias proporcionais ao valor de cada categoria
- Rótulos visíveis em cada fatia (percentual + valor)
- Legenda visível na parte inferior com as categorias
- Sem borda nas fatias — padrão do tema
- Sem borda no container, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação

## Armadilhas conhecidas

- **Pizza não leva `slices.innerRadiusRatio`.** O Desktop não expõe controle de raio na pizza; a
  propriedade só existe na rosca ([donut-chart.md](donut-chart.md)). Escrevê-la na pizza deixa quem
  mantém o visual sem como ajustar pela interface.

  Registro: 2026-08 · observado, sem reprodução
