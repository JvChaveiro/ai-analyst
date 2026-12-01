# Skill: Gráfico de Funil (funnel) no Power BI (PBIP)

Cria um `funnel` com uma categoria (estágios) e uma medida, com o estilo do `default_theme`: rótulo de dado
fixo `#242424`, eixo de categoria em `#707070`.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

## Quando usar

Estágios sequenciais de um processo com queda de volume entre eles (ex.: funil de vendas,
funil de aprovação de pedido).

## Tokens

| Token | Descrição |
|---|---|
| `<CATEGORY_TABLE>` / `<CATEGORY_COLUMN>` | campo de estágio |
| `<VALUE_TABLE>` / `<VALUE_MEASURE>` | medida |
| `<VISUAL_ID>`, `<X>`, `<Y>`, `<Z>`, `<WIDTH>`, `<HEIGHT>` | posição |

## Ordem de criação

1. Copiar `../templates/funnel-chart/funnel-chart.json`.
2. Preencher `Category` e `Values` em `query.queryState`.
3. Testar numa cópia do template `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`.

## Relacionado

- Reference `bar-chart` desta skill — quando não há a ideia de "queda sequencial" entre categorias.
