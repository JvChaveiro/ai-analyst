---
name: table-usage
description: >
  Descobre quais relatórios PBIP de uma pasta (ou de uma ref git) consomem uma ou mais tabelas da
  origem de dados (ex.: fact_sales, dw.fact_sales), seja pelo Power Query nativo (Item="...") ou por
  SQL embutido (FROM/JOIN), mesmo quando a tabela foi renomeada no modelo. Use para pedidos como
  "quais relatórios usam a tabela X", "onde a fact_x é consumida", "posso apagar/alterar a tabela X
  da origem?", "impacto de mudar a coluna da tabela X", "quem lê essa tabela". Somente leitura:
  não altera nenhum arquivo.
argument-hint: <tabela> [outra_tabela ...] --root <pasta>
---

# Skill: uso de tabela da origem nos relatórios

Responde **"quais relatórios leem a tabela X?"** de forma curta, para repassar a quem perguntou
(normalmente quem mantém a origem, antes de alterar ou descontinuar uma tabela).

Tabela(s) pedida(s): `$ARGUMENTS`. Se vier vazio, use a(s) tabela(s) citada(s) na conversa; se não
houver nenhuma, pergunte.

## Como rodar

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/table-usage/scripts/table_usage.py" <tabela> [<tabela> ...] --root <pasta>
```

- `--root <pasta>` (obrigatório): pasta que contém os projetos PBIP (`*.SemanticModel` e `*.Report`).
  Pode ser a raiz de um repositório git ou uma subpasta dele.
- Aceita o nome com schema (`dw.fact_sales`): o schema é ignorado na busca e mostrado no resultado.
- `--ref <git-ref>` lê a árvore daquele commit/branch/tag (ex.: `origin/main`), e não os arquivos da
  pasta. Sem `--ref`, lê o disco. O script não roda `git fetch`: para uma ref remota atualizada,
  rode o `fetch` antes.
- `--group-depth N` agrupa o resultado pelas N primeiras pastas do caminho do modelo.

## Como a busca funciona (e por que assim)

1. **Pelo objeto lido da origem, nunca pelo nome da tabela no modelo.** A tabela pode ter sido
   renomeada no Power BI (a tabela `dim_x` do modelo lê `fact_renamed` da origem). E o contrário
   também engana: o nome de uma tabela do modelo aparece em DAX, relacionamento, `cultures`,
   bookmark e `visual.json` sem que o relatório leia a origem por ali. O que importa é a **fonte
   da partição**:
   - Power Query nativo: `Source{[Schema="dw", Item="<tabela>"]}[Data]`. O nome do **passo** é
     irrelevante.
   - SQL embutido (`Value.NativeQuery`, `Query=`): `FROM`/`JOIN [schema.]<tabela>`. No TMDL o SQL
     fica numa linha só, com `#(lf)` no lugar das quebras.
2. **Do modelo para o relatório.** O script lê o `definition.pbir` de cada `.Report`
   (`datasetReference.byPath`) para listar todos os relatórios que usam o modelo. Um mesmo modelo
   pode atender vários relatórios.
3. **Disco ou ref.** Com `--ref`, o resultado não depende da branch em que o clone está nem de
   alteração não commitada: útil para responder sobre o que está integrado (ex.: `origin/main`).
   Sem `--ref`, mostra o que está na pasta agora, inclusive trabalho em andamento.

## Agrupar por pasta

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Quando a pasta raiz organiza os projetos em subpastas por cliente (ou por área), use
`--group-depth 1` para que cada linha comece pelo nome da primeira pasta. Sem a opção, o resultado
não é agrupado.

## Limites (dizer na resposta, numa linha)

- Cobre só o que está na pasta ou na ref pesquisada. Ficam de fora os relatórios que existem só no
  Serviço, os `.pbix` soltos e as branches não lidas.
- Relatório com `byConnection` (conexão ao vivo a modelo publicado) não é ligado ao modelo pelo
  script. Se a tabela aparecer num modelo "sem .Report apontando para o modelo", investigue antes de
  afirmar que ninguém o usa.
- Nome de tabela montado dinamicamente no M (`Item = variavel`) escapa da busca. Se suspeitar,
  procure `Item\s*=\s*[^"]` nos `.tmdl` (ex.: `git grep -n -E 'Item\s*=\s*[^"]' <ref> -- '*.tmdl'`).

## Resposta

Curta, por tabela: **se** é usada, **onde** (relatório e, se agrupado, a pasta) e **por qual
caminho** (Power Query ou SQL, e o nome no modelo quando foi renomeada). Tabela sem uso: uma linha
dizendo isso. Feche com a fonte pesquisada (última linha do script: ref e data do commit, ou "disco").
