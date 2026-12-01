# Skill: Small Multiples em Visuais Cartesianos (PBIP)

## Objetivo

Transformar um visual cartesiano **existente** (barras, colunas, linhas, área) em uma
grade de múltiplos pequenos — um mini-gráfico por valor de uma dimensão — editando o
`visual.json`. É uma skill de **ferramenta**: ela não cria o visual; o visual é criado
antes pelo reference do tipo correspondente desta skill.

## Pré-requisitos

- Visual cartesiano já existente em `Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json`
- Coluna de quebra (uma por mini-gráfico) presente no modelo — poucos valores distintos
  (2–9; acima disso a grade fica ilegível)

## O que editar (3 blocos — ver `templates/small-multiples/small-multiples-blocks.json`)

1. **`visual.query.queryState`** — adicionar o well `"SmallMultiples"` com a projeção da
   coluna de quebra (mesma estrutura de projeção dos demais wells).
2. **`visual.objects.smallMultiplesLayout`** — grade: `rowCount`/`columnCount` (Literal
   com sufixo `L`), linhas de grade internas (`gridLineType: 'inner'`, `gridLineColor`
   `#EBEBEB`, `backgroundTransparency`).
3. **`visual.objects.subheader`** — o título de cada mini-gráfico: 10pt, `#707070`,
   negrito, topo/centro (estilo da casa).

Dimensionar a grade pelo nº de valores da coluna: 4 valores → 2×2; 6 valores → 2×3.

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Tabela da coluna de quebra | `dim_region` |
| `<SMALL_MULTIPLES_PROPERTY>` | Coluna de quebra (um mini-gráfico por valor) | `region_name` |
| `<ROW_COUNT>` / `<COLUMN_COUNT>` | Grade de mini-gráficos | `2` / `3` |

## Cuidados

- **Rótulos de dados:** em small multiples cada mini-gráfico fica pequeno — desligar
  `labels.show` do visual costuma ficar melhor.
- **Legenda:** se a quebra já está na série, usar outra dimensão no small multiples
  (série e small multiples são wells independentes).
- ⚠️ **Validar no Power BI Desktop** após editar: o Desktop normaliza o JSON ao salvar.
  Se o Desktop reescrever a estrutura de forma diferente, capturar o JSON salvo e
  atualizar esta skill (roundtrip).
- **Small multiples também existem no `cardVisual`** (`style: 'Cards'`, um cartão por entidade): é
  a base do kanban descrito em [card-visual.md](card-visual.md).

## Validação

- O visual vira uma grade com um mini-gráfico por valor da coluna de quebra
- Cada mini-gráfico com subtítulo (nome do valor) em 10pt cinza negrito
- Eixos compartilhados; linhas de grade internas discretas

## Armadilhas conhecidas

- **O cabeçalho do small multiple não desliga.** `smallMultiplesHeader` não tem `show`, e
  `smallMultiplesLayout.headerPosition` só aceita `Top`/`Bottom`/`Left`/`Right` (outros valores
  quebram a validação). Quando o cabeçalho atrapalha, a saída usada foi pintá-lo da cor do fundo
  (`fontColor #FFFFFF`, `fontSize 8`) e mandá-lo para `Bottom` — é contorno, e fica registrado no
  visual para quem der manutenção não estranhar.

  Registro: 2026-08 · observado, sem reprodução
