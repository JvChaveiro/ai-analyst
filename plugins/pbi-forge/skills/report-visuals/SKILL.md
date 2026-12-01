---
name: report-visuals
description: >-
  Cria e edita visuais de relatórios Power BI (PBIP/PBIR, arquivos visual.json) com o
  tema default_theme aplicado —
  gráficos de barras, colunas, linhas, área (incl. empilhados e 100%), combinados,
  pizza, rosca, treemap, funil, dispersão, cartões, tabelas, matrizes, segmentações
  (slicers), botões de ação, mapas Azure, caixas de texto, imagens, help tooltips, linhas de análise (analytics) e small multiples.
  Use sempre que o usuário pedir para criar, adicionar ou estilizar um visual,
  gráfico, cartão ou segmentação em um relatório PBIP. Gatilhos: "criar gráfico",
  "adicionar visual", "novo cartão", "slicer", "segmentação", "tabela", "matriz",
  "mapa", "botão", "caixa de texto", "imagem", "help tooltip", "linha de tendência",
  "linha de média", "small multiples", "múltiplos pequenos", "create chart", "add visual".
---

# report-visuals — Visuais Power BI com o `default_theme`

Skill única para criação de visuais em relatórios PBIP/PBIR com o tema `default_theme`
(`${CLAUDE_PLUGIN_ROOT}/themes/default_theme.json`). Cada visual tem um arquivo de referência com
objetivo, pré-requisitos, tokens e ordem de criação dos arquivos, além de templates parametrizados.

**Divisão de trabalho:** o **tema carrega a formatação**, o **template carrega o conteúdo** (campos,
posição, texto). Por isso o template de um visual novo traz só o que é por instância e o resto herda
do tema (ver "Conteúdo × formatação" abaixo).

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

As seções marcadas com o selo acima descrevem valores do estilo da casa (cores, tamanhos, padrões de
componente). Um cliente com tema ou convenção própria troca esses valores; o **mecanismo** descrito
(onde a propriedade mora, a armadilha, o sintoma) é fato da ferramenta e não muda.
Índice: `conventions/house-style.md` (gerado pelo núcleo do plugin).

## Roteamento

Identifique o visual pedido e leia **apenas** o reference correspondente antes de editar:

| Visual | Reference | Templates |
|---|---|---|
| Barras clusterizadas (`clusteredBarChart`) | [bar-chart.md](references/bar-chart.md) | `templates/bar-chart/` |
| Barras empilhadas (`barChart`) | [stacked-bar-chart.md](references/stacked-bar-chart.md) | `templates/stacked-bar-chart/` |
| Barras 100% empilhadas (`hundredPercentStackedBarChart`) | [100-stacked-bar-chart.md](references/100-stacked-bar-chart.md) | `templates/100-stacked-bar-chart/` |
| Colunas clusterizadas (`clusteredColumnChart`) | [column-chart.md](references/column-chart.md) | `templates/column-chart/` |
| Colunas empilhadas (`columnChart`) | [stacked-column-chart.md](references/stacked-column-chart.md) | `templates/stacked-column-chart/` |
| Colunas 100% empilhadas (`hundredPercentStackedColumnChart`) | [100-stacked-column-chart.md](references/100-stacked-column-chart.md) | `templates/100-stacked-column-chart/` |
| Linhas (`lineChart`) | [line-chart.md](references/line-chart.md) | `templates/line-chart/` |
| Área (`areaChart`) | [area-chart.md](references/area-chart.md) | `templates/area-chart/` |
| Área empilhada (`stackedAreaChart`) | [stacked-area-chart.md](references/stacked-area-chart.md) | `templates/stacked-area-chart/` |
| Área 100% empilhada (`hundredPercentStackedAreaChart`) | [100-stacked-area-chart.md](references/100-stacked-area-chart.md) | `templates/100-stacked-area-chart/` |
| Linhas e colunas empilhadas (`lineStackedColumnComboChart`) | [line-and-stacked-column-chart.md](references/line-and-stacked-column-chart.md) | `templates/line-and-stacked-column-chart/` |
| Linhas e colunas clusterizadas (`lineClusteredColumnComboChart`) | [line-and-clustered-column-chart.md](references/line-and-clustered-column-chart.md) | `templates/line-and-clustered-column-chart/` |
| Pizza (`pieChart`) | [pie-chart.md](references/pie-chart.md) | `templates/pie-chart/` |
| Rosca (`donutChart`) | [donut-chart.md](references/donut-chart.md) | `templates/donut-chart/` |
| Mapa de árvore (`treemap`) | [treemap-chart.md](references/treemap-chart.md) | `templates/treemap-chart/` |
| Funil (`funnel`) | [funnel-chart.md](references/funnel-chart.md) | `templates/funnel-chart/` |
| Cartão (`cardVisual`) | [card-visual.md](references/card-visual.md) | `templates/card-visual/` |
| Cartão de múltiplas linhas (`multiRowCard`, legado) | [multi-row-card.md](references/multi-row-card.md) | `templates/multi-row-card/` |
| Tabela (`tableEx`) | [table-visual.md](references/table-visual.md) | `templates/table-visual/` |
| Tabela matriz (`pivotTable`) | [pivot-table.md](references/pivot-table.md) | `templates/pivot-table/` |
| Segmentação de dados (`slicer`) | [slicer.md](references/slicer.md) | `templates/slicer/` |
| Slicer avançado / botões (`advancedSlicerVisual`) | [advanced-slicer.md](references/advanced-slicer.md) | `templates/advanced-slicer/` |
| Botão de ação (`actionButton`) | [action-button.md](references/action-button.md) | `templates/action-button/` |
| Dispersão (`scatterChart`) | [scatter-chart.md](references/scatter-chart.md) | `templates/scatter-chart/` |
| Mapa Azure (`azureMap`) | [azure-map.md](references/azure-map.md) | `templates/azure-map/` |
| Caixa de texto (`textbox`) | [text-box.md](references/text-box.md) | `templates/text-box/` |
| Imagem (`image`) | [image.md](references/image.md) | `templates/image/` |
| Help tooltip (edita `visualHeaderTooltip` de um visual existente) | [help-tooltip.md](references/help-tooltip.md) | `templates/help-tooltip/` |
| Linhas de análise — tendência, média, mín/máx, mediana, constante, previsão (edita visual cartesiano existente) | [analytics.md](references/analytics.md) | `templates/analytics/` |
| Small multiples (edita visual cartesiano existente) | [small-multiples.md](references/small-multiples.md) | `templates/small-multiples/` |

Os "visuais de ferramenta" (help tooltip, analytics, small multiples) **editam** um visual que já
existe: trazem só blocos JSON para colar nele.

Visual que não está na tabela: ver "Cobrir um tipo de visual novo" abaixo.

## Workflow

1. Ler o reference do visual em `references/<visual>.md`.
2. Preencher os tokens `<TOKEN_NAME>` do template em `templates/<visual>/` conforme o reference.
   Os tokens são `<UPPER_SNAKE>` (posição, entidade, propriedade, ids). O `name` do visual e a pasta
   em `visuals/` são o mesmo id hex de 20 caracteres
   (`python -c "import secrets;print(secrets.token_hex(10))"`). Token que entra dentro de literal de
   texto já vem com aspas simples (`'Texto'`). Grupo opcional (`parentGroupName`) sai do JSON quando
   o visual não está em grupo.
3. Criar os arquivos na estrutura PBIP seguindo `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`
   (registrar página em `pages.json`, ids únicos, `$schema` copiado de arquivo irmão).
4. **Validar:** `powerbi-report-author validate "<caminho do .Report>"` — **uso diferencial**: nenhum
   diagnóstico novo em relação ao estado anterior do relatório. Ver "Falsos positivos do `validate`".
5. Se o Power BI Desktop estiver aberto com o Desktop Bridge habilitado, verificar a
   renderização: `powerbi-desktop status` → `reload --pid <pid>` →
   `screenshot <page-id> --pid <pid> --output <arquivo>`.
   Sem o Bridge, o humano aplica pelo botão de mudanças externas do Desktop, que também lê o
   `visual.json` (`${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/desktop.md` §2).
6. Mudança nesta skill é testada numa cópia do template
   `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/` ou na galeria `showcase/` da raiz do repositório,
   antes de ir para o repositório.

## Regras

- **Nunca criar visuais legados:** `card`, `multiRowCard`, `table`, `matrix`, `map`,
  `filledMap`. Usar `cardVisual`, `tableEx`, `pivotTable`, `azureMap`. O reference
  `multi-row-card.md` existe apenas para manutenção de painéis antigos (a Microsoft descontinuou o
  visual; o substituto é um `cardVisual` multi-valor). Vale também ao **copiar de um painel irmão**:
  se ele usa `card`, o visual novo nasce `cardVisual` — o `validate` não acusa o legado. Migrar
  painéis existentes é decisão por cliente: como o `validate` não acusa nada, o ganho é de
  padronização e pesa contra o custo de conferência visual; a alternativa é converter só quando o
  relatório já vai ser alterado por outro motivo. Converter `card` em `cardVisual` por script troca
  `visualType`, a role `Fields` por `Data` e descarta os `objects` legados que o tema cobre; trocar
  `visualType` não toca o `logicalId`.

  Registro: 2026-10 · observado, sem reprodução
- **Sintoma de render (coluna que some, cor errada, visual vazio):** antes de teorizar, pedir ao
  humano que salve no estado quebrado e ler o `visual.json` que o **Desktop** gravou. Comparar com o
  arquivo escrito à mão ou com um precedente engana: a causa costuma ser uma chave que o Desktop
  reescreveu.

  Registro: 2026-10 · observado, sem reprodução
- **O Desktop é a autoridade.** Nem "validou contra o schema" nem "está no tema" provam o que
  renderiza. A ordem de confiança é: schema publicado < schema embarcado no Desktop < render do
  Desktop. Em dúvida sobre roles, propriedades ou enums, a fonte para consulta é a CLI:
  `powerbi-report-author catalog describe <tipo>` e
  `powerbi-report-author formatting list-objects <tipo>`.
- Preservar o `$schema` existente de todo arquivo PBIR; nunca inventar versões.
- Editar JSON sempre por parse/serialize ou match exato — nunca regex em PBIR.
- Para múltiplos KPIs relacionados, preferir **um** `cardVisual` multi-valor a vários cartões
  separados: menos visuais no painel de seleção e um só alinhamento. Exceção: com ícone por bloco,
  um cartão por bloco ([card-visual.md](references/card-visual.md)).
- **Não ler `filterConfig` como obrigação da skill.** O `visual.json` real ganha um `filterConfig`
  gerenciado pelo Desktop; a skill não cria nem edita essa seção. Exceção controlada: o Top N
  ([column-chart.md](references/column-chart.md)).
- Sem BOM: todo arquivo do projeto é UTF-8 **sem** BOM (o leitor PBIP rejeita BOM). Quem copia à mão
  um template salvo com BOM impede a abertura do relatório. Os templates desta skill já vêm sem BOM.
- Campo trocado, inserido ou renomeado em `visual.json` aparece em vários lugares (projeção,
  `queryRef`, `nativeQueryRef`/`displayName`, `sortDefinition`, `columnWidth`/`columnFormatting`
  por `selector.metadata`, `filterConfig`). Edição de campo por script e o cuidado com `queryRef`
  obsoleto estão em `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`.

## Conteúdo × formatação

O template traz **só conteúdo**: `query`, projeções, `sortDefinition`, filtros, formatação ligada a
dado (regra condicional, cor por medida, `$id` por estado), texto de título e tokens. Tudo o mais
mora no tema. **Duplicata no visual faz o visual parar de acompanhar o tema quando ele evolui.**
Sinal de defeito: formatação no `visual.json` de um cartão ou de uma rosca é algo copiado de um
visual antigo.

Critério para decidir o que vai no tema:
- **Default cuja falha é visível vence default cuja falha é silenciosa.** Exemplo: `title.show: true`
  no tema — visual sem título passa a mostrar o nome da medida e o autor corrige na hora. Já o "?" do
  help tooltip fica desligado no `*` e ligado só nos visuais de dado: ligado em tudo, ele apareceria
  em centenas de visuais decorativos sem que ninguém notasse.
- **Decisão de usar é conteúdo; formatação do que se decidiu usar é do tema.** Exemplo: ligar o
  detalhe do rótulo de referência é escolha da instância (`show` no visual); a cor e o tamanho dele
  ficam no tema.
- Seletor `$id: "default"` no tema vale para **toda** instância daquele objeto: ligar algo ali faz
  a coisa nascer em todos os visuais.
- **Nativo antes de customizado.** Antes de concluir que um recurso "não existe" (rótulo "valor
  (percentual)", valor central da rosca), procurar o recurso novo do produto. Formatação nativa vence
  medida de texto e visual sobreposto.

Registro: 2026-08 · observado, sem reprodução

## Wells (papéis de dados) por tipo de visual

| Visual | Wells |
|---|---|
| Barras e colunas | `Category` + `Y` (+ `Series`) |
| Área e área empilhada | `Category` + `Y`, **sem** a chave `Series` |
| Linha | `Category` + `Y`, com `"Series": {"projections": []}` explícito |
| 100% de barras/colunas | usa `Series`; o 100% de área **não** |
| Combos | `Y` (colunas) + `Y2` (linha) |
| Treemap | `Group` + `Values` |
| Pizza e rosca | `Category` + `Y` |
| Funil | `Category` + `Values` |
| Dispersão | `Category` (detalhe) + `X` + `Y` (+ `Size`, + `Series`) |
| `cardVisual` | `Data` |
| `tableEx` | `Values` |
| `pivotTable` | `Rows` + `Values` |
| Slicer | `Values` |
| Small multiples | `SmallMultiples` |
| `azureMap` | `Category` + `Size` (+ `Series`), ou `X`/`Y` (lat/long) — ver [azure-map.md](references/azure-map.md) |

Ordenação: categorias por valor decrescente; série temporal por `Category` crescente; dispersão sem
`sortDefinition`.

## Irmãos de visual: o que muda de um para outro

Gerar um tipo a partir de outro é seguro quando se sabe o que difere:

- barra × coluna: a orientação (a coluna inclui `legend` e `zoom`);
- empilhado × 100%: `visualType`, rótulos `InsideCenter`, legenda `show`/`showGradientLegend` e `zoom`;
- linha × área: `visualType`, `lineStyles.areaShow: true` e a ausência de `Series`;
- área × área empilhada × área 100%: só o `visualType`;
- pizza × rosca: `visualType` e `slices.innerRadiusRatio` (só a rosca);
- combo empilhado × clusterizado: `totals`, só no empilhado.

## Falsos positivos do `validate`

O `powerbi-report-author validate` valida contra um catálogo que pode estar atrasado em relação ao
Desktop. No uso diferencial, os casos abaixo contam como esperados (não "consertar"). Regra para
aceitar um diagnóstico novo como falso positivo: precedente num relatório que roda em produção **ou**
render conferido no Desktop. Reverificar quando a CLI atualizar.

| Diagnóstico | Quando | Por quê | Onde |
|---|---|---|---|
| `PBIR_FORMATTING_PROP_UNKNOWN` (instância) e `PBIR_THEME_VISUAL_PROP_UNKNOWN` (tema) | `value.fontSize`, `value.bold`, `value.labelDisplayUnits` no miolo da rosca | a CLI conhece os nomes antigos (`valueFontSize`…); o Desktop renomeou | [donut-chart.md](references/donut-chart.md) |
| `PBIR_ROLE_MAX_EXCEEDED` ("max is 1") | slicer hierárquico com 2 campos em `Values` | o Desktop grava e renderiza (2º nível em `visual.expansionStates`) | [slicer.md](references/slicer.md) |
| `PBIR_ROLE_REQUIRED_MISSING` ("Category") | `donutChart` só com medidas no `Y`; `azureMap` por lat/long | o visual renderiza; o diagnóstico é permanente | [donut-chart.md](references/donut-chart.md), [azure-map.md](references/azure-map.md) |

Limites: o `validate` não acusa visual legado, não confere o `$schema` dos arquivos copiados nem
prova que uma propriedade renderiza. O Desktop manda.

## Armadilhas transversais

- **Editar `visual.json` com o projeto aberto no Desktop é perdido.** Sintoma: a edição some sem
  aviso. Causa: o Desktop grava por cima o estado que tem em memória ao salvar. Correção: limpar
  override pelo painel do Desktop, ou fechar o projeto antes de editar o arquivo (ou recarregar por
  *Apply External Changes*/Bridge antes de salvar).

  Registro: 2026-08 · observado, sem reprodução
- **Copiar propriedade de um visual gravado pelo Desktop leva o `$schema` junto.** Sintoma:
  `PBIR_SCHEMA_VALIDATION_ERROR … additional properties (spaceAbovePlotArea)`. Causa: propriedade
  que só existe a partir do `visualContainer` 2.11.0 colada num visual declarado 2.7/2.8. Correção:
  levar a versão do `$schema` do visual de origem.

  Registro: 2026-08 · observado, sem reprodução
- **A versão do container não governa os objetos de formatação.** Quais objetos existem (ex.:
  `centerValue`) vem das *capabilities* do visual, não do `visualContainer/2.x.0`. Misturar versões
  entre visuais é normal. O que a versão governa é o que o **validador** aceita no container
  (ponto acima).

  Registro: 2026-08 · observado, sem reprodução
- **"Redefinir para o padrão" limpa o card inteiro do painel e leva o conteúdo junto** (ex.: a
  medida ligada ao miolo da rosca). Formatação certa, número errado, e nada acusa. Conferir o
  conteúdo depois de resetar ([donut-chart.md](references/donut-chart.md)).

  Registro: 2026-08 · observado, sem reprodução
- **Borda arredondada só aparece com a borda ligada.** Sintoma: `radius` da borda configurado e os
  cantos continuam retos. Causa: o raio só é desenhado com a borda ligada. Correção: ligar a borda
  com a mesma cor do fundo do visual — o canto arredonda e a borda some visualmente.

  Registro: 2026-11 · observado, sem reprodução
- **A fonte renderiza com métrica diferente fora do Desktop.** Sintoma: título centralizado no
  Desktop aparece deslocado no Serviço ou num portal *Embedded*. Causa: a plataforma de destino
  renderiza a fonte com outra métrica. Correção: ajuste fino de padding conferido **no destino
  final**, não só no Desktop.

  Registro: 2026-10 · observado, sem reprodução
- **Estado salvo dentro do visual vai junto para o leitor** (busca de slicer preenchida, hierarquia
  aberta, pré-seleção): ver [slicer.md](references/slicer.md).
- **Variantes empilhadas na mesma posição, bookmark que guarda campo antigo, página de ajuda oculta**
  e demais armadilhas de estrutura de página: `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`.
- **`+ 0` em medida usada em tabela/matriz** e coluna física × medida em listagem:
  `${CLAUDE_PLUGIN_ROOT}/conventions/dax-conventions.md` §6 (ver [table-visual.md](references/table-visual.md)).

## Método do gabarito: descobrir a propriedade pelo efeito

Para saber quais propriedades produzem um desenho: formatar um visual à mão no Desktop (o
**gabarito**), fazer uma cópia "redefinida para o padrão" e **diffar** os dois `visual.json`. O diff é
a lista de propriedades. Depois de subir ao tema, verificar que a cópia redefinida ficou **idêntica**
ao gabarito sem nada escrito à mão — é equivalente a criar o visual do zero para testar o tema, e
vale para qualquer visual. Ver também [advanced-slicer.md](references/advanced-slicer.md).

## Cobrir um tipo de visual novo

Receita para acrescentar um visual que a tabela de roteamento não tem:

1. **Tema:** bloco do tipo em `${CLAUDE_PLUGIN_ROOT}/themes/default_theme.json`, com nomes de
   propriedade do `reportThemeSchema` (`definitions.visual-<tipo>`), na ordem do arquivo de tema
   (`*` → navegação/controle → gráficos → cartões → mapas → controle → decoração → tabelas; ver
   `${CLAUDE_PLUGIN_ROOT}/conventions/theme-conventions.md`).
2. **Template:** `templates/<visual>/` com tokens `<TOKEN_NAME>` **só** para o que é por instância; o
   resto herda do tema. Dado de exemplo sempre fictício.
3. **Reference:** `references/<visual>.md` com objetivo, pré-requisitos, "o que o tema cobre",
   tokens, arquivo a criar, validação e armadilhas, e uma linha na tabela de roteamento.
4. **"Pista visual de reconhecimento":** quando o visual se reconhece num mockup (fileira de botões
   retangulares com estado selecionado = `advancedSlicerVisual`, não dropdown), escrever essa pista
   no topo do reference.
5. **Teste:** numa cópia do `blank-report` ou na galeria; mais um **smoke test de disparo** com um
   agente de contexto limpo ("crie um gráfico de barras") seguido de `validate`.
6. Se a skill passa a cobrir variantes dominantes de um visual (ex.: `actionButton` e seus três tipos
   de ação), cada variante vira um template próprio.

## Conflitos entre fontes, ainda sem prova de render

Estes pontos aparecem com versões diferentes nos registros de origem e **nenhuma** tem prova de render
anotada. Os references descrevem as duas formas, marcadas `⚠ conferir no Desktop`; quem confirmar
uma delas no Desktop apaga a outra e a marca:

- **`azureMap` por lat/long:** poços `Latitude`/`Longitude` vazios e `queryRef` agregado × só `X`/`Y`
  com `entidade.coluna` ([azure-map.md](references/azure-map.md)).
- **`advancedSlicerVisual` como fileira de botões:** `rowCount`/`columnCount` ×
  `orientation`/`maxTiles`/`cellPadding` ([advanced-slicer.md](references/advanced-slicer.md)).
- **Tabela com cor de status:** a linha inteira × só a coluna de status
  ([table-visual.md](references/table-visual.md)).
- **Versão mínima do container para `visualHeaderTooltip`** ([help-tooltip.md](references/help-tooltip.md)).
