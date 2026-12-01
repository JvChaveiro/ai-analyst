# Convenções do tema Power BI

> Caminhos relativos à raiz do plugin `pbi-forge` (no repositório, `plugins/pbi-forge/`).
> **Editar sempre a fonte no repositório**, nunca a cópia em cache do plugin
> (`~/.claude/plugins/cache/...`); a tag `<tema>-vX.Y.Z` é criada no repositório.

## Arquivo de tema

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- O arquivo ativo de cada tema nomeado tem nome fixo: `themes/default_theme.json`. Nunca criar cópias
  com sufixo de versão na pasta; o controle de versão é do git (tags e CHANGELOG), não do nome de arquivo.
- Temas nomeados convivem em `themes/` (hoje `default_theme`; depois, por exemplo, `dark_theme` e
  `sober_theme`), cada um com semver próprio, seção própria no `themes/CHANGELOG.md` e tag
  `<tema>-vX.Y.Z`.
- **Tema de cliente** não entra no versionamento: gera-se com `themes/derive_theme.py` dentro de
  `clients/<nome>/` (ver "Tema de cliente").
- **Fonte:** o `default_theme` usa DIN (`wf_standard-font`). Trocar a família é escolha de identidade
  visual, não correção; o que cada bloco herda de `textClasses` está em "Fonte: o que herda de
  `textClasses` e o que não herda".

Registro: 2026-08 · observado, sem reprodução

### Encoding: UTF-8 sem BOM, sempre

- Sintoma: o `.pbip` não abre, com o erro *"Only text with UTF8 encoding without BOM is supported"*.
- Causa: tema (ou qualquer arquivo de `StaticResources`) gravado com BOM. A importação manual pela
  interface (Exibição → Temas) aceita o BOM, o que mascara o problema até alguém copiar o tema para
  dentro de um projeto.
- Correção: gravar sem BOM. O `Out-File -Encoding utf8` do PowerShell 5.1 **adiciona** BOM; usar
  Python (`utf-8`). O arquivo de schema da Microsoft também vem com BOM e deve ser gravado sem.

Registro: 2026-08 · testado no Desktop

### A referência `$schema`

- Deve apontar para a URL raw do GitHub da Microsoft da versão do schema que está na pasta
  (`reportThemeSchema-2.156.json`).

### A cópia registrada no relatório nunca é igual ao arquivo do repositório

- Regra: para saber *"este relatório está na versão X do tema?"*, comparar **`visualStyles`**, nunca o
  arquivo inteiro nem um hash.
- Porquê: ao registrar o tema, o Desktop **expande o `dataColors`** (um relatório chegou a ~700 cores
  contra 32 no arquivo). As 32 primeiras são idênticas e o efeito é inofensivo, mas o arquivo difere.

Registro: 2026-08 · observado, sem reprodução

### Anatomia do arquivo

- Chaves de raiz, nesta ordem: `$schema`, `name`, cores estruturais, `dataColors`, `textClasses`,
  `visualStyles`.
- Cores estruturais e seus papéis:
  - `firstLevelElements`: texto principal, valores de tabela e KPIs;
  - `secondLevelElements`: rótulos de eixo, legendas, cabeçalhos;
  - `thirdLevelElements`: gridlines, grade de tabela e matriz, arco do gauge;
  - `fourthLevelElements`: legenda esmaecida, rótulo de categoria do cartão, barra do multi-row;
  - `background`: fundo de rótulos, dropdowns e botões;
  - `secondaryBackground`: contorno de grade e separador de tooltip;
  - `tableAccent`: barra de acento de tabela.
- `textClasses`: `callout`, `title`, `header`, `label`.
- `visualStyles` tem 35 tipos (o `*` global, `page`, navegação, gráficos, cartões, mapas, controles,
  decoração e tabelas). Cada tipo usa o estado `*`; objetos são arrays de entradas; padding é declarado
  como 4 entradas separadas (`[{bottom},{left},{right},{top}]`).
- Para um tema neutro (ou de cliente), mantêm-se os papéis e trocam-se os valores.

Registro: 2026-08 · observado, sem reprodução

## Edição do JSON

### Ordem dos blocos de `visualStyles`

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- Seguir a ordem real de `default_theme.json`: `*` (wildcard global) → `page` → **navegação**
  (`pageNavigator`, `bookmarkNavigator`) → **gráficos** → **cartões** (`card`, `cardVisual`,
  `multiRowCard`) → **mapas** (`azureMap`, `map`) → **controles** (`actionButton`,
  `advancedSlicerVisual`, `slicer`, `listSlicer`) → **decoração** (`image`, `textbox`, `shape`) →
  **tabelas** (`tableEx`, `pivotTable`).
- Tipo novo entra na posição do grupo, não no fim do arquivo.
- Na dúvida, o arquivo vence qualquer texto que descreva a ordem.

Registro: 2026-08 · observado, sem reprodução

### Comentário não existe em JSON

- Decisões e justificativas vão para o `themes/CHANGELOG.md`.

Registro: 2026-06 · observado, sem reprodução

### O wildcard `*` falha para o lado silencioso

- Regra: o padrão do wildcard falha para o lado silencioso; o que é defeito visível pode ficar ligado.
- Porquê: tipo que o tema não declara herda o wildcard. Antes de decidir o valor de uma propriedade
  nele, pergunte de que lado ela deve falhar.
- Exemplo: `visualHeader.showTooltipButton: false` no global e `true` explícito nos visuais de dado.
  Com o padrão invertido, ~1.240 visuais decorativos herdavam o "?" ligado. Já `title.show: true` fica
  no global de propósito: gráfico sem título é defeito visível e corrigível na hora, e virar exigiria
  `true` em milhares de visuais. A assimetria é escolhida.

Registro: 2026-08 · testado no Desktop

### Pseudo-objeto `*` dentro do tipo

- Além do wildcard global `visualStyles["*"]["*"]`, cada tipo aceita uma chave de objeto `"*"` que
  aplica propriedades a todos os objetos daquele tipo.
- Uso: gridline (`gridlineShow/Style/Color` em todos os eixos) e o modo do slicer (`mode: 'Dropdown'`,
  `responsive: false`; slicers nascem dropdown sem declarar `mode`).

Registro: 2026-08 · testado no Desktop

### Centralizar no wildcard o que é igual

- Propriedades repetidas em todos os tipos (`responsive: false`, `keepLayerOrder: true`, fontes) vão
  para `*.*.general` ou `textClasses`, e as cópias por tipo saem.
- Validar no Desktop que todos os tipos herdam e que os não cartesianos não sofrem efeito colateral
  (o `responsive` próprio do slicer ficou intocado). O tema encolhe e a divergência some.

Registro: 2026-06 · testado no Desktop

### Fonte: o que herda de `textClasses` e o que não herda

- Regra: centralizar a fonte em `textClasses` (title, header, label, callout) e remover `fontFamily`
  por objeto funciona para eixos, títulos de eixo, rótulos de dado, legenda, tooltip, subtítulo,
  `visualHeaderTooltip` e `azureMap.categoryLabels`.
- Exceção: **não herda** e precisa de `fontFamily` explícito o `cardVisual.value`. Sem ele o número
  renderiza em Segoe UI. O `card` legado depende de `textClasses.callout.fontFace`.
- A fonte "DIN" do painel do Power BI é gravada como `wf_standard-font, helvetica, arial, sans-serif`
  (fonte embutida, sem licença extra). O tema também declara fonte explícita em
  `referenceLabelValue.valueFontFamily`, `advancedSlicerVisual.value` e `seriesLabels.seriesFontFamily`;
  a herança nesses não foi testada.
- Método: um probe "passou" pode ser desmentido lado a lado. Comparar visuais vizinhos antes de dar a
  centralização por validada (a remoção do `fontFamily` do `cardVisual.value` foi dada como validada e
  depois revertida).

Registro: 2026-08 · testado no Desktop

### Declarar os tipos de controle e decoração

- Regra: dar a `image`, `textbox`, `shape`, `bookmarkNavigator`, `listSlicer` e `advancedSlicerVisual`
  `visualHeader.show: false`, `title.show: false` e `visualTooltip.show: false` (não têm dado para
  tooltip), com padding próprio (0 em `image`, `textbox`, `shape`, `actionButton`,
  `bookmarkNavigator` e `advancedSlicerVisual`). `pageNavigator` e `map` também precisam de
  `title.show: false`.
- Porquê: sem bloco próprio esses tipos nascem com cabeçalho, "?" e título vindos do wildcard. O
  padding 16 do wildcard só faz sentido para gráfico; `pageNavigator` e `map` exibiriam o nome de
  registro como título.

Registro: 2026-08 · testado no Desktop

### Sintoma de lacuna do tema: a mesma propriedade escrita por instância

- Regra: a mesma correção repetida dentro de um relatório (ex.: `selfFilterEnabled: true` em 16
  slicers; `visualHeader.show: false` feito à mão num tipo) é sintoma de que o tema não declara
  aquela formatação para o tipo. Correção: declarar em `visualStyles.<tipo>` do tema.
- Porquê: a repetição é o tema faltando, e cada instância nova nasce sem a correção.

Registro: 2026-08 · observado, sem reprodução

### Objetos por estado exigem `$id`

- Sintoma: propriedade declarada num objeto por estado que não pega em nada, sem aviso do schema.
- Causa: faltou o `$id` do estado.
- Correção: declarar o `$id`. Estados em uso: `default`, `hover`, `press`, `selected`, `disabled`
  (`pageNavigator`) e `selection:selected` (`advancedSlicerVisual`). No `cardVisual` quase todos os
  objetos usam `$id: 'default'`. Quem decide é o render: comparar o visual resetado com o gabarito.

Registro: 2026-08 · testado no Desktop

### Literal × `ThemeDataColor` no tema

- Regra: no tema, preferir o hex literal quando a intenção é uma cor fixa (ex.: `#FFFFFF`); não
  depende da ordem da paleta.
- Porquê: o Desktop grava cores escolhidas da paleta como `ThemeDataColor` (`ColorId` = índice em
  `dataColors` + 2). Em visual isso é desejável; no tema, trocar a paleta mudaria a cor fixa.

Registro: 2026-08 · testado no Desktop

### Propriedades espúrias e controles sumidos

- `totals` em `clusteredBarChart` e `clusteredColumnChart` é ignorado (clusterizado não tem total
  empilhado).
- `labels.horizontalAlignment` nos combos e `card.labels.fontColor` não existem em nenhum nível do
  schema.
- `advancedSlicerVisual.label` era bloco inerte (o texto é `value`).
- `pieChart.slices.innerRadiusRatio` não tem mais controle na interface.

Registro: 2026-08 · observado, sem reprodução

### Fundo do tooltip de ajuda

- Sintoma: o "?" abre um tooltip com fundo escuro.
- Causa: `visualHeaderTooltip` sem `background` cai no padrão escuro do Power BI (o irmão
  `visualTooltip` tinha branco).
- Correção: declarar `visualHeaderTooltip.background` no wildcard.

Registro: 2026-08 · testado no Desktop

### Comportamentos de default que valem declarar

- `page.displayArea.verticalAlignment: 'Top'`; `page.background` e `outspace` com cor e
  `transparency 0`.
- `*.general.keepLayerOrder: true` (ordem de camadas fixa) e `responsive: false`.
- `spacing.customizeSpacing: true`: sem ele os espaçamentos são ignorados.
- `legend.showTitle: false`, `subTitle.show: false`, `divider.show: false`.
- Tooltip com fundo branco e `bold: false`.

Registro: 2026-08 · testado no Desktop

### Propriedade no schema que o tema não aplica: `selfFilterEnabled`

- Sintoma: declarar a barra de pesquisa do slicer no tema não produz nada.
- Causa: o Power BI **ignora** `selfFilterEnabled` vindo do tema, apesar de a propriedade existir no
  schema. Testado em `slicer["*"].general.selfFilterEnabled` e no pseudo-objeto `slicer["*"]["*"]`; a
  rota chega ao grupo (`mode` e `responsive` declarados ali funcionam).
- Correção: ligar a barra de pesquisa por instância, no `visual.json`. Ver `pbip-conventions.md`.

Registro: 2026-08 · testado no Desktop

## Paridade com templates e propagação

### Paridade tema × templates

- Regra: auditar, tipo a tipo, se o template sobrescreve o que o tema define. Alinhar o tema à
  realidade em produção e só então limpar o template. Testar com visuais temporários num relatório de
  exemplo.
- Sintoma recorrente: o template sobrescreve por instância e os valores do tema **nunca renderizam**
  (ex.: `innerRadiusRatio` 70 no template × 75 no tema; `tilingMethod` `binary` × `stableSquarified`;
  valor de cartão 18 × 20).

Registro: 2026-08 · observado, sem reprodução

### Decidir padrão por inventário dos relatórios

- Regra: antes de mudar um default do tema, contar o `visualType` e os valores praticados em todos os
  relatórios. Valor dominante vira padrão; sem valor dominante, não é padrão da casa.
- Porquê: instâncias que não declaram foram desenhadas com o default antigo, e mudar o default altera a
  aparência delas na reimportação. Isso exige decisão explícita, não inferência. Exemplo: padding 0
  escrito à mão em mais da metade das imagens, e a maioria das instâncias sem declarar.

Registro: 2026-08 · observado, sem reprodução

### Propagação de tema é manual e muda render

- O tema é copiado para dentro de cada relatório (`RegisteredResources`); nada muda sozinho.
- Reimportar uma versão nova pode mudar o padding de formas e caixas de texto: conferir os visuais
  decorativos.
- Relatório em tema antigo renderiza diferente (ex.: detalhe do cartão com fundo escuro antes de o
  tema declarar o fundo do detalhe; miolo da rosca menor antes de o tema declarar
  `donutChart.value`). A versão do tema é diagnóstico.

Registro: 2026-08 · testado no Desktop

### Registro do tema no PBIP

- `report.json.themeCollection` tem `baseTheme` (`name`, ex.: `CY26SU05`; `type: SharedResources`,
  arquivo em `StaticResources/SharedResources/BaseThemes/`) e `customTheme` (`name` = nome do arquivo;
  `type: RegisteredResources`), cada um com `reportVersionAtImport {visual, report, page}`.
- `resourcePackages` lista os itens (`type: BaseTheme`, `CustomTheme`, `Image`).
- A geração da base theme (CYxxSUxx, `Fluent2-…`) muda os defaults herdados; ver o precedente do
  `slicer > dropdown`, abaixo.

Registro: 2026-08 · observado, sem reprodução

## CHANGELOG

- Toda alteração em um tema vai no `themes/CHANGELOG.md` antes do commit, na seção da versão em
  preparo do tema alterado.
- Campos: `### Adicionado`, `### Alterado`, `### Corrigido`, `### Removido`, `### Atualizado`
  (este último, para o schema).
- Quando valer, registrar também o que deliberadamente **não** entrou e por quê.

## Versionamento

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Semver por tema, com os três dígitos em uso:

| Dígito | Incrementa quando |
|---|---|
| `MAJOR` | **Troca de identidade visual**: outro tema, não outra versão deste. Fica em `1` enquanto a identidade vigora. |
| `MINOR` | Lote aditivo, ou que **muda comportamento** nos relatórios que já usam o tema. |
| `PATCH` | Correção pontual, sem efeito além do defeito corrigido. |

- Ao lançar versão, criar a tag git `<tema>-vX.Y.Z` (ex.: `default_theme-v1.0.0`).
- Bump é barato: não juntar lotes sem relação só para economizar versão.
- O campo `name` do JSON é o nome do tema (`default_theme`), **sem** versão. A versão vive no
  CHANGELOG e na tag; depois da importação ela não aparece mais no Power BI, então a conferência de
  *"em que versão está este relatório?"* é pela comparação de `visualStyles` (ver acima).
- Mudança de `name`, seção do CHANGELOG e tag acontecem no mesmo commit.

Registro: 2026-08 · observado, sem reprodução

### Tema de cliente

- Cliente com identidade própria **não** ganha tema nomeado no repositório. Gera-se o tema com
  `themes/derive_theme.py --base themes/default_theme.json --tokens <tokens>.json --out
  clients/<nome>/<tema>.json`, partindo de `themes/theme-tokens.example.json`. A pasta `clients/` é
  ignorada pelo git.
- Os tokens são `{"name": ..., "colors": {"#RRGGBB": "#RRGGBB"}, "dataColors"?: [...]}`; só strings que
  são exatamente uma cor hex são trocadas, sem diferenciar maiúsculas.
- O exemplo traz 5 entradas de `colors`:
  - `#242424`: texto principal;
  - `#707070`: texto secundário (rótulos, legendas);
  - `#BDBDBD`: apoio, eixo de valor, rótulo de referência;
  - `#D1D1D1`: contorno;
  - `#25891C`: acento de tabela (`tableAccent`).
- **Cliente com identidade antiga** (que não migra para o tema atual): o baseline é importado fiel ao
  arquivo de origem, alterando só o `name`; recebe só correções pequenas, com linhagem, CHANGELOG e tag
  próprios, fora do tema nomeado do repositório. Correções típicas: desligar `background.show` dos
  gráficos para herdar o fundo da página; remover cor duplicada da paleta.

Registro: 2026-08 · observado, sem reprodução

## Schema

- O arquivo `reportThemeSchema-*.json` nunca deve ser editado.
- Ao atualizar o schema, substituir o arquivo inteiro pelo novo e atualizar a referência `$schema` no
  JSON do tema. Gravar sem BOM.
- Registrar a atualização no CHANGELOG como `### Atualizado`.
- Schema local velho torna a auditoria estática inconclusiva: com o schema 2.152,
  `spacing.spaceAbovePlotArea` do cartão "não existia" e quase foi removido; funcionava, e na 2.156
  existe. Manter **um** schema local, o mais novo do repositório da Microsoft. Ele serve de referência
  de propriedades por visual (`definitions.visual-<tipo>`).

Registro: 2026-08 · testado no Desktop

### O schema publicado atrasa; o Desktop embarca o dele

O `reportThemeSchema-*.json` do repositório da Microsoft sai **depois** do recurso. Quando o Desktop
já escreve uma propriedade que o schema publicado não conhece, ou conhece com outro nome, **quem decide
é o Desktop**: é ele que renderiza.

O Desktop embarca o próprio schema de tema, e ele é legível:

```
C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\scripts\
    desktop.reportThemeSchema.json.min.js
```

É um chunk webpack com um `JSON.parse('…')` dentro; dá para extrair rodando o arquivo no node com
`globalThis.webpackChunkdesktop` substituído por um objeto com `push` capturado, e chamando o único
módulo exportado. O `description` do JSON traz a versão interna (em 08/2026, `5.76`).

**Precedente: o `donutChart.value` do miolo da rosca.** O 2.156 declara
`valueFontSize`/`valueBold`/`valueDisplayUnits`; o Desktop declara `fontSize`/`bold`/
`labelDisplayUnits`, e é isso que ele grava no `visual.json`. Fora desse objeto, os dois schemas são
idênticos (mesmas 70 `definitions`), o que **prova** que é renomeação recente e não divergência de
rota. O tema seguiu o Desktop.

Registro: 2026-08 · testado no Desktop

### Só o render é autoridade

- Regra: não remover propriedade "por não estar no schema" sem testar o render. O critério final é
  Desktop + render, nunca um schema sozinho.
- Caso mais forte: `slicer > dropdown > accentBarShow` não existe no schema publicado nem no do
  Desktop (ambos o têm só em `textSlicer`), mas a base theme Fluent 2 da Microsoft o usa e o Desktop
  obedece. Do outro lado, a regra "se não está no schema, não existe" removeu com razão
  `labels.horizontalAlignment` dos combos e `card.labels.fontColor`.

Registro: 2026-09 · testado no Desktop

### Precedente: `slicer > dropdown`, o objeto novo do Fluent 2

Levantado a partir de slicers formatados no Desktop (build `2.157.1354.0`), que gravaram
`accentBarShow`, `borderRadius` e `borderColor` dentro de um objeto **`dropdown`** do `slicer` nativo.

| Onde | `slicer > dropdown` existe? | `borderRadius`? | `accentBarShow`? |
|---|---|---|---|
| `reportThemeSchema-2.156` (publicado) | **não** | não | só em `textSlicer` (`*` e `inputTextBox`) |
| Schema do Desktop (`5.76`) | **sim** | sim (`integer`, "Rounded corners") | só em `textSlicer`, **não** em `dropdown` |
| Base theme `Fluent2-CY26SU08` (Microsoft) | **sim** | `4` | **`true`** |

1. **O objeto `dropdown` é novo e só existe na geração Fluent 2.** Das base themes conhecidas, só a
   primeira com o prefixo `Fluent2-` (`Fluent2-CY26SU08`, `name` interno *"Fluent 2 (Preview)"*) traz
   `slicer > * > dropdown`. As anteriores, até a `CY26SU07`, não têm o objeto: quem herda de base
   theme antiga não recebe esses defaults.
2. **`accentBarShow` funciona sem estar declarado nem no schema do Desktop.** A base theme da
   Microsoft o define em `slicer > * > dropdown` e o Desktop obedece, mas nenhum dos dois schemas
   declara a propriedade nesse caminho. Aqui nem o schema embarcado é autoridade, só o render.
3. **A superfície do `dropdown` é maior que os três nomes que apareceram.** O schema do Desktop
   declara também `accentBarColor`, `accentBarPosition` (`Left`/`Right`/`Bottom`/`Top`),
   `accentBarTransparency`, `accentBarWidth`, `iconColor`, `iconSize`, `iconTransparency` e cantos
   individuais (`borderIndividualCorners` + `borderTopLeftCorner`/`borderTopRightCorner`/
   `borderBottomLeftCorner`/`borderBottomRightCorner`).

**Não confundir com o `accentBar` antigo**: um **objeto** `accentBar` em `bookmarkNavigator` e
`advancedSlicerVisual`. O novo é a **propriedade** `accentBarShow` **dentro do objeto `dropdown`** do
`slicer` nativo.

**Efeito para o tema:** sem `dropdown` no bloco `slicer`, a borda e a barra de destaque do slicer
dropdown ficam no que a base theme do relatório mandar, e isso muda conforme a geração. Absorver no
tema significa declarar `slicer > * > dropdown` explicitamente. Valores observados em slicers
formatados à mão: `accentBarShow: false`, `borderRadius: 8`, `borderColor` cinza de apoio.

Registro: 2026-09 · testado no Desktop

### A validação de `visualStyles` não tem dentes

- Regra: *"validou contra o schema"* **não é evidência** de que o nome está certo. Evidência é (1) o
  schema do **Desktop** declarar a propriedade e (2) o render confirmar.
- Porquê: um **objeto** inventado dentro de `donutChart` e uma **propriedade** inventada dentro de
  `donutChart.value` passam com **0 erros** contra os dois schemas (o 2.156 e o do Desktop). Os nós de
  `visualStyles` não fecham `additionalProperties`.
- E schema declarar também não garante que o tema seja obedecido: o `selfFilterEnabled` do slicer
  existe no schema e é ignorado quando vem do tema.

Registro: 2026-08 · testado no Desktop
