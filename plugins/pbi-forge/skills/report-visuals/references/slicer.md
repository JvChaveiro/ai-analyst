# Habilidade: Segmentação de Dados Nativa (slicer) no Power BI (PBIP)

## Objetivo
Adicionar uma segmentação de dados nativa (`slicer`) a uma página já existente de um relatório PBIP, nas variantes dropdown, lista ou entre-datas, sobre o `default_theme`. Para o slicer avançado estilizado como **botões** (`advancedSlicerVisual`), use o reference [advanced-slicer.md](advanced-slicer.md).

## Variantes disponíveis

| Variante | Template | Quando usar |
|---|---|---|
| Dropdown | `slicer-dropdown.json` | Padrão para dimensões de texto (o tema já assume `mode: Dropdown`) |
| Lista | `slicer-list.json` | Poucos valores, seleção visível o tempo todo (`mode: Basic`) |
| Entre datas | `slicer-between-dates.json` | Coluna de data com range (`mode: Between`, sem `sortDefinition`) |

## O que o tema cobre

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O bloco `slicer` do `default_theme` define: `mode: Dropdown` como padrão, `visualHeader` oculto, **título oculto + header visível** (`header.show: true`, 11pt `#707070`), itens 12pt `#242424` sobre branco, `padding` 4/4/4/12, sem "Selecionar tudo", slider oculto no modo data. O template só carrega o que é por-instância: campo, modo, texto do header e busca.

O padrão é **título oculto + header visível** com o texto do rótulo (`objects.header.text`).

### Dropdown: o objeto `dropdown` da geração Fluent 2

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Sintoma: slicers de relatórios diferentes com borda e barra de destaque diferentes. Causa: o objeto
`slicer > dropdown` (`accentBarShow`, `borderRadius`, `borderColor`, e ainda `accentBarColor`,
`accentBarPosition`, `accentBarTransparency`, `accentBarWidth`, `iconColor`, `iconSize`,
`iconTransparency`, `borderIndividualCorners` e os quatro cantos) **só existe a partir da base theme
`Fluent2-CY26SU08`**, que liga `accentBarShow: true` e `borderRadius: 4`; o default herdado muda com
a geração da base theme. Quem herda de uma base anterior não recebe esses defaults. Correção:
declarar no tema. Valores do estilo da casa: `accentBarShow: false`, `borderRadius: 8`,
`borderColor: #BDBDBD`, sem barra de destaque. Observações:
- `accentBarShow` funciona sem estar declarado em nenhum dos dois schemas nesse caminho (só a base
  theme da Microsoft o define): **não remover** a propriedade por "não estar no schema".
- Não confundir com o **objeto** `accentBar` do `bookmarkNavigator`/`advancedSlicerVisual`.

Registro: 2026-09 · testado no Desktop

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Tabela do campo | `dim_product` |
| `<FIELD_PROPERTY>` | Coluna segmentada (dropdown/lista) | `product_name` |
| `<DATE_PROPERTY>` | Coluna de data (entre-datas) | `order_date` |
| `<HEADER_TEXT>` | Rótulo exibido no header do slicer | `Produto` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `19a33508ffff69e7b70b` |
| `<VISUAL_X>` / `<VISUAL_Y>` | Posição na página | `16` / `174` |
| `<VISUAL_HEIGHT>` / `<VISUAL_WIDTH>` | Tamanho em pixels | `78` / `264` |

## Cuidados

- **Interações (`visualInteractions`):** um slicer que deve filtrar **apenas um** visual
  precisa de `NoFilter` para todos os outros visuais de dados da página — ver seção 12
  do `pbip-conventions.md`. Sem isso ele filtra todos os visuais relacionados.
- **Faixas compactas:** o slicer reserva espaço para um *título* que não usamos (usamos o
  *header*), por isso o padding do tema é 4/4/4/12. Em faixas apertadas (ex.: 2 linhas de slicers),
  ajustar o `padding` por instância para centralizar verticalmente — ver seção 13 do
  `pbip-conventions.md`.
- **Seleção única:** para slicer de grupo de cálculo ou field parameter, ligar
  `selection.strictSingleSelect` por instância (o tema deixa múltipla seleção).
- **Barra de pesquisa:** `general.selfFilterEnabled` é **obrigatoriamente por instância**. Declarado no
  tema (`slicer["*"].general` ou no pseudo-objeto `slicer["*"]["*"]`) ele é ignorado, apesar de
  existir no schema; `mode: "Dropdown"` e `responsive: false` no mesmo pseudo-objeto funcionam.

  Registro: 2026-10 · testado no Desktop
- **Sincronizar entre páginas:** `syncGroup` mora **dentro de `visual`** (irmão de
  `drillFilterOtherVisuals`), com `groupName`, `fieldChanges` e `filterChanges`. Na raiz do
  `visual.json` o `validate` aceita e o Desktop rejeita a abertura.
  - O `groupName` é **rótulo livre**: sincronizam os slicers que têm **exatamente** o mesmo nome.
    Um slicer sozinho no grupo tem `syncGroup` preenchido e não sincroniza com nada — conferir
    quantas páginas compartilham o nome, não só se o campo existe. Um validador que conta "syncGroup
    preenchido = sincronizado" está errado.
  - `filterChanges: true` sincroniza a seleção; `fieldChanges: true` sincroniza troca do campo do
    slicer. O padrão é os dois `true`.
  - `syncGroup` só existe em slicer e não cruza relatórios.
  - Nomear o grupo pelo **papel** do filtro (ex.: `seller_scope`), não pela coluna: o mesmo nome
    de coluna designa origens diferentes em relatórios diferentes.

  Registro: 2026-10 · documentação Microsoft
  ([schema `visualConfiguration` 2.2.0 do PBIR](https://github.com/microsoft/json-schemas/blob/main/fabric/item/report/definition/visualConfiguration/2.2.0/schema-embedded.json) e
  [Sync separate slicers](https://learn.microsoft.com/power-bi/visuals/power-bi-visualization-slicers#sync-separate-slicers));
  a rejeição na raiz do arquivo é observação sem reprodução.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar.

## Validação

- Dropdown: fecha/abre com os valores; busca habilitada (`selfFilterEnabled`)
- Lista: valores visíveis com checkbox, sem "Selecionar tudo"
- Entre datas: dois campos de data + slider oculto (padrão do tema)
- Header com o rótulo definido, 11pt cinza — sem título duplicado em cima

## Armadilhas conhecidas

- **Pré-seleção, filtro oculto que esvazia a lista:** texto completo em
  `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md` §24.A. Cada slicer e cada bookmark guardam
  a própria seleção; um filtro de visual oculto e travado decide o que a lista mostra.
- **Altura mínima do dropdown: 76 px** (cabeçalho 28 + seletor 32 + padding 8/8). Abaixo disso o
  cabeçalho é cortado e o `validate` acusa `PBIR_SLICER_HEIGHT_BELOW_FLOOR`. Slicer **sem header**
  tem piso de 48 px. Quando o protótipo dá menos que o piso, a saída provisória é o slicer
  transbordar o bloco por baixo, coberto pelo grupo de `z` maior, até o design ser corrigido.

  Registro: 2026-08 · testado no Desktop
- **Slicer com dois campos (hierárquico) dá `PBIR_ROLE_MAX_EXCEEDED` no `validate`** ("Role
  "Values" has 2 projections but max is 1"). É falso positivo: o Desktop grava e renderiza o slicer
  com dois campos em `Values` (ex.: Nome → E-mail), o segundo nível descrito em
  `visual.expansionStates`. No uso diferencial, conte um diagnóstico por slicer desse tipo como
  esperado — não tire o segundo campo para limpar o `validate`. Quando a dimensão não tem o nível
  pai, derivá-lo no Power Query (ex.: texto antes de " - ") monta a cascata, mas é paliativo: a
  hierarquia certa vem da origem.

  Registro: 2026-10 · testado no Desktop
- **Estado salvo dentro do slicer** (busca preenchida, hierarquia aberta): ver
  `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md` §24.B.
- **Slicer que só lista opções com dado** (filtro de visual oculto com `factRows__countrows`): ver
  `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md` §24.C e `dax-conventions.md` §6.14.
- **Tirar um valor da lista sem filtrar a página** (`campo not in {valor}` oculto e travado): ver
  `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md` §24.D; combinar com *help tooltip*
  ([help-tooltip.md](help-tooltip.md)).
- **Limitações do slicer nativo frente ao design.** Não dá para igualar: o texto "Todos" da seleção
  total não é configurável (o design pedia "Todas" em campos femininos) e a cor da borda do campo do
  slicer não é configurável (o Desktop desenha um cinza fixo). Registrar como desvio aceito em vez de
  gastar tempo; conferir em versões novas do Desktop.

  Registro: 2026-10 · observado, sem reprodução
