---
description: Etapa 1 da documentação de relatório Power BI: inventário estrutural dos visuais
argument-hint: <pasta do .pbip>
---

Execute a **Etapa 1, inventário estrutural**, de `$ARGUMENTS`. Carregue a skill `report-docs` e
leia `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md` §4 e
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/visual-types.md`.

1. Resolva os caminhos com `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]` quando houver catálogo. Variante: avise,
   mostre a diferença e siga com o relatório principal (variante não tem inventário próprio).
   Contexto ausente: sugira `/pbi-forge:doc-context`.
2. **Fase 1, script.** Rode `build_report_inventory.py <pbip> --out <md>`. Se falhar, informe o
   usuário antes de seguir.
3. **Fase 2, revisão.** Confira: classificação de cada visual, grupos de indicadores e seções de
   gráficos, informativos (i) no visual certo, ignorados com motivo, ordem de leitura. Corrija ou
   complete onde precisar. Não redija conteúdo de negócio aqui.

**Gate:** apresente o inventário e pergunte "A ordem dos visuais está correta? Algum visual foi
classificado errado?". Não avance para `/pbi-forge:doc-enrich` sem resposta.

Sem argumento, pergunte qual relatório.
