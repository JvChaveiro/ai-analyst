# Convenções de estrutura PBIP / PBIR

Referência de consulta sobre **como os arquivos de um relatório Power BI (formato PBIP,
com o relatório no formato PBIR) são por dentro**. Vale para qualquer relatório e
serve tanto para **ler/auditar** quanto para **editar** com segurança.

> Este arquivo é uma **referência citável** — as skills `pbi-forge:report-*` apontam para
> ele e o `audit_conventions.py` cita suas seções. A edição real dos relatórios de cliente
> acontece em `clients/<nome>/`.

Seções marcadas com `> **Estilo da casa**` são convenção, não fato da ferramenta: quando o
cliente tiver convenção própria registrada, a dele prevalece (ver
[`house-style.md`](house-style.md)). Seção sem o selo é fato do Power BI e não tem exceção por
cliente.

Não cobre:
- **Tema** (cores, fontes, estilos dos visuais) → ver [`theme-conventions.md`](theme-conventions.md).
- **Classificação dos tipos de visual para documentação** → ver
  [`visual-types.md`](../skills/report-docs/references/visual-types.md).
- **Armadilhas de um tipo de visual** (cartão, tabela, rosca, mapa…) → ver as referências da skill
  `pbi-forge:report-visuals`.

---

## 1. Mapa dos arquivos de um relatório

```
<nome>.Report/
├── definition/
│   ├── report.json                 ← tema usado + lista de recursos registrados
│   ├── pages/
│   │   ├── pages.json              ← ordem das páginas + página ativa
│   │   └── <idDaPagina>/
│   │       ├── page.json           ← nome exibido, tamanho, opção de exibição, fundo
│   │       └── visuals/
│   │           └── <idDoVisual>/visual.json   ← um arquivo por visual (e por grupo)
└── StaticResources/
    └── RegisteredResources/        ← SVGs de fundo, imagens e o tema custom
```

- O `<idDaPagina>` e o `<idDoVisual>` são códigos (hex de 20 caracteres); **não** são o
  nome que aparece na tela. O nome amigável fica em campos internos (ver abaixo).
- Cada **grupo de visuais** também é um `visual.json` (ver seção 5).

---

## 2. `pages.json`

- `pageOrder`: lista dos ids das páginas, na ordem em que aparecem.
- `activePageName`: id da página que abre por padrão.
- Renomear ou reordenar páginas mexe aqui (ordem) e/ou no `page.json` (nome exibido).

---

## 3. `page.json` (uma página)

Campos principais:

| Campo | O que é |
|---|---|
| `name` | id da página (código; não mexer). |
| `displayName` | nome que o cliente vê (ex.: `"Visão Geral"`). Renomear página = mudar aqui. |
| `width` / `height` | tamanho da página em pixels. |
| `displayOption` | `"FitToWidth"` (ajusta à largura, rola na vertical) ou `"FitToPage"` (cabe inteira). |
| `objects.background` | o fundo da página (ver seção 6). |

- **Tamanho da página = tamanho do desenho (SVG) de fundo**, quando a página usa um. Se o fundo tem
  `viewBox="0 0 1366 1774"`, a página deve ter `width: 1366` e `height: 1774`.

---

## 4. Posição e tamanho dos visuais (regra de ouro)

Todo visual tem um bloco `position`:

```json
"position": { "x": 24, "y": 202, "z": 1000, "width": 1318, "height": 300, "tabOrder": 0 }
```

- `x` / `y` = canto **superior-esquerdo** do visual, em pixels.
- `width` / `height` = tamanho do visual, em pixels.
- `z` = ordem de empilhamento (maior fica na frente).
- `tabOrder` = ordem de navegação por teclado.

### Posição dentro de um grupo
- Se o visual pertence a um grupo (campo `parentGroupName`), seu `x`/`y` é **relativo à
  origem do grupo**, não à página.
- Posição absoluta na página = some os `x`/`y` do visual com os do grupo (e dos grupos
  acima dele, se houver grupos aninhados), até chegar na página.

### Ponte com o desenho (SVG) — de onde tirar x/y/tamanho

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Layout por SVG de fundo com blocos brancos é uma **técnica opcional**, não um padrão obrigatório:
só se aplica quando o cliente entrega um design (Figma ou equivalente) exportado como SVG. Sem
design, a posição vem do briefing e a seção 6 continua valendo para registrar qualquer imagem de
fundo.

- O `viewBox="0 0 LARG ALT"` do SVG de fundo = tamanho da página.
- Cada **retângulo branco** (`<rect ... fill="white">`) do SVG é um **bloco** (o fundo branco
  de um visual): os atributos `x`, `y`, `width`, `height` desse retângulo são exatamente onde
  encaixar o visual. Obs.: "painel" fica reservado para o relatório Power BI como um todo; o
  retângulo branco é "bloco".
- Resumo do fluxo: ler os `<rect>` do SVG → cada um vira a `position` de um visual. Blocos com canto
  arredondado saem como `<path>`; ver a skill `pbi-forge:report-layout`.

> ⚠️ **A posição sai do SVG, nunca do PNG.** O PNG do design **não compartilha a origem com o
> SVG**: para montar o fundo, o design duplica a página, oculta os visuais e reajusta espaçamento,
> então o arquivo sai recortado — num caso medido a diferença foi de **16px no topo**, com o bloco do
> cabeçalho em `y 16…68` no PNG contra `32…84` no SVG. Medir no PNG e escrever no `position` põe o
> visual fora do bloco.
>
> O PNG serve para **conferir aparência** — tipo de gráfico, cor, ordem, rótulo. Coordenada, só do
> `<rect>` do SVG. E como cada bloco branco já diz onde o visual entra, medir pixel no PNG não é
> nem necessário.

---

## 5. Grupos de visuais

- Um grupo é um `visual.json` que tem `visualGroup` (com `displayName`, ex.: `"slicers"`,
  `"charts"`) e **não** tem `query`.
- Os visuais "filhos" se ligam ao grupo pelo campo `parentGroupName` (= id do grupo).
- Coordenadas dos filhos são **relativas** ao grupo, na escala 1:1 (seção 4).
- Mexer no `width`/`height` do grupo **no arquivo JSON não estica os filhos** — só a
  interface do Power BI Desktop redimensiona em escala quando você arrasta. Editando o JSON,
  ajuste o tamanho do grupo livremente e posicione os filhos pelas coordenadas.
- **Grupos podem estar dentro de grupos** (ex.: um grupo "mapa" contendo o mapa + um
  subgrupo de título + um subgrupo de filtro).
- Mover só a posição (`x`/`y`) do grupo arrasta todos os filhos juntos, sem mudar nada interno.

`groupMode: "ScaleMode"` é o modo padrão desses grupos.

---

## 6. Fundo da página e registro de recurso

Dois lugares precisam combinar:

1. **No `page.json`** — `objects.background[].properties.image.image`:
   - `name` → `Value`: rótulo amigável (ex.: `'cliente_exemplo - Visao Geral.svg'`).
   - `url` → `ResourcePackageItem` → `ItemName`: o **nome do arquivo registrado**
     (ex.: `'cliente_exemplo_-_Visao_Geral_01302672831761087.svg'`).
   - `scaling` → geralmente `'Fit'`.

2. **No `report.json`** — `resourcePackages` → pacote `RegisteredResources` → `items`:
   precisa ter um item com `name`/`path` iguais ao `ItemName`. `type` = `"Image"` para
   SVG/PNG; `"CustomTheme"` para o arquivo de tema.

3. **Na pasta** `StaticResources/RegisteredResources/` — o arquivo precisa existir com
   esse mesmo nome.

> ⚠️ **Aviso prático:** ao salvar no Power BI Desktop, ele pode **re-registrar o arquivo
> com um nome novo** (acrescentando um código/hash e truncando), ex.:
> `cliente_exemplo_v2_02-unid867288419534518.svg`. Isso é normal e não quebra nada;
> só lembre que o nome no disco pode mudar depois de abrir/salvar.

**Registrar fundo à mão num projeto novo:** o `ItemName` tem de bater com o nome com que o Desktop
**registrou** o arquivo — e ele costuma acrescentar um sufixo numérico na primeira vez
(`cliente__foco.svg` → `cliente__foco3559607457686651.svg`). `ItemName` que
aponta para arquivo inexistente faz o Desktop recusar o projeto com uma mensagem **enganosa**:
*"Model validation failed. A composite model cannot be used with entity based query sources."* Se
ela aparece **antes** de qualquer pedido de credencial, tratar como erro de recurso, não de modelo:
conferir cada `ResourcePackageItem.ItemName` contra `StaticResources/RegisteredResources/`. O jeito
seguro: copiar o arquivo para a pasta, escrever o `background` mínimo (o Desktop grava só `image`;
`color` e `transparency` só se customizados) e deixar o Desktop abrir e salvar uma vez, para usar o
nome que ele registrou.

Registro: 2026-09 · observado, sem reprodução

Para **trocar** um fundo: substitua o conteúdo do arquivo SVG (mesmo nome) ou registre um
novo e atualize os 3 lugares acima; ajuste também o `height`/`width` da página ao novo SVG. Manter o
**nome do arquivo registrado** ao trocar só o conteúdo: `page.json` e `report.json` referenciam pelo
nome.

---

## 7. Conteúdo de um gráfico (resumo)

A "consulta" do visual fica em `visual.query.queryState`, organizada por **campos de
encaixe** (wells). Cada tipo de gráfico usa wells diferentes:

| Well | Uso comum |
|---|---|
| `Category` | eixo de categorias (dimensão); em mapa = localização; em rosca/pizza = fatias. |
| `Y` | valor (medida) do eixo principal. |
| `Y2` | valor da linha, em gráficos de linha + coluna. |
| `Series` | série/legenda (quebra por uma dimensão). |
| `Size` | tamanho das bolhas (mapa). |
| `Latitude` / `Longitude` | localização por coordenada (mapa). |
| `Values` | colunas de uma tabela. |

Cada item em `projections[]` aponta um campo:
- `Column` → uma coluna (dimensão), ex.: `dim_customer[customer_region]`.
- `Measure` → uma medida pronta, ex.: `measure[sales__sum]`.
- `Aggregation` → uma agregação de coluna (ex.: `Sum` de uma coluna numérica).

E carrega os rótulos:
- `queryRef` → rótulo interno que o Power BI **não atualiza** quando o campo muda: fica com a
  tabela e a agregação de quando a projeção foi criada (ex.: `Sum(tabela_antiga.coluna)` numa coluna
  crua de tabela renomeada). **A verdade do campo está no nó `field`**: `field.Column` (entidade em
  `Expression.SourceRef.Entity`, coluna em `Property`) ou `field.Aggregation` (`Function`: 0 Sum, 1
  Average, 2 contagem distinta, 3 Min, 4 Max, 5 contagem de não nulos, 6 Median, 7 desvio-padrão,
  8 variância — enum `QueryAggregateFunction` do [schema `semanticQuery` 1.3.0 do PBIR](https://github.com/microsoft/json-schemas/blob/main/fabric/item/report/definition/semanticQuery/1.3.0/schema.json),
  conferido em 2026-10). Varredura por texto do `queryRef` classifica errado;
  percorrer o JSON parseado pelo `field` — inclusive em `filterConfig` e em `bookmark.json`.
  Ao trocar um campo, atualizar junto o **seletor de cor condicional** que aponta para ele: preso ao
  campo antigo, a cor cai no padrão do tema, sem erro. A lista completa de lugares onde um campo
  aparece está na seção 22.
- `nativeQueryRef` / `displayName` → **o nome que o cliente vê** no gráfico. Para renomear
  um campo para o cliente (ex.: mostrar `customer_region` como **Região**),
  ajuste o `displayName` (e o `nativeQueryRef`).

> O detalhe completo de cada tipo de gráfico (objetos de estilo, eixos, rótulos) está na
> skill `pbi-forge:report-visuals`. Como o tema cuida do estilo, um `visual.json` novo
> pode ser **enxuto**: tipo + `query` + título + `position`.

---

## 8. `report.json` (nível relatório)

- `themeCollection`: o tema em uso.
  - `baseTheme`: tema base da Microsoft (ex.: `CY24SU10`), em `StaticResources/SharedResources/BaseThemes/`.
  - `customTheme`: o tema personalizado (ex.: `default_theme.json`), registrado em `RegisteredResources`.
- `resourcePackages`: a lista de todos os recursos registrados (fundos, imagens, tema) — ver seção 6.

---

## 9. Observações práticas

- **Versões de estrutura (schema):** o campo `$schema` no topo de cada `visual.json`/`page.json`
  pode estar em versões diferentes (ex.: `2.4.0`, `2.7.0`, `2.9.0`). Isso é normal; o Power BI
  Desktop costuma atualizar a versão ao salvar. Não force uma versão ao criar arquivos —
  use uma recente e deixe o Desktop normalizar. Ao copiar propriedade de um visual gravado pelo
  Desktop, ver a seção 20.H.
- **Acentuação e encoding:** salve os arquivos em **UTF-8 SEM BOM**. Títulos com acento
  (ex.: `"Participação"`, `"Município"`) devem ficar legíveis no arquivo, não como
  caracteres trocados. O BOM é motivo de **falha na abertura do projeto**: o Power BI
  Desktop rejeita arquivos com BOM (erro *"Only text with UTF8 encoding without BOM is
  supported"*) — vale para tudo dentro do `.Report`/`.SemanticModel`, inclusive
  `StaticResources` (temas registrados, SVGs). Cuidado ao **copiar arquivos de fora** para
  o projeto (um tema salvo com BOM importa bem pela UI do Desktop, mas quebra o PBIP) e ao
  gravar com PowerShell 5.1 (`Out-File -Encoding utf8` **adiciona** BOM; prefira Python com
  `encoding="utf-8"`, que não adiciona).
- **Páginas de tooltip (dica):** páginas pequenas usadas como balão de ajuda. No `page.json`,
  `"type": "Tooltip"` marca o uso da página (o outro valor é `"Drillthrough"`) e
  `"visibility": "HiddenInViewMode"` a esconde da navegação no modo de leitura (o padrão é
  `"AlwaysVisible"`). Não existem as chaves `pageType` nem `hiddenInViewMode` na escrita (um leitor
  de arquivos antigos precisa aceitar as grafias legadas — seção 27.C). Costumam ter nomes
  como `tltp_*` e tamanho reduzido.
  Registro: 2026-10 · documentação Microsoft (schema `page` 2.1.0 do PBIR,
  [link](https://github.com/microsoft/json-schemas/blob/main/fabric/item/report/definition/page/2.1.0/schema.json))
- **Interações entre visuais:** ficam em `page.json` → `visualInteractions[]` (detalhe e
  armadilhas na **seção 12**). Ao **apagar** um visual, remova as entradas que o citam — referência
  órfã quebra o render.
- **Título e subtítulo** de um visual ficam em `visual.visualContainerObjects.title` /
  `visual.visualContainerObjects.subTitle` — **não** em `visual.objects`. Editar no caminho
  errado não altera nada (falha silenciosa).
- **Páginas de tooltip — conteúdo vem do design:**

  > **Estilo da casa** — convenção do cliente, quando houver, prevalece.

  O conteúdo/imagem que a página de tooltip deve mostrar vem do **design aprovado pelo cliente**,
  não de suposição nem de copiar o tooltip de outro relatório (ex.: um protótipo/teste). Antes de
  construir uma página de tooltip nova, checar/solicitar a especificação dela; sem design, perguntar.

---

## 10. Alternância de visões (botões/filtros que trocam o que aparece)

Há três formas de "trocar a visão" de um gráfico ou de um bloco. **A escolha é pela diferença
entre as visões** — não por preferência.

### Regra de decisão

- A diferença é **só o campo** (dimensão e/ou medida), mantendo o mesmo **tipo** de visual e a
  formatação → **field parameter** (seção 10.A). É o **padrão**: menos manutenção e um único botão
  pode controlar **vários** gráficos de uma vez.
- As visões são **visuais genuinamente diferentes** (tipo de gráfico, conjuntos de medidas
  independentes, layout/quantidade), **ou** há uma opção **"total/sem quebra"**, **ou** troca
  **vários gráficos de um bloco** ao mesmo tempo → **bookmark navigator / abas** (seção 10.B).
- A diferença é **a mesma medida fatiada por um seletor** (ex.: tipo de canal →
  Todos/Atacado/Varejo/…), trocando o **contexto de filtro** e não o campo → **grupo de
  cálculo** (seção 10.C). Mais enxuto que o field parameter (não cria N medidas) e que o bookmark
  (não cria N gráficos) quando o que muda é o *recorte* da medida.

> Para "trocar só a dimensão", **prefira o field parameter** (no bookmark você duplica os visuais).
> Para "mostrar a mesma medida recortada por uma opção", **prefira o grupo de cálculo**. O bookmark
> fica para as **exceções** (visuais realmente diferentes / "total").

### 10.A — Field parameter (botão para um gráfico)

- **Tabela de field parameter** (calculada) com `NAMEOF(...)` das colunas/medidas e uma coluna de
  ordem. Ex.: `sup_axis_dimension` → `{ ("Região", NAMEOF('dim_customer'[customer_region]), 0), ... }`.
- Um **`advancedSlicerVisual`** ligado à coluna `[Parameter]`, estilizado como botões
  (`objects.layout` com `rowCount`/`columnCount`; `objects.selection.strictSingleSelect`).
- No gráfico, o well (`Category`/`Values`) traz a projeção padrão **e** um bloco
  `query.queryState.<well>.fieldParameters[]` apontando `sup_...[Parameter]` — é isso que faz o
  botão trocar o campo. Um mesmo parâmetro pode estar em vários gráficos (um botão controla todos).
- **Limites:** não troca o **tipo** de visual; uma opção **"total/sem quebra"** exige uma dimensão
  constante/fake (modelagem extra) — nesse caso, prefira o bookmark (10.B).

#### O bloco `fieldParameters[]` é o mecanismo — sem ele nada troca

Sintoma: o botão não troca nada. Causa: declarar **duas projeções** no well com
`active: true/false` e `displayName`, **sem** o bloco `fieldParameters[]`. O arquivo é válido, o
`validate` passa, o relatório abre — e o botão simplesmente não troca nada. A forma correta,
conferida depois de o Desktop reescrever:

```jsonc
"Y": {
  "projections": [ /* ... */ ],
  "fieldParameters": [
    { "parameterExpr": { "Column": {
        "Expression": { "SourceRef": { "Entity": "sup_axis_metric" } },
        "Property": "metric_name" } },
      "index": 0,
      "length": 1 }
  ]
}
```

**Invariante:** `length` = quantidade de projeções que o well lista. O Desktop escreve as duas
formas conforme o caso — `length: 2` com as duas projeções listadas (o toggle de dimensão) ou
`length: 1` só com a selecionada (o toggle de métrica). As duas funcionam; o que
não funciona é o well sem o bloco.

> Escrever field parameter à mão é arriscado por causa disso. **Depois de montar, abra no Desktop,
> troque de opção e salve** — o Desktop normaliza e você fica com a forma canônica no arquivo.

Registro: 2026-08 · testado no Desktop

#### Duas roupagens para o seletor

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

| Roupagem | Quando | Como |
|---|---|---|
| **`advancedSlicerVisual` em botões** | o toggle tem espaço próprio no bloco (faixa larga, como o toggle de dimensão num bloco de 1368) | formatação vem do tema; só `layout.orientation`/`maxTiles` se a grade pedir |
| **`slicer` compacto** | o toggle mora **dentro** de um bloco estreito, ao lado do título | `objects.header.show: false`, `objects.items.textSize: 11`, `objects.selection.strictSingleSelect: true`, `visualContainerObjects.visualTooltip.show: false` e `padding` zerado nos 4 lados. Tamanho de referência: `100×36` no canto superior de um bloco de `476` |

Nas duas, **seleção única** (`strictSingleSelect`) — field parameter com múltipla seleção empilha
campos no well.

#### Isolamento: todos os visuais MENOS o que o seletor controla

O seletor precisa de `NoFilter` (seção 12) para todos os visuais não-grupo da página **exceto o(s)
que ele controla**. A troca do campo acontece pelo bloco `fieldParameters`, mas ela depende de a
seleção do slicer **chegar** ao visual — e `NoFilter` corta justamente isso. Com `NoFilter` no par
seletor→próprio gráfico, o gráfico mostra **todas** as projeções ao mesmo tempo e o botão não faz
nada. Incluir o próprio gráfico na lista de `NoFilter` é um erro fácil de cometer ao inferir a regra
lendo um arquivo sem testar o comportamento.

**A evidência:** varredura de mais de 60 pares field-parameter em relatórios de produção. Em
**todos**, o par seletor→visual que ele controla é `NoFilter=False`. Os `True` são sempre cruzados:
quando uma página tem vários seletores sobre a mesma tabela de parâmetro, cada um é isolado dos
gráficos **dos outros**.

**Checável, nos dois sentidos:**

- seletor de field parameter **sem nenhuma** entrada em `visualInteractions` → desvio (falta
  isolamento);
- entrada `NoFilter` do seletor **para um visual que declara `fieldParameters` daquele mesmo
  parâmetro** → desvio (o toggle está morto).

Registro: 2026-08 · observado, sem reprodução

> A formatação de botão (fundo branco, borda neutra, seleção única) já vem do tema
> (`visualStyles.advancedSlicerVisual`) — normalmente não precisa de override por-instância,
> só `layout.rowCount`/`columnCount` se o número de opções pedir outra grade. Ver também a
> referência `advanced-slicer` da skill `pbi-forge:report-visuals`.

### 10.B — Bookmark navigator (abas para blocos com vários gráficos)

- **Visibilidade do grupo:** `"isHidden": true` no topo do `visual.json` do **grupo** (irmão de
  `visualGroup`/`parentGroupName`) deixa-o oculto por padrão; o outro grupo fica visível.
- **`bookmarkNavigator`:** visual que renderiza as abas (`howCreated: "InsertVisualButton"`); liga-se
  por `visual.objects.bookmarks[].properties.bookmarkGroup` (id do grupo de bookmarks) e
  `selectedBookmark` (bookmark inicial). O texto das abas vem do `displayName` de cada bookmark.
- **Arquivos de bookmark** (`definition/bookmarks/<id>.bookmark.json`): `options.applyOnlyToTargetVisuals: true`
  + `targetVisualNames` (só os grupos/visuais do toggle) + `suppressData: true`. A visibilidade fica em
  `explorationState.sections.<idPagina>.visualContainerGroups` — **árvore espelhando a hierarquia de
  grupos**, com `isHidden` por grupo (**não** existe chave `"display"`/`"hidden"`). O índice
  `definition/bookmarks/bookmarks.json` lista os **grupos** de bookmarks (`children` = ids dos
  bookmarks na ordem das abas).
- **Bookmark não se reescreve sozinho.** Abrir e salvar o relatório não atualiza bookmark: filtro
  que aponta para medida ou coluna excluída fica pendurado no `.bookmark.json` até o *Update* manual
  daquele bookmark no Desktop — ou até ser removido no arquivo. Ao excluir medida ou coluna, varrer
  os bookmarks também (seção 23).
  Registro: 2026-08 · observado, sem reprodução
- **Custo:** você duplica os visuais e mantém os bookmarks; alterar um gráfico exige atualizar o par.
  ⚠️ Bookmark é frágil de escrever à mão — depois de mexer no JSON, **abra no Desktop e confira o
  toggle** (o Desktop normaliza o JSON, inclusive o snapshot completo de `visualContainers`).

### 10.C — Grupo de cálculo (seletor que recorta a mesma medida)

Para mostrar **a mesma medida** sob recortes diferentes (ex.: o "Volume" por tipo de canal). É um
objeto de **modelagem** (TMDL), em `SemanticModel/definition/tables/<nome>.tmdl`:

- **Tabela** com `calculationGroup` e dois campos de sistema:
  - coluna do **nome** (ex.: `calculation`) → `sourceColumn: Name`, `sortByColumn: Ordinal`. **É o
    campo que vai no slicer** (o rótulo do slicer é o nome dessa coluna).
  - coluna **`Ordinal`** (`sourceColumn: Ordinal`).
- **Itens** = `calculationItem <Nome> = <DAX com SELECTEDMEASURE()>`. `SELECTEDMEASURE()` é
  "qualquer medida sendo calculada"; o item **reescreve** essa medida. Exemplos:
  - `Todos = SELECTEDMEASURE()` (identidade — o default).
  - `Atacado = CALCULATE(SELECTEDMEASURE(), KEEPFILTERS(dim_customer[channel_type] = "Atacado"))`.
- **Ordem dos itens no slicer = ordem FÍSICA dos blocos `calculationItem` no `.tmdl`** (a coluna
  `Ordinal`/`sortByColumn` é derivada da ordem do arquivo; **não** há linha `ordinal:` por item).
  Reordenar na tela de modelagem do Desktop = reescrever a ordem dos blocos no arquivo. Para mudar a
  ordem por arquivo, **mova os blocos** (ex.: deixar `Todos` em primeiro, depois alfabético).
- **Seletor:** um `slicer` (ou `advancedSlicerVisual` estilizado como botões, igual ao field
  parameter) ligado à coluna do nome. Use seleção única (`strictSingleSelect`) — só um item por vez.
- **Escopo (importante):** o grupo de cálculo reescreve **todas** as `SELECTEDMEASURE()` do contexto
  → o seletor afetaria **todos** os visuais. Isola-se **exatamente como o field parameter**:
  `NoFilter` do slicer para todos os visuais que ele **não** deve afetar (seção 12).
- **`KEEPFILTERS` × override:** com `KEEPFILTERS`, o recorte do item **cruza** com filtros de página
  na mesma coluna (ex.: um slicer "Tipo de canal" na página) — selecionar valores diferentes nos
  dois pode dar **vazio**. Se o gráfico deve refletir só o seletor, ignorando o slicer da página,
  use override: `CALCULATE(SELECTEDMEASURE(), REMOVEFILTERS(dim_customer[channel_type]), dim_customer[channel_type] = "Atacado")`.
- ⚠️ Depois de editar o `.tmdl`, **recarregue o modelo no Desktop** (é mudança de modelagem).

> A formatação de botão (fundo branco, borda neutra, seleção única) já vem do tema
> (`visualStyles.advancedSlicerVisual`) — normalmente não precisa de override por-instância,
> só `layout.rowCount`/`columnCount` se o número de opções pedir outra grade. Ver também a
> referência `advanced-slicer` da skill `pbi-forge:report-visuals`.

---

## 11. Onde fica o filtro/botão de um gráfico

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Filtros, botões e marcadores que dizem respeito a **um gráfico específico** (ex.: o dropdown
"Categoria" do "Vendas por Categoria", ou o botão Geral/Região) devem ficar **no mesmo grupo do gráfico**
que controlam — como o padrão `group - Vendas por Região` (gráfico + botão). Isso organiza o
relatório e deixa claro a que gráfico o controle pertence. Use `parentGroupName` + posição relativa
(seção 5).

> A convenção de **nome** do grupo (quando leva o prefixo `group - ` e quando não leva) está na
> seção 17.C.

---

## 12. Interações entre visuais (`visualInteractions`) e filtragem isolada

Cada entrada em `page.json` → `visualInteractions[]`:
`{ "source": "<id>", "target": "<id>", "type": "NoFilter" | "Filter" | "DataFilter" | "HighlightFilter" }`.

- **Referência órfã quebra o relatório inteiro.** Uma entrada cujo `source` **ou** `target` aponta
  para um visual inexistente faz o render falhar (erro JS `getRelationship ... undefined.name`) e
  **todos** os visuais somem — inclusive os filtros. Ao **apagar** um visual, remova toda entrada
  que o cite. (O Desktop pode **auto-adicionar** interações ao abrir; se você apagar o visual
  depois pela edição de arquivos, a entrada fica órfã.)
- **Botão de field parameter / `bookmarkNavigator` exige `NoFilter` para tudo que ele não
  controla.** Um `advancedSlicerVisual` (field parameter) ou um navigator que cruza com um visual
  sobre **tabela desconectada / sem relacionamento** dispara o mesmo crash `getRelationship`. Por
  isso esses botões já vêm com `NoFilter` para **todos** os demais visuais. **Ao criar um visual
  novo** (gráfico ou navigator) na página, inclua-o nessa lista de `NoFilter` do botão — senão o
  relatório quebra ao renderizar.
- **"Filtrar só este gráfico":** um slicer que deve filtrar **apenas um** visual precisa de
  `NoFilter` para **todos os outros** visuais de dados da página (equivale a "editar interações" →
  desligar nos demais). Sem isso, ele filtra todos os visuais relacionados. **Vale igual para o
  seletor de um grupo de cálculo** (seção 10.C): como ele reescreve todas as medidas do contexto,
  isole-o com `NoFilter` para tudo, exceto o(s) gráfico(s) que ele deve recortar.
- Gerar a lista inteira por script, em vez de editar entrada a entrada, é o caminho seguro: ver a
  seção 26.A.

---

## 13. Ordem de camadas (`z`) × header icons — o mecanismo

Os **header icons** (ícones no topo do visual ao passar o mouse: foco, tooltip de ajuda, etc.) só
ficam clicáveis se **nada estiver sobreposto acima** deles na ordem de camadas (`z`). Onde os visuais
se encostam (ex.: as **2 linhas de slicers** coladas), um visual com `z` menor que o vizinho de cima
fica com os ícones inalcançáveis.

> Esta seção explica **por que**. A regra que sai disso — e que vale para toda a página, não só
> para faixas densas — está na seção 17.B.

> Alcançável não é o mesmo que **ligado**. Em `slicer` o tema desliga o cabeçalho inteiro, e aí nem
> o tooltip de ajuda existe — ver a seção 18.D.

- **Padding dos slicers em faixas compactas:** o visual `slicer` reserva espaço para um *título*
  que, no padrão da casa, não se usa (usa-se o *header* como rótulo). Em faixas apertadas (ex.: 2
  linhas), ajuste o `padding` do slicer para centralizar o conteúdo verticalmente no bloco.

  > **Estilo da casa** — convenção do cliente, quando houver, prevalece.

  O uso do *header* como rótulo, e não do título, é a escolha da casa; o espaço reservado ao título é
  fato do visual.

---

## 14. Painel de filtros nativo (`outspacePane`)

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Fica em `report.json` → `objects.outspacePane`. É o painel de filtros nativo do Power BI
(barra lateral "Filters on this page" / "Filters on all pages").

- **Padrão da casa: oculto.** Na maioria dos painéis o usuário final não conhece nem usa esse
  painel nativo o suficiente para que valha a pena expô-lo — deixe `visible: false`. **A decisão é
  por cliente:** se o cliente usa o painel, registrar na ficha dele e manter visível. O auditor marca
  **AVISO**, não ERRO, quando o painel está visível.
- **Mínimo aceitável durante edição ativa:** `expanded: false` (recolhido, mas ainda visível) —
  só enquanto o desenvolvedor estiver usando o painel para trabalhar. Antes de considerar o
  relatório pronto, voltar para oculto.
- **Ordem dos campos no `filterConfig` acompanha o visual.** Num visual com muitos campos (tabela,
  matriz), mantenha os filtros na **mesma ordem** em que os campos aparecem no visual — se a tabela
  traz Período, Categoria e Status, os filtros ficam nessa ordem. Isso é **higiene de quem constrói**:
  o painel fica oculto para o cliente (regra acima), mas é por ele que o dev confere o que está
  filtrando. Não se aplica retroativamente e não vale abrir trabalho para arrumar.

```json
"outspacePane": [
  {
    "properties": {
      "expanded": { "expr": { "Literal": { "Value": "false" } } },
      "visible": { "expr": { "Literal": { "Value": "false" } } }
    }
  }
]
```

---

## 15. Navegador de páginas (`pageNavigator`)

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Padrão da casa: **sempre que o relatório tiver mais de uma página navegável** (e o design mostrar um
navegador de páginas), criar um visual `visualType: "pageNavigator"`. Com uma única página (o
usuário só acessa uma tela), não é necessário.

- Posição usual: canto superior direito da faixa de cabeçalho.
- `howCreated: "InsertVisualButton"` — marca que o visual foi inserido via botão da UI do
  Desktop (não uma query normal; este visual não tem `query`).
- Cores de destaque (estado selecionado/pressionado/hover) ficam em `objects.outline` e
  `objects.text`, com `selector.id` = `"selected"` / `"press"` / `"hover"`.
- **Navegador e botão copiados de outro relatório levam o de lá:** estilo e tamanho do relatório
  de origem, e o botão aponta para id de página e SVG que só existem lá. Copiar do relatório de
  destino (visual equivalente de outra página) ou refazer as referências (checklist na seção 25.E).
  Registro: 2026-08 · observado, sem reprodução

---

## 16. Ícones: SVG estático vs. medida DAX

Duas técnicas válidas para ícones dentro de cartões (ex.: proprietário, classificação,
potencial) — a escolha é do desenvolvedor e do caso, **não há uma regra fixa** de qual usar:

1. **Medida DAX com SVG embutido** — uma medida retorna um data URI
   (`data:image/svg+xml;utf8,...`) com o SVG colado direto do design, e o objeto `image` do
   visual usa `imageType: 'imageData'` apontando pra essa medida. Vantagem: copiar/colar
   direto do design pro corpo da medida, sem precisar exportar arquivo, salvar em pasta e
   registrar — mais ágil, inclusive para prototipagem rápida. Serve também para produção, não só
   para testes.
2. **SVG estático registrado** — o SVG é extraído do design como arquivo, colocado em
   `StaticResources/RegisteredResources/` (registrado também no `resourcePackages` do
   `report.json`) e referenciado por `ResourcePackageItem`. É a prática mais rotineira, mas **não há
   padrão obrigatório** de pasta para esses SVGs; a organização (ex.: por cliente/painel, junto dos
   assets do design daquele painel) fica a cargo de cada projeto.

Detalhes de SVG (`currentColor`, canvas único, esticar fundo) na skill `pbi-forge:report-layout`.

---

## 17. Painel de seleção: título registrado, ordem e agrupamento

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Três regras que valem para **toda** página. Existem pelo mesmo motivo: o painel de seleção é a
ferramenta de conferência de quem constrói, e ele precisa ser legível. O auditor
(`audit_conventions.py`) trata as três como **estilo**: configuráveis em `rules` do
`audit-config.default.json` e sobreponíveis por `--config`.

### 17.A — Todo visual sem título visível precisa de título registrado

Um visual sem `title.text` aparece no painel de seleção pelo **nome dos campos** — um mapa fica
"Cidade", o outro "Latitude, Longitude, Contagem", e ninguém acha nada. Então: mesmo com
`title.show: false`, **defina o `title.text`**.

- Texto curto, em inglês, descrevendo o visual: `map`, `page_navigator`, `field_name`.
- Na prática isso é obrigatório em `azureMap`/`map`, `advancedSlicerVisual`, `bookmarkNavigator`,
  `image`, `textbox` e `shape` — todos com o título **desligado pelo tema**, justamente para que o
  texto exista só para o painel de seleção e não apareça na tela.
- **Checável por estado, não por lista de tipos:** título desligado (`title.show` falso, vindo do
  tema ou da instância) sem `visualContainerObjects.title[].properties.text` é desvio. Um recurso
  novo que remove um caso de uso (ex.: o centro nativo da rosca) não invalida a regra que cobre a
  classe.

### 17.B — A ordem do painel de seleção é o inverso da ordem visual

O visual **mais ao alto** no canvas é o que fica **mais abaixo** no painel de seleção. Em termos de
arquivo: o `z` cresce **junto com o `y`** (de cima para baixo) e, em empate de `y`, junto com o `x`.

O motivo é mecânico, não estético — é a seção 13: os header icons de um visual só ficam
alcançáveis se nada estiver empilhado acima dele. Vale para **toda** a página, não só para faixas
densas; nas faixas densas é só onde a falta dói primeiro.

- Vale igual para **grupos** e para os visuais dentro de cada grupo.
- **Checável:** dentro de um mesmo pai, `z` crescente na ordem de `(y, x)`.
- **Exceção da checagem:** irmãos de **mesmo retângulo** (ou um contendo o outro) não têm ordem
  visual; empate de posição não tem ordem a comparar, então o auditor não compara `z` entre eles.

### 17.C — Visual composto vira grupo, e o nome diz que ele é composto

Sempre que um gráfico tem controle próprio (botão de field parameter, slicer dedicado, navegador de
marcadores), os dois vão para um **grupo** (seção 11). O nome do grupo carrega a informação:

| Forma | Quando | Exemplo |
|---|---|---|
| `group - <título do visual principal>` | grupo de **visual composto** | `group - Vendas por Região` |
| nome pelado | **faixa estrutural** da página | `slicers`, `charts`, `cards` |

**A presença do prefixo é o que distingue as duas naturezas** — é semântica, não decoração, e é o
que permite conferir por script (o prefixo é a chave `group_prefix` da config). O sufixo é o
**título do visual principal**, sem texto livre: um `slicers - item de avaliação` não obedece nem
uma forma nem a outra.

Composto = **um** visual de dado + controle, ou sobreposição; sobreposição não conta como segundo
visual de dado.

---

## 18. Segmentações (`slicer`): ordenação e barra de pesquisa

### 18.A — Período/temporada mais recente primeiro

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Todo slicer de **período ou temporada** é ordenado **decrescente**, para o período mais recente
aparecer primeiro. Sem isso o usuário rola a lista inteira para achar o período corrente, que é o
que ele quer em quase todo acesso.

A **direção** vem de `query.sortDefinition` no `visual.json` do slicer; a **chave de ordem** — para
o período ordenar por ano e não alfabeticamente — vem do `sortByColumn` do modelo
(`modeling-conventions.md` §1). Os dois juntos:

```json
"sortDefinition": {
  "sort": [
    {
      "field": { "Column": { "Expression": { "SourceRef": { "Entity": "dim_period" }}, "Property": "period_description" }},
      "direction": "Descending"
    }
  ]
}
```

**Checável:** slicer sobre coluna de período sem `sortDefinition` `Descending` é desvio. Quais
colunas contam como período é configuração do auditor (`period_columns_regex`).

### 18.B — Barra de pesquisa ligada, com uma exceção

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

`objects.general.selfFilterEnabled: true`. A maioria absoluta dos campos que filtramos é texto com
muitas opções, e digitar é mais rápido do que rolar.

**Exceção:** campo com poucas opções (3–5) que já aparecem **todas** ao abrir o slicer. Aí a barra
atrapalha — ocupa a altura de mais uma opção sem servir para nada. Nesse caso, `false` (ou omita).

Por que a regra vive aqui e não no tema: a propriedade é **per-instance, obrigatoriamente** (fato
da ferramenta, na seção 18.E).

### 18.C — Faixa de slicers: vão interno = borda externa / 2

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O princípio: entre dois vizinhos os paddings somam, então o padding **interno** de cada slicer é
**metade** do padding da borda externa da faixa. Os valores derivam do tema: com o padding lateral
de **4** do tema (caso avulso), o lado interno vira **2**. Numa **faixa horizontal** de slicers
colados, ajuste **apenas o lado interno**:

| Posição na faixa | `left` | `right` |
|---|---|---|
| primeiro | *do tema* (4) | `2` |
| do meio | `2` | `2` |
| último | `2` | *do tema* (4) |

**Por que a metade.** Entre dois vizinhos os paddings somam: `2 + 2 = 4`, exatamente o mesmo 4 das
bordas externas da faixa. O espaçamento visual fica **uniforme** de ponta a ponta. Com 4 dos dois
lados, o vão interno vira 8 — o dobro das bordas, e é isso que fica visualmente torto.

Por isso a regra vive aqui e não no tema: é **posicional**. O tema não tem como saber qual slicer é
o primeiro da faixa. O custo por instância é mínimo — **uma** propriedade nas pontas, duas no meio.

- Vale para qualquer faixa de visuais colados, não só slicers; os slicers são só onde aparece sempre.
- **Não é higiene de dev** (ao contrário da ordem dos campos do painel de filtros, seção 14): isto o
  cliente **vê**.
- **Checável** com ressalva: o auditor identifica a faixa por heurística (mesmo pai, mesmo `y`,
  mesma altura, `x` contíguos) e reporta como **AVISO**. Os valores de borda e de vão são a chave
  `slicer_padding` (`edge`, `between`) da config.

### 18.D — `helpTooltip` em slicer: o mestre e três ícones

O tema desliga o cabeçalho de visual nos slicers (`slicer.*.visualHeader.show: false`). Como o
ícone "?" mora nesse cabeçalho, **escrever o `visualHeaderTooltip.text` num slicer não produz
ícone nenhum**. A Microsoft documenta o pré-requisito: *"The **Help tooltip** icon appears only
when **Header icons** are turned on and the visual header is visible"*
([Learn](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-help-tooltips)).

Ligar o cabeçalho traz os outros ícones junto. O mínimo para deixar **só** o "?" são cinco
propriedades no `visualContainerObjects.visualHeader` do slicer:

| Propriedade | Valor | Ícone |
|---|---|---|
| `show` | `true` | liga o cabeçalho (sem isto, nada aparece) |
| `showTooltipButton` | `true` | "?" |
| `showFilterRestatementButton` | `false` | funil |
| `showFocusModeButton` | `false` | modo de foco |
| `showOptionsMenu` | `false` | `…` |

**Só esses três `false`.** Desligando os ícones pela UI, o Desktop grava **16** propriedades —
treze não têm ícone em slicer e são lixo de formatação. Medido por diferença num relatório de teste:
com 16, sobram "?" e a borracha; com 3, resultado idêntico.

- **Por instância, nunca no tema.** Vale só no slicer que ganhou explicação; a maioria não tem.
- **A borracha (*clear selections*) não sai.** É do *slicer header* — `objects.header.show`, que é
  o que usamos como rótulo (seção 18) — e o schema de tema `2.156` não expõe propriedade para ela; a
  única coisa com esse nome é `clearAllSlicers`, como `shapeType` de botão.
- **Conferir no Serviço, em modo de leitura.** O Learn avisa que *"Toggle visibility for header
  icons doesn't change the editing experience"*: no Desktop os ícones continuam todos visíveis, e o
  conjunto difere entre editar e consumir. Se em leitura aparecerem copiar ou comentário, entram
  `showCopyVisualImageButton` e `showCommentButton` — e só eles.
- O "?" só aparece no **hover**. Não existe propriedade de sempre-visível.

Registro: 2026-09 · testado no Desktop

Receita de escrita e precedentes na skill:
[`help-tooltip.md`](../skills/report-visuals/references/help-tooltip.md).

### 18.E — `selfFilterEnabled` não vem do tema (fato)

Em teste, a barra de pesquisa **não é configurável por tema** — e o teste é conclusivo. Tentou-se nas
duas formas possíveis: `visualStyles.slicer["*"].general.selfFilterEnabled` e o pseudo-objeto
`visualStyles.slicer["*"]["*"]`. Nenhuma funcionou, com o tema reimportado e os slicers **sem
nenhum override**.

**O que descarta "o caminho está errado":** o `mode: "Dropdown"` e o `responsive: false` são
declarados nesse mesmo pseudo-objeto `"*"` e **funcionam** — os slicers renderizam como dropdown
sem declarar `mode` em instância nenhuma, e o padrão do Power BI é *lista*. Ou seja, a rota do tema
chega ao grupo `general`; é a propriedade `selfFilterEnabled` que é **ignorada** quando vem do tema,
apesar de existir no schema (`visual-slicer.general.selfFilterEnabled`).

Por isso, a barra de pesquisa (seção 18.B) é per-instance, obrigatoriamente.

Registro: 2026-08 · testado no Desktop

---

## 19. Armadilhas ao escrever `visual.json` à mão

Todas custam caro porque o sintoma não aponta para a causa, e quase nunca o `validate` pega. As duas
primeiras (uma pinta a cor errada em silêncio, a outra apaga a página inteira) foram medidas num
relatório de teste.

### 19.A — `ThemeDataColor.ColorId` não é o índice de `dataColors`: soma 2

O `ColorId` indexa uma lista que **começa pelas cores estruturais do tema**:

| `ColorId` | O que é |
|---|---|
| `0` | `background` do tema |
| `1` | `foreground` do tema |
| `2` | `dataColors[0]` |
| `3` | `dataColors[1]` |
| `n` | `dataColors[n-2]` |

Ou seja: **`ColorId` = índice em `dataColors` + 2**.

Como se descobre que está errado: pintando uma série com `ColorId 0` ela sai **branca** (o
`background`) e com `ColorId 1` sai **preta** (o `foreground`) — não a primeira e a segunda cor da
paleta. Foi assim que apareceu.

Consistente com outros usos em produção: quatro cores de status em `2/3/4/5`, e o
`detailBackgroundColor` do cartão com `ColorId 0` justamente para pegar o **branco**.

> Usar hex literal (`{"solid":{"color":{"expr":{"Literal":{"Value":"'#25891C'"}}}}}`) evita a conta,
> mas perde o vínculo com o tema — trocar a paleta não repinta o visual. Prefira `ColorId`.

**Companheira da mesma armadilha:** o `scopeId` que casa o valor da série compara **string exata,
com caixa**. O DAX é insensível a caixa, então uma medida com `= "Em andamento"` funciona enquanto o
`dataPoint` com `'Em andamento'` **não casa** se o dado diz `Em Andamento` — e a série cai na cor
automática sem nenhum aviso. Conferir o valor no modelo antes de escrever.

Registro: 2026-08 · testado no Desktop

### 19.B — `expr` não existe dentro de nó de filtro

Em **propriedade de formatação** (`objects.<obj>[].properties.<prop>`) o valor vem embrulhado:

```json
{ "expr": { "Literal": { "Value": "'Regional'" } } }
```

Em **nó de filtro semântico** — `From`, `Where`, `Expressions`, `Values`, tanto no `filterConfig`
quanto em `objects.general.filter` — o elemento é o nó de expressão **direto**, sem `expr`:

```json
{ "Literal": { "Value": "'''dim_region''[region_name]'" } }
```

Misturar os dois **derruba o render da página inteira**, não só o visual defeituoso: o validador de
expressão encontra um item que não reconhece, ele vira `undefined`, e o `.accept` estoura antes de
qualquer visual desenhar. A tela fica em branco com *"An error occurred while rendering the report"*
e nada indica qual visual causou.

A assinatura no stack trace do *frown* identifica na hora:

```
SQExprValidationVisitor.visitIn  →  SQInExpr.accept  →  Cannot read properties of undefined
FilterGenerator.shouldApplyFilterInternal
```

> O `powerbi-report-author validate` **não pega** este caso — a forma é válida como JSON e como
> schema. Quem pega é o render.

Registro: 2026-08 · testado no Desktop

### 19.C — Valor de chave fechada: copiar de ocorrência que já existe

O `powerbi-report-author validate` **pula** a validação de schema do PBIR
(`PBIR_SCHEMA_UNREACHABLE`: as URLs `developer.microsoft.com/json-schemas/...` respondem 404). Então
valor inventado em chave de valor fechado (`groupMode`, `visualType`, `mode`, `orientation`,
`style`, `position`…) passa limpo no `validate` e no auditor, e o Desktop responde só *"Failed to
load the report"*, sem detalhe. Antes de escrever uma chave dessas,
`grep -rho '"<chave>": "[^"]*"' --include=visual.json` num relatório que já abre no Desktop (um
template do plugin serve) e usar um valor que já apareça (ex.: `groupMode` tem centenas de
ocorrências, todas `ScaleMode`). Copiar um visual inteiro e trocar nomes é mais seguro do que
reconstruir o JSON.

**Sintoma:** "Failed to load the report" sem detalhe é erro de forma do `.Report` — modelo quebrado
dá mensagem sobre os dados. Procurar primeiro no que foi escrito à mão naquela sessão, comparando
campo a campo com um irmão que funciona. O schema publicado da Microsoft (no GitHub
`microsoft/json-schemas`, pasta `fabric/item/report/definition/`) serve para conferir à mão.

Registro: 2026-08 · observado, sem reprodução

### 19.D — `sortDefinition` fica dentro de `query`, ao lado de `queryState`

A ordenação de um visual mora em `visual.query.sortDefinition`, **irmã** de `queryState` — não
dentro dele. No lugar errado a chave duplica e o arquivo fica inválido (num caso o `validate`
acusou: de 59 para 85 erros — sinal que não se pode esperar sempre, ver §19.C).

Registro: 2026-08 · observado, sem reprodução

### 19.E — "Space above plot area" só vale com o divisor ligado

Em `visualContainerObjects.spacing`, o `spaceBelowTitleArea` (no painel: *Space above plot area*)
**não tem efeito com `divider.show = false`** — o Desktop só mostra o campo e só aplica o valor
quando o divisor está ligado. O `default_theme` declara `spaceBelowTitleArea: 10` no curinga `"*"` mas
desliga o divisor no mesmo curinga, então esse valor é **inerte em todos os gráficos** (e qualquer
exemplo que repita o mesmo 10 também é inerte).

Para afastar o gráfico do título — ex.: abas/botão no cabeçalho em cima das barras — usar
`spaceBelowTitle` (*Space above subtitle*), que vale sem subtítulo nem divisor. Não ligar o divisor
só para ganhar o espaço. Exemplo: um gráfico "Vendas por Região" com `spaceBelowTitle: 10D` e
`spaceBelowTitleArea: 0D` declarados no visual.

Registro: 2026-11 · testado no Desktop (versão 2.159.1231.0)

---

## 20. Disciplina de edição de PBIR

Regras de método para quem escreve ou corrige `visual.json`, `page.json` e `bookmark.json` por
arquivo. As lições de forma (§19) dizem **o que** costuma dar errado; estas dizem **como trabalhar**
para não errar sem perceber.

### 20.A — Editar por parse, nunca por regex

**Regra:** ler e gravar JSON por `json.load`/`json.dump(..., ensure_ascii=False, indent=2)` ou por
substituição de texto exata. Nunca por regex sobre JSON. Preservar o `$schema` que o arquivo já tem
e nunca inventar versão. Em dúvida sobre roles, propriedades ou enums, a fonte da verdade é a CLI:
`powerbi-report-author catalog describe <tipo>` e `powerbi-report-author formatting list-objects
<tipo>`.

**Serialização.** Sintoma: um script muda uma linha e o diff mostra o arquivo inteiro. Causa:
reescrever com `indent=2` troca a indentação de tudo o que o Desktop gravou de outro jeito.
Correção: revisar por **conteúdo**, não por contagem de linhas; ou casar a serialização do Desktop
(indentação, newline final, `ensure_ascii=False`, sem BOM). Em `.platform`, preservar finais de
linha e BOM do arquivo original — conferir contra um arquivo de controle.

Registro: 2026-08 · observado, sem reprodução

### 20.B — Editar com o projeto aberto no Desktop é perdido

**Regra:** não editar o `visual.json` com o projeto aberto no Desktop, a menos que ele vá recarregar
antes de salvar.

**Sintoma:** a edição some sem aviso. **Causa:** o Desktop grava por cima o estado que tem em
memória ao salvar. **Correção:** fazer a mudança pelo painel do Desktop, ou fechar o projeto antes de
editar o arquivo (ou recarregar via *Apply External Changes* / Desktop Bridge antes de salvar).

Registro: 2026-08 · testado no Desktop

### 20.C — Sintoma de render: ler o que o Desktop gravou, não teorizar

**Regra:** coluna que some, cor errada ou visual vazio sem erro costumam vir de uma chave que o
Desktop reescreveu. Pedir que o Desktop **salve no estado quebrado** e ler o `visual.json` gravado.
Comparar com o arquivo escrito à mão, ou com um "precedente" de outro relatório, engana — o
precedente pode ter outra versão de container ou outro conjunto de objetos.

Registro: 2026-08 · observado, sem reprodução

### 20.D — Descobrir a propriedade pelo efeito (diff), não pelo nome da interface

**Regra:** quando o nome literal que a interface mostra não aparece no schema, **não concluir que a
configuração não existe**. A propriedade pode ter outro nome; o valor da interface pode ter outro
rótulo no JSON; e o **default nunca é gravado** pelo Desktop (por isso não aparece em arquivo
nenhum).

**Método:** marcar valores **diferentes** do mesmo ajuste em 2–3 visuais iguais pelo Desktop,
salvar e diffar os `visual.json`. O diff isola a propriedade e o enum na hora; remover os valores de
teste depois.

**Exemplo:** o "ajuste da imagem" do `cardVisual` é `image.fit` (`Fit | Stretch | Fill | Normal`);
`Normal` = "Center" da interface e é o default. Não confundir com `imageFit` (só em `fillCustom`, o
fundo do cartão) nem com `scaling` do recurso da imagem. "Horizontal gap" = `image.padding`.

Registro: 2026-08 · testado no Desktop

### 20.E — Deixar o Desktop gerar o artefato e diffar contra o que se escreveu à mão

**Regra:** a mensagem de erro do Desktop pode apontar para a camada errada (ver §6: erro "de
modelo" causado por recurso de imagem do relatório). Quando o isolamento arquivo a arquivo se
esgota, **parar**, pedir que o humano crie o objeto pelo Desktop e diffar o resultado contra o que
foi escrito à mão.

**Corolário:** não copiar metadado de projeto irmão por padrão — escrever só o mínimo. Propriedades
copiadas de outro projeto (como um `background` com campos que o Desktop não gravaria) são fonte de
erro enganoso.

Registro: 2026-09 · observado, sem reprodução

### 20.F — Testar variantes numa página de teste em vez de palpitar

**Regra:** quando a documentação e o comportamento real divergem (uma propriedade de tema, uma
âncora de wiki), não codificar a regra a partir da documentação nem do primeiro palpite. Montar um
artefato de teste com N variantes (uma página com vários formatos; visuais com valores distintos),
pedir que o humano confira no ambiente real, adotar o que funciona e **apagar** o artefato. A regra
escrita registra "conferido no render", não "segundo a documentação". O render é a autoridade.

Registro: 2026-10 · observado, sem reprodução

### 20.G — Nativo antes de customizado

**Regra:** antes de montar uma medida de texto ou um visual customizado para reproduzir um desenho,
procurar o recurso nativo. Concluir "não existe" sem procurar recurso novo do produto é erro
recorrente.

**Exemplo:** o rótulo "N (P%)" em barra parecia exigir medida de texto; saiu de recurso nativo
(`enableDetailDataLabel`, rótulo de detalhe).

**Diretriz que acompanha:** máximo de formatação nativa e padrão, mínimo de personalização — o tema
cuida do resto.

Registro: 2026-08 · observado, sem reprodução

### 20.H — `$schema` do container: levar a versão junto, não reescrever em massa

**Sintoma:** `PBIR_SCHEMA_VALIDATION_ERROR … additional properties (spaceAbovePlotArea)`. **Causa:**
propriedade que só existe a partir de `visualContainer` 2.11.0 colada num visual declarado 2.7/2.8.
**Correção:** ao copiar propriedade de um visual gravado pelo Desktop, **levar a versão do `$schema`
junto**.

**O que a versão governa e o que não governa.** O `$schema` `visualContainer/2.x.y` descreve só o
container. Os nomes em `visual.objects` vêm das *capabilities* do visual: não existe "versão mínima
que suporta" um objeto. Por isso: não reescrever `$schema` em massa (declara dialeto que o arquivo
não fala), e arquivo novo nasce na versão que o Desktop grava hoje. Versões mistas na mesma pasta
são normais (§9).

Registro: 2026-08 · testado no Desktop

---

## 21. Validação: o que o `validate` não prova

### 21.A — Validação diferencial

**Regra:** o `powerbi-report-author validate` é de uso **diferencial** — compara-se o diagnóstico
**antes × depois**, nunca se persegue "zero". Há erros pré-existentes em vários relatórios.

**Receita:**

1. antes de tocar: `powerbi-report-author validate <alvo> --format json > antes.json`;
2. depois: um script lê `data.errorCount`, `data.warningCount` e
   `data.diagnostics[<código>].items`, imprime as duas contagens e o **diff por código**; o esperado
   é "nenhuma diferença";
3. variante simples: `--format text` antes e depois, e `diff`.

**Quirks da CLI:** aceita a pasta `*.Report` ou o `.pbip`, **não** a raiz do projeto sem sufixo
(`REPORT_PATH_NOT_FOUND`); a sintaxe muda entre versões (`--path` virou argumento posicional);
relatório-filho sem modelo próprio valida pelo `.Report`; no PowerShell, se a CLI npm global não for
achada, recarregar o `PATH` de Machine+User.

Registro: 2026-08 · observado, sem reprodução

### 21.B — O que um `validate` limpo não prova

1. **Lê só a pasta `.Report`.** Mudança só no TMDL não deve mover os números do `validate`; se
   mover, é erro de edição (ex.: um campo usado por visual que sumiu). E `validate` limpo **não prova
   nada sobre o modelo**: não acusa ambiguidade de relacionamento, `queryGroup` faltando nem opção de
   conexão que trava o Desktop.
2. **Pula o schema PBIR** (§19.C): valor inventado em chave fechada passa.
3. **Visuais duplicados herdam os mesmos `name` de filtro** →
   `PBIR_FILTER_NAME_DUPLICATE_GLOBAL`. Renomear.
4. **Propriedade copiada** de visual do Desktop pode exigir `$schema` mais novo (§20.H).
5. **Manter a baseline com causa nomeada** para cada diagnóstico conhecido (CLI atrás do schema de
   tema; `Category` ausente em rosca e `azureMap` como falso positivo).

Registro: 2026-08 · observado, sem reprodução

### 21.C — Falso positivo só com precedente ou render

**Regra:** diagnóstico novo só é aceito como falso positivo com **precedente em produção** (o mesmo
diagnóstico existe num relatório que roda) ou **render conferido**. Sem isso, é erro.

A lista dos falsos positivos conhecidos por tipo de visual (rosca com só medidas, `azureMap` por
latitude/longitude, slicer hierárquico com dois campos em `Values`, propriedades renomeadas pelo
Desktop e ausentes do catálogo da CLI) fica no `SKILL.md` da skill `pbi-forge:report-visuals`. Um
`clusteredColumnChart` de medidas sem categoria não tem precedente: confirmar no render.

Registro: 2026-08 · observado, sem reprodução

### 21.D — Autoridade de schema e checklist ao adotar recurso novo do Power BI

**Regra:** quando duas fontes divergem, vale a que **renderiza**, não a que tem mais autoridade. O
schema publicado atrasa em relação ao Desktop (detalhes do tema em
[`theme-conventions.md`](theme-conventions.md)).

**Recurso novo** obriga revisar tudo o que se versiona contra definições da Microsoft:

1. schema do tema — há versão mais nova? declara o objeto? com que nome?
2. `$schema` dos `visual.json` (§20.H);
3. CLI validadora — versão no npm; catálogo embarcado atrasado → registrar o diagnóstico esperado
   para não virar caça a bug;
4. plugins externos — `claude plugin update <plugin>@<marketplace>` (sem o `@marketplace` não acha).

Registrar a conclusão mesmo quando for "não mexer". **Gate de render** antes de cortar versão do
tema. Técnica de medição: registrar o tema novo numa cópia, rodar o `validate` e restaurar o
original byte a byte.

Registro: 2026-08 · observado, sem reprodução

---

## 22. Trocar, inserir e reapontar campos em `visual.json`

### 22.A — Um campo aparece em até sete lugares

Trocar, inserir ou renomear um campo à mão esquece algum destes:

1. projeção — `field.Column.Property` (ou `Aggregation`/`Measure`);
2. `queryRef`;
3. `nativeQueryRef` e `displayName`;
4. `sortDefinition`;
5. `objects.columnWidth[].selector.metadata`;
6. `objects.columnFormatting[].selector.metadata` (e seletores de cor condicional);
7. `filterConfig.filters[].field`.

Mais os **bookmarks** que retratam a página (seção 23) e, em slicer, o filtro pré-selecionado
(seção 24.A).

Registro: 2026-08 · observado, sem reprodução

### 22.B — Seletores presos a campo que saiu da projeção

**Sintoma:** ao substituir o `queryState` inteiro, `sortDefinition` e `objects.dataPoint` continuam
apontando para as medidas antigas. Nem o `validate` nem uma auditoria por existência pegam, porque os
nomes existem no modelo.

**Regra de checagem:** todo `selector.metadata` e todo `sortDefinition` ⊆ projeções do visual
(comparar com o `queryRef` das projeções, que pode ser um alias legado).

Registro: 2026-08 · observado, sem reprodução

### 22.C — Reapontar campos por script

**Regra:** reapontar campos entre tabelas, ou trocar uma coluna, é trabalho de **script com JSON
estruturado**, não de edição manual nem de regex.

**Receita:**

1. montar o mapa coluna antiga → nova;
2. o script faz parse de cada `visual.json` **e** de cada `bookmark.json` e troca `Entity`/`Property`;
3. reescreve `queryRef`, inclusive agregados (`Sum(tabela.coluna)`), `selector.metadata` de regras
   de cor e filtros embutidos (inclusive filtro `Aggregation` salvo em bookmark);
4. três modos úteis: **trocar** (todos os pontos da seção 22.A), **inserir** (clona a projeção ao
   lado, idempotente, sem mexer em ordenação, filtro nem largura) e **rótulo** (só
   `nativeQueryRef`/`displayName`);
5. devolve contadores (`projecao`, `queryref`, `metadata`, `label`, `inserido`) que servem de
   "esperado" — `trocar` com `projecao: 1` e nada mais indica que não pegou ordenação nem filtro:
   parar;
6. conferir: `grep` pelo nome exato antigo = zero em troca, maior que zero em inserção; `validate`
   diferencial (§21.A); `git diff --name-only` contra a lista do que não deve mudar.

Coluna inserida entra sem largura. Agregação `Sum` sobre código que vira texto exige decisão.

Registro: 2026-08 · observado, sem reprodução

---

## 23. Bookmarks: o que não acompanha a edição

Complementa a seção 10.B (estrutura de bookmark e "bookmark não se reescreve sozinho").

### 23.A — Bookmark guarda o campo ou filtro antigo e falha em silêncio

**Sintoma:** aplicar um bookmark não faz o que fazia, sem erro. **Causa:** o estado salvo referencia
a coluna ou medida que o visual tinha quando o bookmark foi gravado — inclusive como filtro
avançado de cada visual. Trocar o campo de um slicer, excluir ou renomear medida usada em tooltip ou
filtro deixa o bookmark apontando para o antigo. **Correção:** ao trocar campo de slicer ou mexer em
medida usada em tooltip/filtro, atualizar **todos** os `.bookmark.json` que retratam a página.

Registro: 2026-09 · observado, sem reprodução

### 23.B — Limpar referência morta editando o arquivo, com trava de round-trip

**Técnica:** confirmar antes que cada `.bookmark.json` faz round-trip de JSON byte a byte (LF,
indentação 2, sem float longo). O que falhar a trava é **pulado** e tratado à mão. Remover só as
entradas de lista `byExpr` cuja expressão cita a medida excluída; conferir que o JSON continua
válido e que a contagem de pendências voltou à baseline.

Registro: 2026-08 · observado, sem reprodução

### 23.C — Ao remover slicer ou visual, limpar os bookmarks que o citam

Apagar um slicer deixa entradas nos bookmarks que o referenciam. Limpar essas entradas e **decidir o
`syncGroup`** dos slicers das outras páginas que sincronizavam com ele (seção 24.F).

Registro: 2026-08 · observado, sem reprodução

### 23.D — Variantes de visual empilhadas na mesma posição

**Sintoma:** o usuário vê, num gráfico, a medida de outro recorte; campo com nome técnico cru;
tooltip com medidas que não servem. **Causa:** as variantes por recorte foram empilhadas — vários
visuais com a mesma posição e o **mesmo `z`**, todos visíveis — e os bookmarks da página guardam só
estado de filtro, sem visibilidade de grupo. Nada separa as variantes; aparece o que o render puser
por cima. Costuma vir junto: categoria em colunas diferentes entre variantes (herança de cópia),
rótulo de campo inconsistente e medida de apoio de outro recorte no tooltip.

**Correção:** decidir o mecanismo **antes** de mover qualquer coisa — uma linha por recorte (cada
variante com seu `y`) ou um slot alternado por bookmark com visibilidade
(`visualContainerGroups`/`isHidden`, seção 10.B). **Auditoria:** procurar visuais com mesma posição
e mesmo `z` na página.

Registro: 2026-09 · observado, sem reprodução

### 23.E — Bookmark gerado à mão precisa de `visualContainers` vazio

**Sintoma:** bookmark gerado à mão é rejeitado. **Causa:** falta a propriedade obrigatória
`visualContainers` (mesmo vazia) em cada seção de `explorationState`. **Correção:** incluí-la.
Efeito colateral observado: o primeiro `--force` converteu posições inteiras em decimais (mesmo
valor).

Registro: 2026-09 · testado no Desktop

---

## 24. Slicers e filtros: estado, pré-seleção e Top N

### 24.A — Pré-seleção mora no slicer **e em cada bookmark**

O valor pré-selecionado fica em `visual.objects.general[0].properties.filter.filter.Where[0].Condition.In.Values`.
Cada slicer guarda o seu, sincronizado ou não, e **cada bookmark** que retrata a página também —
trocar a pré-seleção é trocar em todos.

**Sintoma "filtro abre vazio" / "pré-seleção sem o que selecionar":** causa frequente é um filtro de
visual oculto e travado (ex.: medida ≠ vazio) que esconde valores sem dado. É o primeiro lugar a
olhar.

Registro: 2026-09 · observado, sem reprodução

### 24.B — Estado salvo dentro do slicer: busca preenchida e hierarquia aberta

**Sintoma:** o usuário abre o painel com a lista de um slicer já filtrada (texto parcial salvo na
barra de busca), ou um slicer hierárquico abre expandido mostrando o 2º nível. **Causa:** o Desktop
salva o estado de busca e de expansão no `visual.json`. **Correção:** limpar a busca; marcar
`isCollapsed` no nível do slicer hierárquico. A busca salva também gera diagnóstico extra no
`validate`. Vale como item de auditoria antes de entregar.

Registro: 2026-10 · observado, sem reprodução

### 24.C — Slicer que só lista opções com dado (filtro "medida não vazia")

**Técnica:** uma medida de apoio `COUNTROWS(fato)` aplicada como **filtro de visual oculto e
travado** ("não está em branco") em cada slicer lista só membros com dado e substitui o
relacionamento bidirecional. O filtro é **invisível ao usuário**: registrar na documentação do
painel. Nome da medida, uma por fato, regras para slicer sincronizado e cuidados (toggle de parâmetro
de campo, slicer de data, conferir depois de limpar filtros): `dax-conventions.md` §6.14.

Registro: 2026-10 · observado, sem reprodução

### 24.D — Tirar um valor da lista do slicer sem filtrar a página

**Técnica:** para o slicer não oferecer um valor (ex.: "Não"), filtro de visual oculto e travado
`campo not in {valor}` no próprio slicer. A opção some da lista, mas **sem seleção a página continua
mostrando todos os valores** — o filtro restringe a lista, não a página. Se o slicer sincroniza com
outras páginas, tirá-lo do grupo de sincronização. Combinar com *help tooltip* no slicer (§18.D)
para explicar a limitação nas outras páginas.

Registro: 2026-11 · observado, sem reprodução

### 24.E — Slicer em cascata a partir de coluna derivada

Quando a dimensão não tem o nível pai, derivar no Power Query (ex.: o texto antes de " - " vira o
grupo) e montar um slicer em hierarquia grupo → item. O `validate` acusa `PBIR_ROLE_MAX_EXCEEDED`
nesse slicer — falso positivo conhecido (§21.C). A derivação no Power Query é paliativo: a
hierarquia certa vem da origem.

Registro: 2026-11 · observado, sem reprodução

### 24.F — Sincronização de slicers (`syncGroup`)

- **Onde mora:** dentro de `visual` (irmão de `drillFilterOtherVisuals`), com `groupName`,
  `fieldChanges` e `filterChanges`. Na **raiz** do `visual.json` o `validate` aceita e o Desktop
  **recusa abrir**.
- **O que sincroniza:** `groupName` é rótulo livre; sincronizam os slicers com nome **idêntico**.
  Um slicer sozinho no grupo não sincroniza nada — contar **quantas páginas** compartilham o nome;
  "`syncGroup` preenchido" não significa "sincronizado".
- **O que cada flag faz:** `filterChanges` = seleção; `fieldChanges` = troca de campo. Padrão: os
  dois `true`. Nomear pelo **papel** do filtro, não pela coluna.
- **Limites:** `syncGroup` só existe em slicer e **não cruza relatórios**.

Registro: 2026-08 · testado no Desktop

### 24.G — `filterConfig` é do Desktop; Top N sem corpo não filtra

**Regra:** o `visual.json` real ganha um `filterConfig` gerenciado pelo Desktop; não criar nem editar
essa seção à mão, com a exceção controlada do Top N.

**Sintoma:** um Top N aparece no painel de filtros e não limita nada (o gráfico mostra todas as
categorias). **Causa:** declarado em `filterConfig.filters` só com tipo e campo, **sem o objeto
`filter`** (a condição). **Correção:** copiar o bloco inteiro de um Top N que funciona e conferir
Top N em toda auditoria de visual.

Registro: 2026-08 · observado, sem reprodução

---

## 25. Páginas: visibilidade, ajuda, geração e cópia entre relatórios

### 25.A — Visibilidade de página

A página oculta se escreve com `"visibility": "HiddenInViewMode"` (§9). Quem **lê** arquivos antigos
precisa aceitar também a grafia legada `hiddenInViewMode: true`: um script que só lê a grafia legada
classifica página oculta como visível (seção 27.C).

Registro: 2026-10 · documentação Microsoft

### 25.B — Página normal marcada como dica de ferramenta por engano

**Sintoma:** a página principal se comporta como tooltip. **Causa:** `page.json` com
`"type": "Tooltip"` numa página de conteúdo. **Correção:** remover o `type` da página normal —
página normal é a **ausência** da chave `"type"`. **Auditoria:** página grande com `type: Tooltip` é
suspeita.

Registro: 2026-10 · testado no Desktop

### 25.C — Página de ajuda oculta, acessível pelo navegador de páginas

**Técnica:** página de FAQ/ajuda com `visibility: HiddenInViewMode` (some da barra de páginas) e um
navegador de páginas no cabeçalho configurado para mostrar páginas ocultas, de modo que ela só seja
alcançável por ele. No Embedded, conferir se a barra de páginas da plataforma fica redundante com o
navegador.

⚠ conferir no Desktop: a fonte cita uma chave `landingPageName` no `pages.json` para garantir a
página inicial certa; o schema de `pages.json` conhecido aqui só lista `pageOrder` e
`activePageName` (§2). Até haver prova, usar `activePageName`.

Registro: 2026-11 · observado, sem reprodução

### 25.D — Esqueleto de uma página gerada por script

Para gerar páginas por script (galeria, protótipo), o mínimo que o Desktop aceita:

- **Página de conteúdo:** `page.json` com `displayOption: "FitToWidth"`, `height`/`width`,
  `displayArea.verticalAlignment: "Top"` e `background` com `image` (`ResourcePackageItem` do SVG,
  `scaling: "Fit"`), cor `ThemeDataColor` `ColorId 0` com `Percent -0.1` e `transparency 0D`.
- **Página de tooltip:** `type: "Tooltip"`, `displayOption: "ActualSize"`,
  `visibility: "HiddenInViewMode"`, tamanho 480 × 320.
- **`pageNavigator` mínimo:** só `visualType` + `howCreated: "InsertVisualButton"`; a formatação vem
  do tema.
- **`pages.json`:** `pageOrder` e `activePageName`.
- O SVG de fundo é gerado da **mesma geometria** que posiciona os visuais (blocos brancos = onde os
  visuais encaixam, seção 4).

Registro: 2026-10 · testado no Desktop

### 25.E — Copiar uma página entre relatórios irmãos

**Regra:** quando os dois modelos têm as mesmas tabelas e colunas, a réplica é **cópia de arquivos
mais tratamento de ids**, não reescrita campo a campo.

**Receita:**

1. copiar a pasta da página (`page.json` + `visuals/*`); gerar id novo só onde houver colisão;
2. levantar tabelas, medidas e **colunas calculadas** que a página usa e o destino não tem (diff dos
   `measure.tmdl`) e copiá-las — sem elas o filtro de visual quebra; `lineageTag` que colide com uma
   medida existente ganha GUID novo;
3. o fundo SVG com texto do título em `path` traz o título do outro relatório (troca cirúrgica, na
   skill `pbi-forge:report-layout`); o SVG antigo fica órfão no `report.json`;
4. conferir a dimensão do SVG × tamanho da página (fundos trocados entre páginas se detectam assim).

**O que vem quebrado:**

- `pageNavigator` com estilo e tamanho do relatório de origem, e botões apontando para id de página
  e SVG que só existem na origem → refazer a partir dos visuais equivalentes do destino (§15);
- cartão de filtro nativo órfão apontando para campo de outra página;
- seletores de cor ainda no campo antigo (§7);
- `queryRef` com nome legado.

Réplica é "quase" total: conferir ponto a ponto o que **deve** diferir. Depois do primeiro achado,
varrer o relatório inteiro pelo mesmo padrão.

Registro: 2026-08 · observado, sem reprodução

### 25.F — Comparar dois relatórios para achar a divergência real

`diff -rq` das duas pastas `definition/`; classificar cada diferença:

- **ruído:** visibilidade de página (`HiddenInViewMode`), posição `y`, `isHidden`, zoom/centro de
  `azureMap` (estado de visualização);
- **conteúdo:** campo apontando para tabela diferente, coluna extra, `queryRef` agregado.

Bookmarks divergem quando referenciam visual que só existe num dos lados. Tabela "duplicada" com
nome estranho: comparar a consulta M e as colunas antes de concluir — e **não decidir sozinho** se
pode descartar.

Registro: 2026-08 · observado, sem reprodução

---

## 26. Interações, camadas e agrupamento na prática

### 26.A — Gerar `visualInteractions` em vez de editar entrada a entrada

**Regra:** para cada controle (slicer, botão, navegador) e seu alvo, gerar
`{"source", "target", "type": "NoFilter"}` para **todos os outros** visuais de dados e gravar o
`page.json.visualInteractions` inteiro. O gerador é **idempotente**: rodar de novo produz o mesmo
resultado.

**Ao apagar visuais**, **regenerar** a lista em vez de editar à mão — entrada órfã derruba a página
(§12). **Ao criar** um visual novo, regenerar também: ele precisa entrar no `NoFilter` dos botões
(§12).

Registro: 2026-09 · testado no Desktop

### 26.B — Ordem de leitura e camadas numa página inteira

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Complementa a seção 17 com a **numeração** que a casa usa:

- `tabOrder` segue a ordem de leitura num contador **global**: navegador de páginas 0, depois
  slicers, cards, charts;
- o `z` de topo dos grupos segue a mesma ordem, em faixas (ex.: 0/1000/2000/3000), e dentro de cada
  grupo cresce com `(y, x)` (§17.B);
- gráficos ficam **sempre agrupados**, nunca soltos;
- o grupo de indicadores se chama `cards`, não `kpis`.

Registro: 2026-10 · observado, sem reprodução

---

## 27. Ler PBIR (inventário, documentação, auditoria)

Regras para quem **lê** um relatório para extrair estrutura (inventário, documentação, auditoria),
não para quem edita. Cada uma já deu leitura errada em silêncio.

### 27.A — Onde moram os filtros de relatório e de página

- **Formato antigo:** `definition/filters.json` (relatório) e `pages/<id>/filters.json` (página).
- **Formato atual do PBIR:** `filterConfig` embutido em `report.json` e em `page.json`.

Um leitor tenta o antigo e cai no atual. Filtro de nível de relatório e "página ativa ao abrir"
(quando não é a primeira) são comportamentos que o usuário final **não enxerga** e explicam números:
vão para uma seção de informações relevantes do inventário.

### 27.B — Ordem das páginas e página ativa

A ordem oficial é `pages/pages.json` → `pageOrder` (lista de ids de pasta); a página ativa é
`activePageName`. Aceitar listas em `sections`/`pages`/`items` só para formatos antigos; sem ordem,
cair na ordem alfabética das pastas **com aviso**. O nome de uma página é o `displayName` do
`page.json`, **nunca** o texto de um textbox do canvas.

### 27.C — Página oculta e página de tooltip: ler as duas grafias

- **Oculta:** `visibility: "HiddenInViewMode"` **ou** a grafia legada `hiddenInViewMode: true`.
- **Tooltip:** `type: "Tooltip"` no `page.json`. Não existe `pageType` em PBIR atual; um leitor que
  procura `pageType` classifica a página de tooltip como oculta de suporte. Ler `type` e manter
  `pageType` só como fallback.

### 27.D — Título do visual: dois caminhos

1. `visual.visualContainerObjects.title[0].properties.text.expr.Literal.Value`;
2. (slicers antigos) `visual.objects.header[0].properties.text.expr.Literal.Value`.

O literal vem entre apóstrofos (`'Texto'`); limpar com `strip("'\"")`. Sem título → `(sem título)`,
grafia única. **Título dinâmico** (controlado por medida de texto) não aparece como `Literal`:
documentar com a parte variável entre colchetes e a linha "Título controlado por: `medida` — varia
conforme `tabela[campo]`".

### 27.E — Rótulo visível = `projections[].displayName`

O nome que o usuário lê em eixo, legenda, cabeçalho de coluna e tooltip mora em
`visual.query.queryState.<Role>.projections[N].displayName`. É a **única** fonte legítima do nome
legível; derivar o nome a partir da coluna ou da medida produz termo que não existe na tela.
`queryRef` e `nativeQueryRef` congelam o estado de criação da projeção e não acompanham rename (é
comum `nativeQueryRef: "Realizada"` ao lado de outro com nome técnico no mesmo gráfico). Slicer e
cartão normalmente não têm `displayName`: ali o texto visível é o título do visual. O modelo mantém
nomes técnicos em `snake_case` (§7). Vale também para quem edita: renomear campo para o cliente =
mudar `displayName`.

### 27.F — Medida × coluna e papel no visual

Em `queryState`, cada projeção tem `field` (ou `expr`) com:

- `Measure.Property` → métrica;
- `Column` (`Expression.SourceRef.Entity` + `Property`) → coluna;
- `HierarchyLevel` (`Expression.Expression.SourceRef.Entity`, `Expression.Property`, `Level`) →
  `tabela[hierarquia.nível]`.

Projeção com `active: false` é ignorada. Roles `Category`/`Rows` → eixo de categoria;
`Series`/`Legend` → legenda; demais roles → "eixos" (ex.: colunas de tabela). **Nunca** pôr a coluna
da legenda como medida do eixo de valores. O eixo de categoria vira "Eixo X" em colunas verticais e
"Eixo Y" em barras horizontais.

### 27.G — Posição absoluta soma a cadeia inteira de grupos

`position.x/y` de um visual dentro de grupo é **relativa ao grupo** (§4). Absoluta = soma das
posições de **toda** a cadeia de `parentGroupName` (grupos aninham: "charts" contém "group - <visual>").
Somar só o pai imediato deixa o visual na posição do subgrupo e quebra a ordem. Resolver
iterativamente (até 20 níveis) e imprimir a posição **absoluta**, sem arredondar.

### 27.H — Ordem de leitura: faixa de 50 px, nunca `tabOrder`

`faixa_y = round(abs_y / 50) * 50`; ordenar por `(faixa_y, abs_x)` agrupa visuais na mesma "linha" e
desempata da esquerda para a direita. **`tabOrder` não serve:** ele reflete camadas (`z`) — a camada
superior ganha `tabOrder` maior para os header icons ficarem alcançáveis (§13) — e portanto tem
ordem **invertida** em relação à posição na tela. O 50 é empírico; deve ser parâmetro.

### 27.I — Classificação de `visualType`

| Classe | `visualType` |
|---|---|
| Filtro | `slicer`, `advancedSlicerVisual` |
| Indicador | `cardVisual`, `card`, `multiRowCard`, `kpiVisual`, `scorecard` |
| Tabela | `tableEx`, `matrix`, `pivotTable` |
| Gráfico | colunas/barras (clustered, stacked, 100%), `lineChart`, `areaChart`, `stackedAreaChart`, `pieChart`, `funnel`, combos (`lineClusteredColumnComboChart`, `lineStackedColumnComboChart`), `treemap`, `map`, `azureMap`, `filledMap`, `ribbonChart`, `waterfallChart`, `scatterChart`, `bubbleChart`, `gauge` |
| Verificar caso a caso | `donutChart` (com coluna = gráfico; só medidas = indicador de proporção), `image` (com tooltip = informativo; senão decorativa), `textbox` (com `parentGroupName` = título de grupo; senão ignorar) |
| Ignorar | `actionButton`, `shape`, `basicShape`, `pageNavigator` |

Tipo desconhecido → **ignorado com motivo** (a lista de ignorados com motivo facilita a auditoria).
Visuais custom (`pbiviz`) e `listSlicer`/`textSlicer` novos entram na tabela quando aparecerem.

### 27.J — Container de grupo não é "unknown"; título de grupo

O `visual.json` de um grupo PBIR **não tem** chave `visual` — tem `visualGroup` (`displayName`,
`groupMode`). Um leitor que lê `visual.visualType` devolve `"unknown"` e polui a lista de ignorados.
Se `visualGroup` existe, classificar como **container**.

**Título de grupo:** prioridade 1 = `visualGroup.displayName` (o nome da camada no painel de
seleção); prioridade 2, que sobrescreve = o texto concatenado de um textbox com o mesmo
`parentGroupName` (`visual.objects.general[0].properties.paragraphs[].textRuns[].value`). Subgrupo =
container com `visualGroup` e `parentGroupName`.

### 27.K — Relação relatório → modelo: sempre do `definition.pbir`

**Regra:** nunca deduzir o modelo consumido pelo **nome** do relatório — o modelo pode ser de outro
projeto (relatórios-filhos de um modelo compartilhado, ver `pbi-forge:pbip-lifecycle`). A fonte da
verdade é `<id>.Report/definition.pbir` (lido com `utf-8-sig`) → `datasetReference.byPath.path`,
relativo à pasta do `.Report`, resolvido para a pasta `.SemanticModel`. Sem `byPath` (relatório
ligado a modelo no Serviço por `byConnection`) ou com a pasta ausente, o resultado é **nenhum**.

Catalogar a relação à parte é cópia que desatualiza: o `.pbir` muda sozinho quando alguém reaponta o
relatório. O contexto de modelo é gerado **uma vez por modelo** (nomeado pelo id do modelo) e o de
relatório registra qual modelo consome. "Ser modelo-base de outros" não implica "não documentar".

Registro: 2026-09 · observado, sem reprodução

---

## 28. Colaterais do save do Desktop e resíduos no commit

### 28.A — O save do Desktop regrava arquivos que a tarefa não pediu

**Sintoma:** um commit feito depois de reabrir no Desktop arrasta centenas de arquivos modificados.
**Causas e efeitos observados:**

1. um save pode regravar ~140 arquivos (subida de `$schema` dos visuais, `tabOrder`,
   `autoSizeColumnWidth`), e a árvore de trabalho pode mostrar mais de 100 arquivos modificados só
   por **fim de linha** (CRLF);
2. uma medida criada direto no TMDL é movida para o **fim da tabela** no save (diff de reordenação
   sem mudança real);
3. o Azure Map grava a câmera (`zoom`, `centerLatitude`, `centerLongitude`) do momento do save —
   restaurar ou reposicionar.

**Correção:** **separar commits por significado** (mudança pedida / enquadramento / normalização),
conferir a normalização **por conteúdo** contra o `HEAD` e reverter o que a tarefa não pediu. O que
muda no modelo a cada save (`compatibilityLevel`, `cultures`, `PBI_ResultType`) está em
[`desktop.md`](../skills/semantic-model/references/desktop.md).

Registro: 2026-11 · testado no Desktop

### 28.B — Resíduos do editor que vazam para o commit

A pasta `.SemanticModel/TMDLScripts/` guarda rascunhos do editor TMDL e vaza para o commit — remover
antes de entregar.

Registro: 2026-08 · observado, sem reprodução

---

## 29. Dicionário do `visual.json`

Para ler e escrever PBIR sem adivinhar. A lista abaixo é a anatomia de um `visual.json`; as lições
por tipo de visual ficam em `pbi-forge:report-visuals`.

### 29.A — Anatomia

- `$schema` (`visualContainer/2.x`) · `name` · `position` (`x`, `y`, `z`, `height`, `width`,
  `tabOrder`);
- `visual.visualType`;
- `visual.query.queryState.<Well>.projections[]`, cada uma com `field` (`Column`, `Measure` ou
  `Aggregation{Expression, Function}`), `queryRef` (`Ent.Prop` ou `Sum(Ent.Prop)`),
  `nativeQueryRef`, `displayName` e `active`;
- `visual.query.sortDefinition.sort[]` + `isDefaultSort`;
- `visual.objects` (formatação do gráfico) **×** `visual.visualContainerObjects` (a moldura: título,
  padding, borda, header, tooltip);
- `drillFilterOtherVisuals`, `parentGroupName`, `howCreated`;
- `filterConfig` (do Desktop, seção 24.G).

### 29.B — Literais

| Tipo | Forma |
|---|---|
| decimal | número com sufixo `D` (`10D`) |
| inteiro | número com sufixo `L` (`1L`) |
| texto | entre aspas simples **dentro** da string JSON (`"'Texto'"`) |
| cor fixa | `{"solid":{"color":{"expr":{"Literal":{"Value":"'#RRGGBB'"}}}}}` |
| cor do tema | `ThemeDataColor {ColorId, Percent}` (`ColorId` = índice + 2, §19.A) |
| agregação | `0` Sum, `3` Min (a interface chama de "Primeiro" em texto) — enum completo na seção 7 |
| comparação | `ComparisonKind` `0` igual, `2` maior-ou-igual |

### 29.C — Seletores em `objects`

- entrada **sem** `selector` = o padrão do objeto;
- `selector.metadata = "<queryRef>"` = só aquela medida ou coluna (ex.: rótulo e cor da linha `Y2`
  num combo);
- `selector.data[].dataViewWildcard.matchingOption`: `0` = valores, `1` = todos os itens/instâncias;
- `selector.id` = estado ou instância nomeada (`default`, `hover`, `press`, id de linha de
  analytics);
- `scopeId.Comparison` = um valor específico da série (compara string exata, §19.A).

Em treemap e mapa o Desktop gera uma segunda entrada com `dataViewWildcard 1` + `ThemeDataColor`:
manter como está.

Registro: 2026-08 · observado, sem reprodução

---

## 30. Páginas de conjuntos de dados diferentes no mesmo relatório

**Caso.** Mostrar duas organizações (ou dois clientes) num relatório interno de prova de conceito,
sem misturar os dados.

**Receita.**

1. Dimensões compartilhadas aceitam `org = p1 OR org = p2` (parâmetro novo); cada fato segue só o
   seu parâmetro.
2. Cada página leva **filtro de página** pela chave da organização.
3. Os slicers de uma família de páginas ficam **fora do grupo de sincronização** da outra; senão a
   seleção de uma esvazia a outra (§24.F).
4. Bloco de descrição em cada página: a organização, o que conferir e o limite da prova.
5. Fato com grão ponto × item: as medidas contam o ponto distinto (`DISTINCTCOUNT(point_id)`) para
   não inflar.

Registro: 2026-11 · observado, sem reprodução
