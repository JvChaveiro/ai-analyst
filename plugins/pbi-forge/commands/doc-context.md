---
description: Etapa 0 da documentação de relatório Power BI: gera ou confere o contexto do relatório e do modelo
argument-hint: <pasta do .pbip> [--check]
---

Execute a **Etapa 0, contexto**, para `$ARGUMENTS`. Carregue a skill `report-docs` e leia
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md` §3.

1. Se o trabalho tem catálogo, resolva os caminhos com `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]`. Nunca deduza
   caminho pelo nome do relatório. Status `nao_documentar`: avise e pare.
2. Rode `build_report_context.py <pbip> --out <md>` (com `--check` se foi pedido). Caminho com
   espaço ou acento vai entre aspas.
3. Confira que o hash gravado é de um commit do repositório do relatório; mudança ainda não
   commitada grava o hash errado.
4. Informe os arquivos gerados. Lembre que o contexto contém dado de cliente: fica em
   `clients/`.

**Gate:** apresente o resultado e espere confirmação antes de sugerir `/pbi-forge:doc-inventory`.

Sem argumento, pergunte qual relatório.
