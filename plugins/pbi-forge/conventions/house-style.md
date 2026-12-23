# Estilo da casa — índice

**Regra de precedência.** Seção ou item com o selo
`> **Estilo da casa** — convenção do cliente, quando houver, prevalece.` é **escolha**, não fato
da ferramenta. Convenção do cliente, quando existir (registrada em `clients/<nome>/NOTES.md`),
prevalece sobre ela. Seção **sem** o selo descreve comportamento do Power BI, do Desktop, do DAX
ou do schema, e **não tem exceção por cliente**. Sem convenção do cliente, vale o estilo da casa.

No auditor, a mesma separação: checagem de fato é sempre ligada; checagem de estilo é ligável
por configuração (`skills/report-inspector/scripts/audit-config.default.json`, sobreposta por
`--config clients/<nome>/<config>.json`).

O índice lista os **100 selos** do plugin, um por seção ou item (as referências de gráfico que
repetem a mesma seção entram numa linha só). Ao acrescentar ou retirar um selo, atualize a
tabela; o procedimento de conferência está em `MAINTENANCE.md` §8.

## 1. Convenções

| Arquivo e seção | Assunto |
|---|---|
| `conventions/dax-conventions.md` §2 | Nomenclatura |
| `conventions/dax-conventions.md` §3 | Organização do modelo |
| `conventions/dax-conventions.md` §4 | Escrita de medida e comentários |
| `conventions/dax-conventions.md` §5.2 | Régua |
| `conventions/modeling-conventions.md` §1.A | Não inventar a ordem de exibição |
| `conventions/modeling-conventions.md` §1.B | `isHidden` em coluna: recomendação |
| `conventions/modeling-conventions.md` §20 | Chave técnica × identificador de exibição: os regimes TROCA e DE/PARA |
| `conventions/modeling-conventions.md` §21 | Nome da tabela no modelo acompanha a tabela consumida |
| `conventions/modeling-conventions.md` §22 | Regra de negócio na origem |
| `conventions/modeling-conventions.md` §23 | Dado de origem com defeito: exibir como lançado e explicar |
| `conventions/modeling-conventions.md` §25 | Modelo replicável: sem constante de cliente |
| `conventions/modeling-conventions.md` §26 | Tabela sem consumidor não entra no modelo |
| `conventions/modeling-conventions.md` §31 | Cartão de "última atualização" a partir da metadata de carga |
| `conventions/pbip-conventions.md` §4 | Ponte com o desenho (SVG) — de onde tirar x/y/tamanho |
| `conventions/pbip-conventions.md` §9 | Observações práticas |
| `conventions/pbip-conventions.md` §10.A | Duas roupagens para o seletor |
| `conventions/pbip-conventions.md` §11 | Onde fica o filtro/botão de um gráfico |
| `conventions/pbip-conventions.md` §13 | Ordem de camadas (`z`) × header icons — o mecanismo |
| `conventions/pbip-conventions.md` §14 | Painel de filtros nativo (`outspacePane`) |
| `conventions/pbip-conventions.md` §15 | Navegador de páginas (`pageNavigator`) |
| `conventions/pbip-conventions.md` §17 | Painel de seleção: título registrado, ordem e agrupamento |
| `conventions/pbip-conventions.md` §18.A | Período/temporada mais recente primeiro |
| `conventions/pbip-conventions.md` §18.B | Barra de pesquisa ligada, com uma exceção |
| `conventions/pbip-conventions.md` §18.C | Faixa de slicers: vão interno = borda externa / 2 |
| `conventions/pbip-conventions.md` §26.B | Ordem de leitura e camadas numa página inteira |
| `conventions/power-query-conventions.md` §5 | Navegação × SQL nativo: critério |
| `conventions/theme-conventions.md` | Arquivo de tema |
| `conventions/theme-conventions.md` | Ordem dos blocos de `visualStyles` |
| `conventions/theme-conventions.md` | Versionamento |

## 2. Skills

| Arquivo e seção | Assunto |
|---|---|
| `skills/pbip-lifecycle/references/item-identity.md` §8 | Id de arquivo-pai é imutável; quando colide, rotaciona-se o clone |
| `skills/pbip-lifecycle/references/delivery-modes.md` §2 | Fluxo git da *git integration* |
| `skills/pbip-lifecycle/references/promotion.md` §8 | A homologação é uma etapa do fluxo, não uma pasta a padronizar |
| `skills/pbip-lifecycle/references/rename-and-clone.md` §9 | Nomes de projeto, pasta e família |
| `skills/pbip-lifecycle/references/replicable-template.md` | arquivo inteiro (selo no topo) |
| `skills/report-docs/references/content-rules.md` §1 | Filtros |
| `skills/report-docs/references/content-rules.md` §2 | Indicadores |
| `skills/report-docs/references/content-rules.md` §3 | Gráficos |
| `skills/report-docs/references/content-rules.md` §4 | Tabelas |
| `skills/report-docs/references/content-rules.md` §5 | Agrupamento visual de gráficos e tabelas |
| `skills/report-docs/references/content-rules.md` §6 | Informativo (i) |
| `skills/report-docs/references/content-rules.md` §6.A | Ajuda (?): o help tooltip do cabeçalho |
| `skills/report-docs/references/content-rules.md` §7 | Nomenclatura de medidas no documento |
| `skills/report-docs/references/content-rules.md` §8 | Fraseologia e pontuação |
| `skills/report-docs/references/content-rules.md` §9 | Título de visual nunca muda |
| `skills/report-docs/references/content-rules.md` §10 | Campo `Regra` lido do DAX |
| `skills/report-docs/references/document-format.md` §1 | Estrutura geral |
| `skills/report-docs/references/document-format.md` §2 | Seções 1 a 4: formato fixo |
| `skills/report-docs/references/document-format.md` §3 | Seções de página |
| `skills/report-docs/references/document-format.md` §5 | Separadores e sumário |
| `skills/report-docs/references/document-format.md` §6 | Páginas ocultas |
| `skills/report-docs/references/document-format.md` §9 | Variantes deste painel |
| `skills/report-docs/references/checklist.md` | arquivo inteiro (selo no topo) |
| `skills/report-docs/references/glossary.md` | arquivo inteiro (selo no topo) |
| `skills/report-docs/references/pipeline.md` §2 | Configuração do trabalho: idioma, público, perfil |
| `skills/report-docs/references/pipeline.md` §7 | Validação: formato da casa nas camadas 1 e 3 |
| `skills/report-layout/SKILL.md` | Layout por SVG de fundo: técnica opcional |
| `skills/report-layout/references/figma-svg-background.md` §9 | Construir em ondas a partir do protótipo |
| `skills/report-layout/references/figma-svg-background.md` §10 | Ler o protótipo sem inventar requisito |
| `skills/report-layout/references/svg-icons.md` §7 | Lint antes de um SVG entrar no acervo |
| `skills/report-mockup/SKILL.md` | Padrão de página do mockup: medidas e cores |
| `skills/report-inspector/SKILL.md` | Fato × estilo da casa |
| `skills/report-visuals/references/action-button.md` | Estilo do botão |
| `skills/report-visuals/references/advanced-slicer.md` | Duas roupagens para o seletor de field parameter |
| `skills/report-visuals/references/analytics.md` | Estilo das linhas |
| `skills/report-visuals/references/azure-map.md` | Configuração de referência |
| `skills/report-visuals/references/card-visual.md` | Padrão visual do cartão |
| `skills/report-visuals/references/card-visual.md` | Multi-valor × um cartão por bloco |
| `skills/report-visuals/references/funnel-chart.md` | arquivo inteiro (selo no topo) |
| `skills/report-visuals/references/help-tooltip.md` | Informativo (i) como opção |
| `skills/report-visuals/references/image.md` | Informativo (i): imagem com tooltip |
| `skills/report-visuals/references/multi-row-card.md` | arquivo inteiro (selo no topo) |
| `skills/report-visuals/references/pivot-table.md` | arquivo inteiro (selo no topo) |
| `skills/report-visuals/references/slicer.md` | Dropdown: o objeto `dropdown` da geração Fluent 2 |
| `skills/report-visuals/references/table-visual.md` | Padrão visual da tabela |
| `skills/report-visuals/references/table-visual.md` | Cores de status |
| `skills/report-visuals/references/text-box.md` | Padrão tipográfico |
| `skills/report-visuals/SKILL.md` | arquivo inteiro (selo no topo) |
| `skills/semantic-model/references/desktop.md` §8 | MCP de modelagem: só leitura, e as três armadilhas de escrever |
| `skills/semantic-model/references/desktop.md` §14 | Abrir e fechar o Desktop no ciclo de trabalho |
| `skills/semantic-model/references/rls-embedded.md` §2 | O contrato: o que o modelo precisa ter |
| `skills/table-usage/SKILL.md` | Agrupar por pasta |
| `skills/report-visuals/references/`: `100-stacked-area-chart.md`, `100-stacked-bar-chart.md`, `100-stacked-column-chart.md`, `area-chart.md`, `azure-map.md`, `bar-chart.md`, `column-chart.md`, `donut-chart.md`, `line-and-clustered-column-chart.md`, `line-and-stacked-column-chart.md`, `line-chart.md`, `pie-chart.md`, `slicer.md`, `stacked-area-chart.md`, `stacked-bar-chart.md`, `stacked-column-chart.md`, `treemap-chart.md` | O que o tema cobre |

## 3. Comandos e manutenção

| Arquivo e seção | Assunto |
|---|---|
| `commands/theme-update.md` | arquivo inteiro (selo no topo) |
| `MAINTENANCE.md` §5 | MCP só para leitura |
