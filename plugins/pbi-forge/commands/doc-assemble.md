---
description: Etapa 3 da documentação de relatório Power BI: monta o documento final, lê a Regra do DAX e valida
argument-hint: <pasta do .pbip>
---

Execute a **Etapa 3, montagem**, de `$ARGUMENTS`. Carregue a skill `report-docs` e leia
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md` §6 e §7,
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/content-rules.md` §10 e
`${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/checklist.md`.

Pré-requisito: rascunho da Etapa 2 **validado**.

1. Resolva os caminhos com `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]`. Variante: siga com o principal. Relatório
   sem linha de documento no catálogo: cadastre (título comercial confirmado pelo usuário) antes
   de salvar.
2. **Numa única mensagem**, pergunte os campos humanos: título (H1), objetivo, nome do relatório,
   fontes de dados, link de design, frequência de atualização. Espere a resposta.
3. Preencha `Regra` lendo o DAX no contexto do modelo (`nenhuma` quando não há restrição).
4. Substitua os valores, atualize o sumário (formato do perfil de publicação) e, se o catálogo
   tiver variantes, monte "Variantes deste painel".
5. Salve no caminho de documento do `where`.
6. Rode `validate_doc.py <doc.md> --pbip <pbip> [--glossary <md>] [--catalog <yml>]`, corrija tudo
   e rode uma vez mais. Não edite o status à mão: `documentado` é do validador.
7. Passe o checklist.

**Entrega:** caminho do arquivo, `[TODO]` que sobraram e itens do checklist que pedem revisão
humana.

Sem argumento, pergunte qual relatório.
