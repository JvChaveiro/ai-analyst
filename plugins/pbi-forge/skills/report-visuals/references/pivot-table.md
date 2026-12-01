# Skill: Tabela Matriz (pivotTable) no Power BI (PBIP)

Cria um `pivotTable` (matrix) com linhas hierárquicas + colunas de valores, com o estilo do `default_theme`:
mesma paleta e grade do `tableEx` (`#707070` texto, `#EBEBEB` grade horizontal), layout
`Compact`.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

## Quando usar

Quando os dados têm hierarquia nas linhas (ex.: Região → Cidade → Vendedor) e você
precisa de subtotal por nível — é isso que diferencia do `tableEx` (reference `table-visual`),
que é uma tabela "flat".

## Tokens

| Token | Descrição |
|---|---|
| `<ROW_N_TABLE>` / `<ROW_N_COLUMN>` | campo de linha N (hierarquia, na ordem que aparece) |
| `<VALUE_N_TABLE>` / `<VALUE_N_COLUMN_OR_MEASURE>` | campo de valor N |
| `<VISUAL_ID>`, `<X>`, `<Y>`, `<Z>`, `<WIDTH>`, `<HEIGHT>` | posição |

## Ordem de criação

1. Copiar `../templates/pivot-table/pivot-table.json`.
2. Preencher `Rows.projections[]` (um por nível de hierarquia, na ordem visual) e
   `Values.projections[]` (um por coluna de valor).
3. Testar numa cópia do template `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`.

## Relacionado

- Reference `table-visual` — tabela flat, sem hierarquia de linha.
