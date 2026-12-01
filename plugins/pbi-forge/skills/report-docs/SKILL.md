---
name: report-docs
description: >
  Gera e mantém a documentação em Markdown de um relatório Power BI (PBIP/PBIR + modelo TMDL),
  em etapas com gate humano: contexto, inventário estrutural, enriquecimento, montagem e validação
  em 3 camadas. Use para pedidos como "documentar este relatório", "atualizar a documentação",
  "validar se o .md está conforme as regras", "gerar o inventário de visuais", "ordem dos visuais",
  "preencher o glossário", "o relatório foi renomeado, e a doc?". Cobre qualquer tarefa que una um
  .pbip e um documento descritivo.
argument-hint: <pasta do .pbip> [--catalog <yml>]
---

# Skill: documentação de relatórios Power BI

Transforma um relatório PBIP em um documento Markdown fiel à tela: páginas, filtros, indicadores,
gráficos e tabelas, com a regra de cada medida lida do DAX. O trabalho mecânico é de script; o
LLM redige e interpreta; as decisões e os campos que só o dono do relatório conhece são humanos.

## O que ler

| Arquivo | Quando ler | Conteúdo |
|---|---|---|
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/pipeline.md` | **sempre** | etapas, gates, configuração do trabalho, leitura do PBIR, catálogo, rename |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/document-format.md` | **sempre** | estrutura do documento, seções fixas, páginas ocultas, variantes |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/content-rules.md` | **sempre** | como descrever filtro, indicador, gráfico, tabela, (i), (?), `Regra` |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/visual-types.md` | no inventário | classificação de cada `visualType` |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/glossary.md` | na Etapa 2 e no glossário do documento | formato e uso dos termos canônicos |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/publishing-profiles.md` | ao montar o sumário | perfis `markdown` e `azure-devops-wiki` |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/references/checklist.md` | na Etapa 3 | conferência final |
| `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/templates/document-template.md` | ao montar | modelo do documento |

## Regras que não se negociam

1. **Nunca rodar as etapas de uma vez.** Cada etapa termina apresentando o resultado e esperando
   confirmação explícita.
2. **Campo humano fica `[TODO]`.** Objetivo, nome do relatório, fontes de dados, link de design,
   frequência de atualização e definição de termo sem entrada no glossário não se inventam.
3. **Documentar a tela como ela é.** Título de visual não se corrige; o rótulo visível é o
   `displayName` da projeção; a ordem é a do inventário validado.
4. **Nunca deduzir caminho pelo nome do relatório.** Os caminhos saem do `catalog.py where`.
5. **`documentado` é status com dono:** só o `validate_doc.py` o escreve.
6. **Dado de cliente fica em `clients/`.** Contexto, inventário, enriquecido, glossário e catálogo
   de um trabalho não saem de lá.

## Configuração do trabalho

Idioma (padrão PT-BR), público (padrão leitor de negócio), perfil de publicação (padrão
`markdown`), aviso de fora do estilo da casa e caminho do catálogo vêm de argumento ou de
`clients/<nome>/NOTES.md`. Tabela completa em `pipeline.md §2`.

## Pipeline

| Etapa | Comando | O que faz | Gate |
|---|---|---|---|
| 0. contexto | `/pbi-forge:doc-context` | concatena PBIR e TMDL com o hash git | confirmar o contexto |
| 1. inventário | `/pbi-forge:doc-inventory` | extrai páginas e visuais; o LLM revisa | validar a ordem e a classificação |
| 2. enriquecimento | `/pbi-forge:doc-enrich` | redige descrições, deixa `[TODO]` nos campos humanos | validar o rascunho |
| 3. montagem | `/pbi-forge:doc-assemble` | coleta os campos humanos, lê a `Regra` do DAX, valida | revisar o documento |
| validação | `/pbi-forge:doc-validate` | script em 3 camadas + agente `doc-validator` | corrigir os apontamentos |
| tudo | `/pbi-forge:doc-create` | conduz as etapas 0 a 3 com os gates | cada gate |

Scripts, em `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/scripts/`:

```
build_report_context.py   <pbip> --out <md> [--check]
build_report_inventory.py <pbip> --out <md> [--no-style-check] [--style-regex <regex>]
validate_doc.py           <doc.md> --pbip <pbip> [--glossary <md>] [--catalog <yml>]
                          [--layer 1,2,3] [--profile <perfil>] [--docs-root <pasta>] [--wiki-root <pasta>]
catalog.py                --catalog <yml> [--profile <perfil>] [--docs-root <pasta>]
                          {list,where,set-status,check,freshness} [--root <pasta>] [--exclude <pasta>] [--branch <b>]
```

`<pbip>` é o `.pbip`, a pasta do projeto ou a pasta `.Report`; o contexto sai num `.md` só (relatório
e modelo). `documentado` só o `validate_doc.py --catalog` grava; `catalog.py set-status` o recusa.

Rodar com o Python do sistema. Caminho com espaço ou acento vai entre aspas.

## Fluxos alternativos

- **Atualizar documento existente:** ler o documento e o contexto atualizado, rodar a Etapa 1,
  mostrar o diff e só então editar as seções afetadas. Não mexer nas seções 1 a 4 sem instrução.
  Detalhe em `pipeline.md §11`.
- **Validar documento existente:** `/pbi-forge:doc-validate`; revisar os avisos e reportar as
  divergências.
- **Relatório renomeado:** o documento não muda de nome; o lado técnico muda. Ler `pipeline.md §12`
  **antes** de começar e rodar a atualização **depois** do commit do rename.
- **Relatório derivado (variante):** usa o documento do principal; aparece na seção "Variantes
  deste painel" (`document-format.md §9`).

## Idioma e público

Padrão: prosa em PT-BR, para leitor de negócio, com nome técnico (medida, campo) sempre
acompanhado de nome legível. Outro idioma ou outro público: configurar no trabalho e traduzir a
fraseologia de `content-rules.md §8` mantendo a regra.
