# Habilidade: Cartão (Card Visual) no Power BI (PBIP)

## Objetivo
Adicionar um cartão novo (`cardVisual`) a uma página já existente de um relatório PBIP, com ícone SVG, valor principal e — opcionalmente — um rótulo de referência abaixo do valor, seguindo o padrão de cartão do estilo da casa.

## Pré-requisitos
- Projeto PBIP com `default_theme` já aplicado
- Página de destino já existente em `Report/definition/pages/<PAGE_ID>/`
- Medida principal já presente no modelo semântico
- Ícone SVG já registrado em `Report/StaticResources/RegisteredResources/`
- Um ID hexadecimal de 20 caracteres gerado para `<VISUAL_NAME>`

## Variantes disponíveis

| Variante | Template | Quando usar |
|---|---|---|
| Sem rótulo de referência | `card-simple.json` | Cartão com apenas ícone + valor (ex.: "Total") |
| Com rótulo de referência | `card-with-reference.json` | Cartão com ícone + valor + texto de apoio abaixo (ex.: "Ativos", "Concluídos") |

## Anatomia do `cardVisual`

- **Medida** em `Data` (um cartão multi-valor tem várias projeções em `Data`).
- **Ícone** em `objects.image[0].properties.image.image{name, url, scaling}`, com
  `selector.id: 'default'`; o `url` é um `ResourcePackageItem` (`RegisteredResources`,
  `PackageType 1`, `ItemName`). No visual `image` a propriedade é outra (`sourceFile.image`) — ver
  [image.md](image.md).
- **Título** em `visualContainerObjects.title.text`.
- **Rótulo de referência:** `referenceLabel.value` = `Measure`, com
  `selector{data:[wildcard 0], metadata:<queryRef da medida principal>, id:'field-<uuid>', order:0}`;
  `referenceLabelDetail.showBlankAs` com `selector{metadata, id}` iguais. O Desktop aceita qualquer
  UUID v4 na primeira carga.

## Padrão visual do cartão

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**A formatação do cartão vem do tema** — os templates deste diretório trazem só **conteúdo**. Não
reescreva no `visual.json` o que a tabela abaixo marca como "do tema": além de ser redundante, a
duplicata é o que faz o cartão parar de acompanhar o tema quando ele evolui.

| Propriedade | Valor | De onde vem |
|---|---|---|
| Tamanho padrão | `267 × 98 px` | do visual (`position`) |
| Título do container | visível, `fontSize: 12`, centralizado | **do tema** (`title.show: true`) |
| Espaçamento vertical / acima da área do valor | `verticalSpacing: 6`, `spaceAbovePlotArea: 4` | **do tema** (só vale com `customizeSpacing: true`) |
| Rótulo automático da medida | oculto (`label.show: false`) | **do tema** |
| Valor principal | `fontSize: 20`, bold, cor `#707070` | **do tema** |
| Ícone SVG | `size: 20`, `padding: 4`, `imageAreaSize: 10`, `rectangleRoundedCurve: 0`, `position: Left`, `verticalAlignment: middle` | **do tema** (`image.show: true`) |
| Padding do container | `top/bottom: 12`, `left/right: 0` | **do tema** |
| Grade do cartão | `orientation: 2`, `cellPadding: 0`, `maxTiles: 6` | **do tema** (`layout`) |
| Rótulo de referência — valor | `fontSize: 11`, cor `#BDBDBD` | **do tema** (`referenceLabelValue`) |
| Rótulo de referência — detalhe | visível, `fontSize: 11`, fundo branco | **do tema** (`referenceLabelDetail`) |

**Fica no visual, porque é conteúdo:** o texto do título, o arquivo do ícone, a medida principal,
a medida do rótulo de referência e o `showBlankAs` de cada rótulo.

> Se o desenho do cartão mudar, mude o **tema** (e o `CHANGELOG.md` dele), não os templates.

## Tokens — comuns às duas variantes

| Token | Descrição | Exemplo |
|---|---|---|
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `d32f9d137562b9780a9f` |
| `<POSITION_X>` | Posição X na página | `0` |
| `<POSITION_Y>` | Posição Y na página | `0` |
| `<POSITION_Z>` | Ordem de camada (z-index) | `10000` |
| `<POSITION_WIDTH>` | Largura em pixels | `267` |
| `<POSITION_HEIGHT>` | Altura em pixels | `98` |
| `<TAB_ORDER>` | Ordem de tabulação | `0` |
| `<TITLE_TEXT>` | Texto do título do cartão | `'Total'` |
| `<MEASURE_ENTITY>` | Nome da tabela/entidade da medida principal | `measure` |
| `<MEASURE_PROPERTY>` | Nome da medida principal | `customer__countd` |
| `<MEASURE_QUERY_REF>` | Referência completa da medida (`Entidade.Medida`) | `measure.customer__countd` |
| `<ICON_ITEM_NAME>` | Nome do arquivo SVG em RegisteredResources (com sufixo numérico) | `icon-list009093049885220417.svg` |
| `<ICON_DISPLAY_NAME>` | Nome de exibição do ícone (sem sufixo) | `'icon-list.svg'` |

## Tokens — exclusivos de `card-with-reference.json`

| Token | Descrição | Exemplo |
|---|---|---|
| `<REF_ENTITY>` | Entidade da medida de referência | `measure` |
| `<REF_PROPERTY>` | Nome da medida de referência (geralmente % ou contagem secundária) | `customer__pct--eqActive` |
| `<REF_FIELD_ID>` | UUID do campo de referência (formato `field-xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`) | `field-4d375119-4e51-f67f-c662-b221fcd41132` |
| `<BLANK_AS_TEXT>` | Texto exibido quando o rótulo de referência é vazio | `'Itens'` |

> **`<REF_FIELD_ID>`:** Use um UUID v4 gerado aleatoriamente. O Power BI Desktop aceita qualquer UUID válido na primeira carga.

## Tokens — opcionais

| Token | Descrição | Exemplo |
|---|---|---|
| `<PARENT_GROUP_NAME>` | Nome do grupo pai (se o cartão pertence a um grupo) | `44047c4ad0461c14b029` |

> Se o cartão não pertencer a um grupo, remova a linha `"parentGroupName"` do JSON.

## Arquivos a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir.

## Validação

- O cartão aparece na página com ícone à esquerda e valor em destaque
- Título visível acima do valor — **sem** `title.show` escrito no visual (vem do tema)
- `card-with-reference.json`: texto de apoio em cinza claro (`#BDBDBD`) abaixo do valor, com
  **fundo branco** — se aparecer com fundo escuro, o relatório está num tema anterior ao do cartão
  (`referenceLabelDetail` sem fundo declarado)
- `card-simple.json`: nenhum texto abaixo do valor
- Sem borda, sem fundo — padrão do tema
- O `visual.json` resultante tem **só conteúdo**: `query`, o recurso do ícone, o texto do título e
  o `showBlankAs`. Qualquer propriedade de formatação ali é sinal de que algo foi copiado de um
  cartão antigo

## Multi-valor × um cartão por bloco

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Por padrão, KPIs relacionados vão num **único** `cardVisual` multi-valor (várias projeções em
`Data`). **Quando há ícone por bloco, um cartão por bloco:** num cartão multi-medida o ícone é
resolvido por `selector.metadata` e não acompanha o bloco de forma confiável. Ver o limite de
`maxTiles` abaixo para o multi-valor.

Registro: 2026-08 · observado, sem reprodução

## Armadilhas conhecidas

- **`layout.maxTiles` é quantas linhas o cartão desenha**, não decoração. Com mais projeções em
  `Data` do que `maxTiles`, a última **some** (aparece barra de rolagem interna). Reduzir padding ou
  mudar `smallMultiplesLayout.rowCount` não recupera: o limite é de contagem, não de altura. Regra:
  `maxTiles` ≥ número de projeções em `Data`.

  Registro: 2026-08 · observado, sem reprodução
- **`BLANK()` aparece como `--`** no `cardVisual`, por conta do próprio visual (o `tableEx` deixa a
  célula vazia). O tema usa `showBlankAs`; o `0` do cartão vem da exibição, não da medida.

  Registro: 2026-08 · observado, sem reprodução
- **Filtro de medida no nível do visual, num `cardVisual` sem agrupamento, é avaliado no contexto
  total** — o recorte não se aplica por linha. Para cartão que precisa de escopo, o escopo vai
  **dentro** da medida DAX.

  Registro: 2026-08 · observado, sem reprodução
- **Nomes e escopos que enganam.**
  - O ajuste da imagem é `image.fit` (não `imageFit`, que só existe em `fillCustom`); o enum é
    `Fit|Stretch|Fill|Normal`, e `Normal` é o que a interface chama de "Center". Por ser o default, o
    Desktop nunca o grava: declarar explicitamente. Não confundir com `scaling: 'Normal'` do recurso.
  - `referenceLabelDetail` com `$id: 'default'` no tema vale para **todo** rótulo de referência:
    deixar `show: false` no tema e ligar por rótulo no visual (a formatação continua no tema).
  - `spacing.verticalSpacing` só tem efeito com `customizeSpacing: true`.

  Registro: 2026-08 · observado, sem reprodução
- **Dois rótulos de referência não cabem num cartão pequeno (~267×98).** Padrão: **um** rótulo
  cujo valor é uma **medida DAX** que já monta os dois textos, com `textWrap: false` (a regra e o
  porquê estão em `${CLAUDE_PLUGIN_ROOT}/conventions/dax-conventions.md` §6.15). Se mesmo assim precisar de
  dois rótulos: duas entradas em `referenceLabel` com `order: 0/1`, cada uma com seu `field id`.
  `calloutSize: 100` não deixa área para o rótulo de referência; com rodapé, padding 12 em cima e
  embaixo.

  Registro: 2026-08 · observado, sem reprodução
- **Fundo escuro no detalhe do rótulo de referência** (ou outra formatação "errada") com o tema
  aplicado: ver primeiro se o relatório está num tema que cobre o cartão. No tema, cor vai literal
  (`#FFFFFF`), independente da ordem da paleta.

  Registro: 2026-08 · observado, sem reprodução
- **Kanban: um `cardVisual` por coluna, em small multiples.** Cada coluna é um `cardVisual` com
  small multiples em `style: 'Cards'` (um cartão por entidade), ícones SVG condicionais por medida,
  *overflow* vertical e tooltip de drill para uma página de tooltip. Cada coluna é filtrada no visual
  pela medida da etapa "não vazia"; etapa sem fonte entra como placeholder (coluna presente, medida
  em branco); uma faixa de KPIs fica no topo. A medida de etapa que faz a entidade "caminhar" só até
  a coluna mais avançada está em `${CLAUDE_PLUGIN_ROOT}/conventions/dax-conventions.md` §6; lembrar
  que filtro de medida em `cardVisual` sem agrupamento é avaliado no total, então o escopo vai
  dentro da medida. Ver [small-multiples.md](small-multiples.md).

  Registro: 2026-08 · observado, sem reprodução
- **Cartão de "última atualização".** Um `cardVisual` pequeno no topo da página, fora dos grupos, com
  `z` acima do fundo, lendo uma medida de texto (`MAXX` formatada com fuso) de uma tabela de
  controle de carga do cliente, sem filtro de cliente e sem relacionamento. Exige essa tabela de
  controle de carga.

  Registro: 2026-08 · observado, sem reprodução
