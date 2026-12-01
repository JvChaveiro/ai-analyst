---
description: Etapa 2 da documentação de relatório Power BI: enriquece o inventário em rascunho com [TODO]
argument-hint: <pasta do .pbip>
---

Execute a **Etapa 2, enriquecimento**, de `$ARGUMENTS`. Carregue a skill `report-docs` e leia
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md` §5,
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/content-rules.md`,
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/document-format.md` e
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/glossary.md`.

Pré-requisito: inventário **validado** pelo usuário. Sem validação, volte a
`/pbi-forge:doc-inventory`.

1. Resolva os caminhos com `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]` quando houver catálogo. Variante: siga com o
   principal.
2. Leia o inventário, o glossário do cliente e o contexto do modelo.
3. Gere as seções 1 a 4 (com `[TODO]` nos campos humanos) e, para cada página na ordem do
   inventário, filtros, indicadores, gráficos e tabelas.
4. Use o rótulo entre aspas do inventário como nome legível; nunca derive nome da coluna ou da
   medida. `Regra` fica `[TODO]` nesta etapa.
5. Salve no caminho de enriquecido do `where`.

**Gate:** apresente o rascunho, liste os `[TODO]` que ficam para a pessoa e os termos novos para o
glossário. Não avance para `/pbi-forge:doc-assemble` sem validação.

Sem argumento, pergunte qual relatório.
