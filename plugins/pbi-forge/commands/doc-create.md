---
description: Conduz a documentação completa de um relatório Power BI, etapa por etapa, com gate humano
argument-hint: <pasta do .pbip> [--catalog <yml>]
---

Vamos documentar o relatório `$ARGUMENTS`. Carregue a skill `report-docs` e leia
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/SKILL.md` e
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md`.

## Preparação

1. Confirme a configuração do trabalho (idioma, público, perfil de publicação, aviso de fora do
   estilo da casa, catálogo); sem ela, valem os padrões de `pipeline.md §2`.
2. Com catálogo, rode `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]` e use os caminhos que ele imprime. Nunca deduza
   caminho pelo nome do relatório.
   - `nao_documentar`: avise e pare.
   - Variante: avise, mostre a diferença e siga com o principal.

## Execução

Siga as etapas na ordem, **parando em cada gate** até a pessoa confirmar:

1. `/pbi-forge:doc-context`: contexto do relatório e do modelo.
2. `/pbi-forge:doc-inventory`: inventário, revisão, gate.
3. `/pbi-forge:doc-enrich`: rascunho com `[TODO]`, gate.
4. `/pbi-forge:doc-assemble`: campos humanos, `Regra` do DAX, validação.

Nunca encadeie duas etapas sem a confirmação explícita da anterior.

Sem argumento, pergunte qual relatório.
