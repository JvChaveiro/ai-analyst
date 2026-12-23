---
name: report-layout
description: >
  Edita o LAYOUT de um relatório Power BI no formato PBIP/PBIR (pages.json, page.json,
  visual.json, report.json, StaticResources): operações de página
  (renomear, redimensionar para casar com o SVG de fundo, reordenar), trocar o fundo da
  página, encaixar visuais nos blocos (fundos brancos) de um SVG, reposicionar/redimensionar
  visuais e grupos, criar/copiar/apagar visuais, preparar ícones SVG. Use para pedidos como
  "ajustar o tamanho e o fundo da página", "reposicionar os gráficos conforme o SVG",
  "mover/redimensionar visual", "trocar a página X", "criar/copiar/apagar visual", "encaixar nos
  blocos", "ícone SVG". Cuida de ONDE os visuais ficam e da estrutura da página — o estilo de cada
  gráfico fica na skill pbi-forge:report-visuals.
---

# Skill: Layout / formatação de relatório Power BI (PBIP/PBIR)

Cobre as edições de **layout** no PBIP cru. Estrutura e significado dos campos: ver
`${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`. Para **ler antes e conferir depois**,
use a skill `pbi-forge:report-inspector`.

> Esta skill mexe nos arquivos. Sempre **inspecione antes**, **valide o JSON depois** e
> rode o `--checks` do inspetor no fim. O estilo/detalhe de cada gráfico não é aqui —
> é na skill `pbi-forge:report-visuals`.

## Fluxo geral

1. **Inspecionar** o relatório/página com `pbi-forge:report-inspector` (entender o que existe).
2. **Extrair os blocos** do SVG de fundo com `scripts/extract_svg_blocks.py` (pega x/y/tamanho).
3. **Editar** os arquivos conforme as operações abaixo.
4. **Validar** o JSON e **conferir** com o inspetor (`--page`, `--checks`).

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/report-layout/scripts/extract_svg_blocks.py" "<caminho>/fundo.svg"
```
Devolve o tamanho da página (viewBox) e a lista de blocos (x, y, largura, altura). Lê `<rect>` e
`<path>` brancos de comandos absolutos (o Figma exporta os cantos arredondados como `<path>`);
`<path>` com comando relativo gera `AVISO` e é pulado. Depois, conferir **nº de blocos = nº de
visuais previstos**.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O método de layout por SVG de fundo é uma **técnica opcional**, para quando o cliente entrega o
design em Figma; o que o arquivo esconde e as receitas de edição estão em
`${CLAUDE_PLUGIN_ROOT}/skills/report-layout/references/figma-svg-background.md`. Sem design em SVG,
gere o fundo com `pbi-forge:report-mockup` ou
posicione por grade, e valide no Desktop.

---

## A. Página (`page.json`)

- **Renomear:** mudar `displayName` (o `name`/id não muda). O botão de navegação usa o
  `displayName` automaticamente.
- **Redimensionar:** ajustar `width`/`height` para **casar com o viewBox do SVG** de fundo.
- **Reordenar:** mudar a ordem dos ids em `definition/pages/pages.json` → `pageOrder`.
- **Exibição:** `displayOption` (`FitToWidth` rola na vertical; `FitToPage` cabe inteira).

## B. Trocar o fundo da página

Três lugares precisam combinar (ver seção 6 do `pbip-conventions.md`):
1. **Arquivo** em `StaticResources/RegisteredResources/` — substituir o conteúdo do SVG
   (mesmo nome) **ou** copiar um novo arquivo.
2. **`page.json`** — em `objects.background…image`: o `ItemName` (arquivo registrado) e o
   rótulo `name → Value`.
3. **`report.json`** — `resourcePackages` → `RegisteredResources` → `items`: item com
   `name`/`path` = o `ItemName` e `type` `"Image"`.

Ajuste também o `width`/`height` da página ao novo SVG.
⚠️ Ao salvar, o Desktop pode re-registrar o arquivo com um código no nome — normal.
⚠️ **Fundo copiado de outro relatório traz o título dele:** o SVG do Figma tem o texto em `path`,
não em string. Antes de reaproveitar ou editar um fundo, ler
`${CLAUDE_PLUGIN_ROOT}/skills/report-layout/references/figma-svg-background.md`.
Ícones e fundos em SVG (cor, canvas, estático × medida DAX):
`${CLAUDE_PLUGIN_ROOT}/skills/report-layout/references/svg-icons.md`.

## C. Encaixar visuais pelo SVG

- Rode o extrator: cada bloco branco vira a `position` de um visual (`x`, `y`,
  `width`=largura, `height`=altura).
- Os primeiros blocos costumam ser cabeçalho e faixa de filtros — normalmente **não** se
  mexe neles (a não ser ajuste vertical combinado).
- **Coordenada só do SVG.** O PNG do design não compartilha a origem com ele; serve só para
  conferir a aparência.

## D. Reposicionar / redimensionar um visual

- Visual **avulso** (sem `parentGroupName`): basta editar `position` com o x/y/tamanho do bloco.
- Visual **dentro de um grupo**: o `position` é **relativo ao grupo**. Converta:
  `x_relativo = x_alvo_na_pagina − x_da_origem_do_grupo` (idem para y).
  Ex.: bloco em (785, 1138); grupo em (24, 202) → `position` do filho = (761, 936).
- Confira a posição absoluta resultante com o inspetor (`--page`).

## E. Grupos de visuais

- **Mover o grupo** (mudar `x`/`y` do grupo): arrasta todos os filhos juntos, sem mexer no interior.
- **Ajustar o tamanho do grupo** (`width`/`height` no JSON): **não** estica os filhos —
  serve só como caixa que os contém. Aumente se os filhos passarem do limite.
- **Mover só a posição** de um subgrupo (ex.: mapa, sobreposições): mude o `x`/`y` dele e
  deixe o interior intacto.
- **Adicionar um visual a um grupo:** no `visual.json` do visual, defina
  `"parentGroupName": "<id-do-grupo>"` e use `position` **relativa** ao grupo (seção D).

## F0. Criar um relatório do zero

Partir do template em branco do plugin, `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`
(`blank_report.pbip` + `.Report/` + `.SemanticModel/`):
**copiar** para o destino e renomear — nunca editar o template no lugar. Antes de copiar, rodar

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/report-layout/scripts/check_template_version.py" "<pasta com projetos PBIP de referência>"
```

A pasta é onde estão os relatórios já salvos pelo Desktop atual (por exemplo `clients/<nome>/`).
Código 2 = caminho errado (corrigir e rodar de novo). Se sair `AVISO` (template mais antigo que algum
relatório em uso), avisar o usuário e indicar a receita de recriação em
`${CLAUDE_PLUGIN_ROOT}/templates/blank-report/VERSION.md`.

## F. Criar um visual

Crie a pasta `visuals/<novo-id>/visual.json`. Estrutura mínima válida:
- `name` = id hex de 20 caracteres (gere: `python -c "import secrets;print(secrets.token_hex(10))"`);
- `position` (x/y/tamanho — do bloco do SVG);
- `visual.visualType` + `visual.query.queryState` (wells e campos — ver `pbip-conventions.md`);
- `visualContainerObjects.title` com o texto;
- `drillFilterOtherVisuals: true`.

Notas:
- Para o **estilo** correto de cada tipo, use a skill `pbi-forge:report-visuals` (ela traz o template
  completo). Como o **tema** cobre o estilo, um visual novo pode ser enxuto.
- Medida base combinada do projeto (quando a modelagem vem depois): `measure[sales__sum]`.
- **Nome exibido ao cliente:** ajuste `displayName` (e `nativeQueryRef`) do campo
  (ex.: `dim_region[region_name]` → "Região").
- Para colocar no grupo, use `parentGroupName` + posição relativa (seção E).

## G. Copiar um visual de outra página

- Copie o `visual.json` de origem para `visuals/<novo-id>/` e troque o `name` pelo novo id.
- Se a origem estava em grupo e o destino não, **remova** `parentGroupName` (ou ajuste para
  o grupo do destino) e recalcule a `position`.
- Reposicione (seção D) e ajuste o `title`. Mantém os campos/medidas da origem.

## H. Apagar um visual ou grupo

- Apague a pasta `visuals/<id>/`.
- Ao apagar um **grupo**, apague também os filhos (que têm `parentGroupName` = o grupo),
  ou reaponte-os antes. Confira com o `--checks` (grupo vazio / fora da página).
- Ao apagar um visual, remova também as referências a ele em `page.json` → `visualInteractions[]`
  (como `source` ou `target`) e os snapshots em bookmarks, para não deixar referência órfã.

## I. Alternância de visões (botões / abas que trocam o que aparece)

Três formas — **a escolha é pela diferença entre as visões** (detalhe e peças técnicas em
`pbip-conventions.md`, seção 10):

- **Só o campo muda** (dimensão/medida), mesmo tipo de visual → **field parameter**
  (`advancedSlicerVisual` + tabela de field parameter; a projeção do well ganha `fieldParameters`).
  Padrão: menos manutenção e um botão pode controlar **vários** gráficos. Ex.: "Vendas por Unidade".
- **Visuais diferentes** (tipo/medidas/layout/quantidade), opção **"total/sem quebra"**, ou trocar
  **vários gráficos de um bloco** de uma vez → **bookmark navigator (abas)** (grupos com `isHidden`
  + `bookmarkNavigator` + bookmarks com `visualContainerGroups` + `bookmarks.json`). Ex.: bloco
  "Região/Tipo de cliente". ⚠️ Valide o toggle no Desktop depois (bookmark é frágil de escrever à mão).
- **A mesma medida recortada por um seletor** (ex.: tipo de cliente → Todos/Varejo/Atacado) →
  **grupo de cálculo** (objeto de modelagem TMDL com `calculationItem`s em `SELECTEDMEASURE()`; ordem =
  ordem física dos blocos no `.tmdl`; slicer na coluna do nome, isolado com `NoFilter` como o field
  parameter). Mais enxuto quando muda só o *recorte* da medida. Ex.: "Vendas por Categoria".

---

## Cuidados (sempre)

- **UTF-8:** títulos com acento devem ficar legíveis no arquivo.
- **Validar JSON** de tudo que mexeu antes de declarar pronto.
- **Conferir** com `pbi-forge:report-inspector` (`--page` e `--checks`).
- **Não alterar elementos fora do pedido.** Navegador de páginas, cartão de "última atualização" e
  segmentações só mudam além do combinado quando o usuário pedir; em geral, só ajuste vertical
  neles.
- **Filtro/botão de um gráfico → no mesmo grupo do gráfico** (pbip-conventions §11).
- **`visualInteractions` (pbip-conventions §12):** ao **apagar** um visual, remova as entradas
  que o citam (órfã = render quebra); ao **criar** um gráfico/navigator novo, inclua-o no `NoFilter`
  do botão de field parameter / navigator (senão o render quebra com `getRelationship`); slicer que
  filtra só um gráfico precisa de `NoFilter` para todos os outros.
- **Ordem de camadas (`z`) × header icons (pbip-conventions §13 e §17.B):** o `z` cresce junto com
  `(y, x)` dentro do mesmo pai: o visual mais abaixo (ou, em empate de `y`, mais à direita) tem o
  `z` maior, para não cobrir os header icons do de cima. Irmãos de mesmo retângulo não têm ordem.
- **Editar com o Desktop fechado, ou aberto com o projeto salvo.** Aberto: o humano aplica pelo
  botão de mudanças externas e só depois salva (`semantic-model/references/desktop.md` §2).
  Título/subtítulo ficam em `visualContainerObjects`, não em `visual.objects`.

## Relacionado

- `pbip-conventions.md` — estrutura do PBIP/PBIR.
- `pbi-forge:report-inspector` — leitura/auditoria (use antes e depois).
- `pbi-forge:report-visuals` — criação de cada tipo de visual (estilo completo).
