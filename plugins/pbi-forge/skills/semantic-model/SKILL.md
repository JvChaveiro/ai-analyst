---
name: semantic-model
description: >
  Edita o MODELO SEMÂNTICO de um projeto Power BI (PBIP) no padrão da casa: arquivos TMDL
  (`.tmdl` em `<projeto>.SemanticModel/definition/`) — tabelas, colunas, relacionamentos,
  medidas DAX, `sortByColumn`, `dataCategory`, roles de RLS. Também prova que uma mudança de
  modelo não alterou os números. Use para pedidos como "criar medida", "ajustar relacionamento",
  "ordenar coluna", "categoria geográfica", "RLS", "role", "segurança por usuário",
  "editar o TMDL", "mexer no modelo", "validar o modelo", "provar paridade", "trocar a fonte".
  Para a consulta/origem de dados (Power Query, M, partição), use pbi-forge:power-query; para o
  relatório (visual.json, páginas), as skills pbi-forge:report-*.
---

# Skill: Modelo semântico (TMDL)

Cobre as edições no `.SemanticModel` de um projeto PBIP. As regras de modelagem estão em
`${CLAUDE_PLUGIN_ROOT}/conventions/modeling-conventions.md`: **ler antes de editar**. O que o
Desktop e o MCP fazem sem avisar está em
`${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/desktop.md`.

## Fluxo

1. **Ler** o TMDL da tabela envolvida e as convenções de modelagem. Com o Desktop aberto, o modelo
   vivo pode ser **lido** pelo MCP `powerbi-modeling` (DAX de conferência), nunca escrito
   (`desktop.md` §8).
2. **Confirmar que o Desktop não está com o projeto aberto** (ou está salvo): ele regrava o arquivo
   com o que tem em memória (`desktop.md` §2).
3. **Editar** o `.tmdl` respeitando a indentação por tabulação e preservando os `lineageTag`
   existentes; nunca inventar `lineageTag` para objeto que já existe. Formas de coluna nova, coluna
   calculada e field parameter: `modeling-conventions.md` §28.
4. **Varrer caractere de controle** no arquivo gerado: um `\b` invisível impede o Desktop de abrir o
   projeto, e o `validate` não olha o `.SemanticModel`. Valor com barra invertida (ex.:
   `displayFolder: volumes\brands`) se grava com a ferramenta de edição ou `bytes.replace`, nunca por
   template de `re.sub` nem por heredoc. Conferir também a ausência de BOM.
5. **Aplicar e conferir:** o humano aplica pelo botão de **mudanças externas** do Desktop (o
   `powerbi-desktop reload` não aplica TMDL) e dá *Refresh now* se a tabela mudou de consulta, é nova
   ou foi renomeada. Conferir por DAX de leitura que entrou: medida nova existe, contagem bate. Não
   disparar reload nem refresh pelo MCP.
6. **Provar quando o número pode ter mexido:** mudança de filtro de linha, de fonte, de dimensão ou
   de medida passa pelo `validation-playbook.md` antes de ser dada como pronta.

## Regras

- Ordem de exibição: `sortByColumn` quando a ordem já existe no dado; nunca inventar a ordem
  (`modeling-conventions.md` §1). Ocultar chave e coluna técnica (`isHidden`) é recomendado, não
  proibido (`modeling-conventions.md` §1.B).
- Coluna geográfica leva `dataCategory` (`modeling-conventions.md` §2).
- RLS: contrato e testes em `references/rls-embedded.md`. O nome da role é o do contrato da
  aplicação, exatamente; nome errado impede o modelo de abrir no app. Role e interruptor de RLS andam
  juntos (`modeling-conventions.md` §3).
- Relacionamento: um caminho ativo, `single` salvo decisão registrada, segundo papel por `TREATAS`.
  Depois do refresh e depois de cada save do Desktop, `grep "isActive: false"` e conferir o diff do
  `relationships.tmdl` nos dois sentidos (`modeling-conventions.md` §7, §8, §9).
- Dimensão nova: provar que há caminho até a fato (teste do valor inexistente, `modeling-conventions.md` §10).
- Nomenclatura e formatação DAX, inclusive a regra do `KEEPFILTERS`:
  `${CLAUDE_PLUGIN_ROOT}/conventions/dax-conventions.md`.
- Regra de negócio do cliente se implementa na origem; o modelo serve para provar rápido e entregar a
  especificação (`modeling-conventions.md` §22). Dado de origem com defeito se exibe como lançado e se explica (`modeling-conventions.md` §23).
- Modelo replicável para vários clientes não carrega constante de cliente (`modeling-conventions.md` §25); o mecanismo de
  clone, identidade e entrega está na skill `pbip-lifecycle`.
- `cultures/*.tmdl`: não editar à mão (o Desktop poda, `desktop.md` §5).

## Limites

- `powerbi-report-author validate` lê só o `.Report`: limpo não prova nada sobre o modelo
  (`validation-playbook.md` §16).
- O MCP lê; não escreve. A única exceção é a tabela-sonda, só na sessão (`desktop.md` §8).

## Relacionado

- `pbi-forge:power-query`: consultas M e partições.
- `pbi-forge:report-inspector` / `pbi-forge:report-layout` / `pbi-forge:report-visuals`: relatório.
- `pbi-forge:pbip-lifecycle`: identidade de item, rename, clone, promoção e entrega.
- `${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/validation-playbook.md`: provas de
  premissa, paridade e neutralidade de troca.
- `${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/rls-embedded.md`: RLS no Embedded.
