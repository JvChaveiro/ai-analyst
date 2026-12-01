# Skill: Slicer Avançado como Botões (advancedSlicerVisual) no Power BI (PBIP)

Cria um `advancedSlicerVisual` estilizado como fileira de botões (seleção única), para os
2 usos documentados em `pbip-conventions.md`: botão de field parameter (`pbip-conventions.md` §10.A) e seletor de
grupo de cálculo (`pbip-conventions.md` §10.C). **Não é um slicer genérico** — pra lista/dropdown comum de
filtro, use o `slicer` nativo ([slicer.md](slicer.md)).

## Como reconhecer esse padrão num mockup

Fileira de botões retangulares (não uma lista, não um dropdown) com um estado "selecionado"
visualmente destacado — geralmente o rótulo é o próprio texto da opção (ex.: "Vendedor" /
"Gerente" / "Unidade"), sem ícone. Se o mockup mostra isso controlando **o campo** que
aparece em vários gráficos ao mesmo tempo, é field parameter (`pbip-conventions.md` §10.A); se controla **o
recorte** de uma medida (ex.: "Todos" / "Varejo" / "Atacado"), é grupo de cálculo
(`pbip-conventions.md` §10.C).

## Pré-requisitos

Esta skill só cobre o **visual**. A modelagem por trás (tabela de field parameter calculada,
ou tabela `calculationGroup` em TMDL) é responsabilidade de quem monta o modelo — ver
`pbip-conventions.md` §10.A (field parameter) e `pbip-conventions.md` §10.C (grupo de cálculo) para o passo a passo
completo, incluindo o `NoFilter` obrigatório em `visualInteractions` (`pbip-conventions.md` §12) pros visuais que o
botão não deve controlar.

## Tokens

| Token | Descrição |
|---|---|
| `<PARAMETER_TABLE>` | tabela do field parameter (ex.: `sup_axis_dimension`) ou tabela do grupo de cálculo |
| `<PARAMETER_COLUMN>` | coluna ligada ao slicer (`[Parameter]` ou a coluna de nome do grupo de cálculo) |
| `<ROW_COUNT>` / `<COLUMN_COUNT>` | grade de botões (`layout.rowCount`/`columnCount`) — ver conflito abaixo |
| `<VISUAL_ID>`, `<X>`, `<Y>`, `<Z>`, `<WIDTH>`, `<HEIGHT>` | posição |

## Templates

- `../templates/advanced-slicer/advanced-slicer-field-parameter.json` — botão de field parameter (`pbip-conventions.md` §10.A).
- `../templates/advanced-slicer/advanced-slicer-calc-group.json` — seletor de grupo de cálculo (`pbip-conventions.md` §10.C).

## Ordem de criação

1. Confirmar que a modelagem (field parameter ou grupo de cálculo) já existe — ver
   `pbip-conventions.md`.
2. Copiar o template certo, preencher `<PARAMETER_TABLE>`/`<PARAMETER_COLUMN>`.
3. Adicionar `NoFilter` em `visualInteractions` pra todo visual que este botão não deve
   controlar (`pbip-conventions.md` §12 de `pbip-conventions.md`) — **obrigatório**, senão o relatório quebra.
4. Testar numa cópia do template `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`.

## Grade de botões: conflito entre fontes

**Como declarar a grade:** `layout.rowCount`/`columnCount` (sufixo `L`), como no template. A
formatação vem do tema; só a grade se declara na instância. `shape.roundedCurve` não existe: o nome
é `roundEdge`. (Um plano antigo descrevia `layout.orientation` + `maxTiles` + `cellPadding`, sem prova
de render; não usar.)

Registro: 2026-12 · testado no Desktop (galeria de visuais: grades 3×1, 2×2 e 2×3)

## Duas roupagens para o seletor de field parameter

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- **`advancedSlicerVisual` em botões:** quando o toggle tem espaço próprio no bloco.
- **`slicer` compacto** ([slicer.md](slicer.md)): quando o toggle mora dentro de um bloco estreito,
  ao lado do título (ex.: 100×36). Leva `objects.header.show: false`, `objects.items.textSize: 11`,
  `objects.selection.strictSingleSelect: true`, `visualContainerObjects.visualTooltip.show: false` e
  `padding` 0 nos quatro lados. O botão (fundo branco, borda `#D1D1D1`) vem do tema.

Registro: 2026-08 · observado, sem reprodução

## Relacionado

- `pbip-conventions.md` §10.A, `pbip-conventions.md` §10.C, `pbip-conventions.md` §12.

## Armadilhas conhecidas

- **Objetos por estado precisam de `$id`.** No `advancedSlicerVisual`, o texto do botão é
  **`value`** (não `label`), e `outline`, `padding`, `value` e `shapeCustomRectangle` são por estado
  (`default`, `selection:selected`): propriedade declarada sem `$id` num objeto por estado pode não
  pegar em nada.
- **`topMargin`/`bottomMargin`/`leftMargin`/`rightMargin` não são o padding** do container
  (`top`/`bottom`/`left`/`right`, da definição `commonCards`, válida para todo visual): as duas
  famílias convivem. Estilo da casa no tema: texto 11 `#707070` centralizado, branco quando
  selecionado; contorno `#EBEBEB`; margens 0 com `paddingSelection: 'Custom'`;
  `tileShape: 'rectangle'`; `cellPadding 0`; fundo desligado.
- **Método que decide:** redefinir o visual para o padrão no Desktop e comparar com um gabarito
  formatado (diff dos dois `visual.json`); depois de subir ao tema, a cópia redefinida tem de ficar
  idêntica ao gabarito sem nada escrito à mão. Nem "está no tema" nem "está no schema" provam o que
  renderiza (ver `SKILL.md`, "Método do gabarito").

  Registro: 2026-08 · testado no Desktop
- **Seletor ligado a tabela desconectada exige `NoFilter`** nos demais visuais, ou o relatório
  quebra ao renderizar.
- **Tema Fluent 2: o botão selecionado aumenta o texto.** Ver [action-button.md](action-button.md).
