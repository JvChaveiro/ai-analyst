# Skill: Cartão de Múltiplas Linhas (multiRowCard) no Power BI (PBIP)

> ⚠️ **Visual legado.** `multiRowCard` é descontinuado pela Microsoft — este reference
> existe apenas para manutenção de painéis antigos. Para novos trabalhos, use um
> `cardVisual` multi-valor (ver [card-visual.md](card-visual.md)). Migrar painéis existentes é decisão por cliente: o `validate` não acusa o legado, então o ganho é de
> padronização (ver [card-visual.md](card-visual.md)).

Cria um `multiRowCard` com N campos (mix de coluna/medida), com o estilo do `default_theme`: rótulo em
`#707070`, valor em negrito `#242424`, divisor sutil `#EBEBEB` entre cartões.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

## Quando usar

Lista vertical de campos de um único registro (ex.: dados cadastrais de um cliente/unidade),
quando uma tabela (reference `table-visual`) seria pesada demais pra poucos campos.

## Tokens

| Token | Descrição |
|---|---|
| `<FIELD_N_TABLE>` / `<FIELD_N_COLUMN>` | tabela/coluna (ou medida) do campo N |
| `<FIELD_N_DISPLAY_NAME>` | nome exibido ao cliente |
| `<VISUAL_ID>`, `<X>`, `<Y>`, `<Z>`, `<WIDTH>`, `<HEIGHT>` | posição (ver `pbip-conventions.md` seção 4) |

## Ordem de criação

1. Copiar `../templates/multi-row-card/multi-row-card.json`.
2. Duplicar o bloco de `projections[]` em `query.queryState.Values` uma vez por campo,
   preenchendo `<FIELD_N_*>`.
3. Preencher posição/tamanho.
4. Testar numa cópia do template `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`.

## Relacionado

- Reference `card-visual` — pra destacar **um** valor só, não uma lista de campos.
- Reference `table-visual` — pra tabela normal com várias linhas de dados.
