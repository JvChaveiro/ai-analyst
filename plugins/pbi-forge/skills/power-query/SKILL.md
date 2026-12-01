---
name: power-query
description: >
  Edita a camada POWER QUERY de um projeto Power BI (PBIP) no padrão da casa: consultas em
  linguagem M — a fonte (`source =`) das partições nos arquivos `.tmdl` de cada tabela,
  expressões compartilhadas (`expressions.tmdl`), funções, parâmetros e nomenclatura de
  consulta. Use para pedidos como "mudar a origem da tabela", "ajustar a consulta",
  "filtrar na consulta", "parâmetro", "função M", "SQL nativo", "Power Query", "carga travada".
  Para colunas, relacionamentos e medidas DAX, use pbi-forge:semantic-model.
---

# Skill: Power Query (M) no padrão da casa

Cobre a origem e a transformação dos dados de um projeto PBIP. No PBIP a consulta de cada tabela
vive na partição do `.tmdl` da tabela (`partition ... = m` → `source =`); consultas e parâmetros
compartilhados ficam em `definition/expressions.tmdl`.

As regras estão em `${CLAUDE_PLUGIN_ROOT}/conventions/power-query-conventions.md` — **ler antes de
editar**. Onde elas não cobrem, o padrão é o das consultas existentes no próprio relatório. Convenção
do cliente, quando houver (notas do cliente), prevalece sobre o que a convenção marca como estilo da
casa; fato da ferramenta não tem exceção por cliente.

## Fluxo

1. **Ler** as consultas existentes do relatório (partições e `expressions.tmdl`) e as convenções.
   Seguir o padrão delas: conexão, nomes de passo, onde o filtro é aplicado. Tabela nova copia a
   conexão de uma tabela que já carrega (`power-query-conventions.md` §2.A).
2. **Escolher M ou SQL nativo** pelo critério de `power-query-conventions.md` §5.A: M quando o filtro cabe em M; SQL
   nativo quando o cliente mantém a consulta, quando a navegação falha ou quando há ganho real de
   desempenho. Registrar a escolha nas notas do cliente.
3. **Confirmar que o Desktop não está com o projeto aberto** (ou está salvo) — ele regrava o arquivo
   com o que tem em memória.
4. **Editar** a expressão M no `.tmdl`, preservando a indentação por tabulação. Nunca pelo MCP: ele é
   só para leitura.
5. **Validar pelo refresh, não pelo `validate`.** O `powerbi-report-author validate` não executa M nem
   SQL: `Table.Group` que descarta coluna, `Table.Combine` que preenche com `null` uma coluna que
   falta num ramo, e SQL nativo quebrado passam limpos. O humano aplica a mudança pelo botão de
   mudanças externas do Desktop e dá *Refresh now* nas tabelas afetadas; conferir o resultado por DAX
   de leitura (pelo MCP) — contagem de linhas, coluna nova preenchida e `dataType` materializado
   (`power-query-conventions.md` §7.B).
6. **Carga travada:** separar M de SQL antes de mexer em qualquer consulta —
   `${CLAUDE_PLUGIN_ROOT}/skills/power-query/references/load-diagnosis.md`.

Registro: 2026-10 · observado, sem reprodução

## Regras

- Regra de negócio do cliente mora na camada mais a montante que o cliente controla (DW, view,
  dataflow, planilha mestre); a consulta serve para provar rápido, não para virar a implementação
  definitiva (`power-query-conventions.md` §5.C).
- Coluna nova que atravessa várias consultas (SQL de origem → expressões → `keepColumns` da tabela)
  precisa chegar em **todos** os pontos; se não aparecer, conferir cada um antes de suspeitar do
  banco (`power-query-conventions.md` §6.B).
- Nunca declarar coluna à mão em tabela nova sem `keepColumns` e nunca pôr em `keepColumns` coluna
  não conferida na origem (`power-query-conventions.md` §6.D; `power-query-conventions.md` §6.E).
- Troca de fonte ou de domínio: revisar todo filtro por literal e conferir contagem de linhas antes
  × depois (`power-query-conventions.md` §7.C; `power-query-conventions.md` §8.A; `power-query-conventions.md` §8.B).
- Parâmetro de cliente: conferir que o valor existe na dimensão e preferir falhar alto a devolver
  vazio em silêncio (`power-query-conventions.md` §8.D).
- Consulta que o Desktop pede para aprovar (SQL nativo) é esperada na primeira execução; ver
  `power-query-conventions.md` §10.A.

## Relacionado

- `pbi-forge:semantic-model` — colunas, relacionamentos e medidas.
