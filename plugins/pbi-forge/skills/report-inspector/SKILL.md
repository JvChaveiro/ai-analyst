---
name: report-inspector
description: >
  Lê e inspeciona o layout de um relatório Power BI no formato PBIP/PBIR (arquivos crus:
  pages.json, page.json, visual.json, report.json),
  para entender a estrutura ANTES de editar. Use quando precisar listar as páginas de um
  relatório, montar a árvore de visuais e grupos de uma página (com posição, tamanho, tipo,
  título e campos), achar um visual pelo título, auditar problemas simples de layout
  (visual fora da página, grupo vazio), conferir o relatório contra as CONVENÇÕES (título
  registrado, ordem de camadas, nome de grupo, período decrescente, barra de pesquisa, painel de
  filtros nativo, interação órfã), o TEMA contra o schema ou o MODELO/projeto (nomenclatura,
  TMDL, Power Query, logicalId duplicado). Aciona para pedidos como "inspecionar o relatório",
  "ler o layout", "listar páginas", "árvore de visuais", "onde está o visual X", "auditar
  posições", "conferir as convenções", "auditar o tema", "auditar o modelo". É
  leitura/diagnóstico — não altera nenhum arquivo do projeto.
---

# Skill: Inspeção de relatório Power BI (PBIP/PBIR)

Ajuda a **entender o layout de um relatório lendo os arquivos crus** (`pages.json`,
`page.json`, cada `visual.json`, `report.json`). É o primeiro passo antes de qualquer
edição de layout: você descobre o que existe, onde está e como está agrupado.

Estrutura e significado dos campos: ver `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`.

> **Somente leitura.** Esta skill não escreve nem move nada no projeto (o `audit_model.py` só grava
> o JSON de saída que você pedir em `--out`). Para editar, use `pbi-forge:report-layout` depois de
> inspecionar.

## Quando usar

- Antes de reposicionar/redimensionar visuais, trocar fundo ou reconstruir uma página.
- Para localizar um visual específico pelo título (ex.: a rosca "Vendas por Região").
- Para conferir o resultado de uma edição (rodar de novo e comparar).
- Para uma auditoria rápida de problemas óbvios de layout.

## Como usar (script)

O script fica em `scripts/inspect_report.py` (apenas biblioteca padrão do Python).
O caminho passado pode ser a pasta `*.Report` ou uma pasta que a contenha.

```bash
# 1) Listar as páginas (ordem, nome, tamanho, opção de exibição, fundo)
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/inspect_report.py" "<caminho>/<relatorio>.Report"

# 2) Árvore de visuais/grupos de uma página (por id OU parte do nome)
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/inspect_report.py" "<...>.Report" --page "Vendas"

# 3) Achar visuais pelo título (em todas as páginas)
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/inspect_report.py" "<...>.Report" --find "Participação"

# 4) Verificações simples de layout (fora da página, grupo vazio)
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/inspect_report.py" "<...>.Report" --checks
```

## Como ler o output

- **Lista de páginas:** id, `displayName`, tamanho (`largura x altura`), `displayOption`
  e o `ItemName` do fundo. Útil para casar o tamanho da página com o SVG.
- **Árvore (`--page`):** cada linha é um visual ou `GRUPO[...]`, indentado pela hierarquia
  de grupos. Mostra:
  - **posição ABSOLUTA na página** `abs(x,y)` (já soma os offsets dos grupos pais),
  - tamanho `largura x altura`, `z` (empilhamento), tipo e título;
  - abaixo, os campos da query por well (`Category`, `Y`, `Values`, ...), no formato
    `tabela[coluna]` ou `measure[medida]`, e `->'Nome'` quando há um nome exibido ao cliente
    (`displayName`).
- **`--find`:** página, id, tipo, posição absoluta e título de cada visual que bate.
- **`--checks`:** lista problemas simples; silêncio = nada óbvio errado.

## Conferência de convenções (`audit_conventions.py`)

Script **separado**, porque o trabalho é outro: o `inspect_report.py` **descreve** o layout; este
**julga** o relatório contra as regras escritas no `pbip-conventions.md`. É determinístico — sem
LLM, reprodutível, e por isso serve de portão.

```bash
# Relatório inteiro, com a configuração padrão
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_conventions.py" "<...>.Report"

# Uma página só, com a configuração de um cliente, listando mais ocorrências por seção
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_conventions.py" "<...>.Report" --page "Vendas" --config clients/<nome>/audit-config.json --max 40

# O tema do plugin contra o schema local (sem argumentos ele acha themes/ sozinho)
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_conventions.py" --theme
python "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_conventions.py" --theme <tema.json> <schema.json>
```

### Fato × estilo da casa

A distinção é o que importa, e a configuração a respeita:

| Natureza | Regras | Nível |
|---|---|---|
| **Fato** da ferramenta | interação órfã (seção 12); propriedade do tema que o schema não define | `ERRO` **fixo**; a configuração não desliga |
| **Estilo da casa** | `outspace_pane` (seção 14), `registered_title` (seção 17.A), `z_order` (seção 17.B), `group_name` (seção 17.C), `period_desc` (seção 18.A), `search_bar` (seção 18.B), `slicer_strip_padding` (seção 18.C) | `AVISO` por padrão; cada regra aceita `"error"`, `"warn"` ou `"off"` |

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O que o cliente decide vai num JSON (tipicamente `clients/<nome>/audit-config.json`), passado com
`--config`; ele é **mesclado** sobre `scripts/audit-config.default.json`. Só entra o que muda:

```json
{"rules": {"outspace_pane": "off", "search_bar": "off"}, "period_columns_regex": ["fiscal_year"]}
```

Chaves do `audit-config.default.json` (lidas por `audit_conventions.py`):

| Chave | Efeito |
|---|---|
| `period_columns_regex` | lista de regex; slicer cujo campo `tabela[coluna]` casa precisa estar em ordem decrescente (seção 18.A) |
| `group_prefix` | prefixo do nome de grupo de visual composto (seção 17.C), padrão `group - ` |
| `slicer_padding` | `edge` (padding da borda, do tema) e `between` (lado interno entre vizinhos) da faixa de slicers (seção 18.C) |
| `rules` | `{regra: "error"\|"warn"\|"off"}`; regra de fato ignora a configuração |
| `theme_path` | tema usado para saber se o título de um tipo vem desligado (padrão: `themes/default_theme.json` do plugin) |

**Título registrado (seção 17.A) decide pelo estado, não pelo tipo:** o visual precisa de
`title.text` quando o título está desligado, seja pela instância (`title.show: false`) ou pelo tema
(`visualStyles.<tipo>.*.title.show`). Slicer com `title.show: true` não precisa; gráfico com o
título do tema ligado também não.

**Ordem de camadas (seção 17.B):** irmãos de **mesmo retângulo** (ou um contido no outro) não têm
ordem visual e o `z` entre eles não é comparado. **Nome de grupo (seção 17.C):** sobreposição (visual de
dado no mesmo retângulo de outro) não conta como segundo visual de dado.

Sai com código **1** quando há `ERRO` e **0** quando há só aviso ou nada.

**Uso diferencial, como o `validate`:** rode **antes** de mexer, guarde a saída, rode **depois** e
compare. Relatório antigo tem desvio pré-existente; o que interessa é não **adicionar** desvio.

**O que ele não consegue conferir, e por quê:**

- **Se o tema está de fato sendo aplicado.** Só o Desktop responde, redefinindo o visual para o
  padrão e comparando com um gabarito. Propriedade existir no schema **não** significa que funciona
  por tema — o caso conhecido é o `selfFilterEnabled` do slicer (seção 18.B).
- **Se a barra de pesquisa desligada é a exceção legítima.** Depende da cardinalidade do campo, que
  não está no arquivo.
- **Se um grupo é composto ou estrutural.** A heurística olha a composição (1 visual de dado +
  controle = composto), mas a intenção é de quem constrói.

> ⚠️ **O `--theme` só vale com o schema atualizado.** Com schema atrasado, "propriedade não definida"
> vira falso positivo (quase custou o `spacing.spaceAbovePlotArea` do cartão). O procedimento de
> atualização está no `theme-conventions.md`.

## Verificador de modelo e projeto (`audit_model.py`)

Irmão do auditor de relatório: ele lê o **modelo semântico** (`.SemanticModel`), o Power Query e o
**projeto** (nome, tema registrado, BOM, caractere de controle, `logicalId` duplicado). O
`audit_conventions.py` só lê o `.Report`.

```bash
python -I "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_model.py" "<pasta-ou-.pbip>" --out saida.json
python -I "${CLAUDE_PLUGIN_ROOT}/skills/report-inspector/scripts/audit_model.py" "<pasta>" --out saida.json --config clients/<nome>/audit-config.json
```

A saída é um JSON com `reports`, `models` (cada um com `checks`: rótulo → ocorrências, e
`severity`), `dup_logical_ids`, `bom` e `ctrl`. As chaves que a configuração controla:

| Chave | Efeito |
|---|---|
| `measure_regex`, `tooltip_regex` | padrão de nome de medida (`<Bloco>__<Elemento>[--Mod]`) e de medida de tooltip |
| `table_prefixes` | prefixos aceitos de tabela (`dim_`, `fact_`, `bridge_`) |
| `measures_table` | nome da tabela que concentra as medidas |
| `rls_role` | nome esperado da role de RLS; `null` = não confere o nome |
| `singular_folders` | palavras que não devem aparecer no singular em `displayFolder` de medida |
| `calculated_columns_folder` | pasta esperada das colunas calculadas (regra `calculated_column_folder`, desligada por padrão) |
| `exclude_dirs` | primeiras pastas, relativas à raiz, fora da varredura (o `logicalId` duplicado olha a raiz inteira) |
| `period_columns_regex` | também detecta lista fixa de período dentro do M |
| `project_name_regex` | padrão do nome do projeto (`null` = só confere maiúscula, acento e espaço) |
| `rules` | nível por regra; `query_group_undeclared` é fato e fica em `error` |

Limites: parser de TMDL por indentação, não completo; geografia, pasta no singular e coluna DAX sem
tabela são heurísticas; não confere `KEEPFILTERS`. Trate cada achado como **candidato** e abra o
objeto antes de corrigir. As regras seguem `modeling-conventions.md`, `dax-conventions.md` e
`power-query-conventions.md`.

## Fallback manual (sem rodar o script)

Se não puder executar o script, leia na mão seguindo `pbip-conventions.md`:
1. `definition/pages/pages.json` → `pageOrder` e página ativa.
2. Para cada `<pageId>/page.json` → `displayName`, `width`/`height`, fundo.
3. Para cada `visuals/<id>/visual.json` → `position` (lembre: dentro de grupo, x/y é
   relativo ao grupo — some os pais via `parentGroupName`), `visual.visualType`/`visualGroup`,
   título em `visualContainerObjects.title`, e campos em `query.queryState.<well>.projections`.
   O campo se lê no nó **`field`** de cada projeção (o script já faz assim), **nunca** no
   `queryRef`, que fica obsoleto quando o campo muda — `pbip-conventions.md` §7.

## Relacionado

- `pbip-conventions.md` — convenções de estrutura do PBIP/PBIR. É a **fonte** das regras que o
  `audit_conventions.py` confere: mudou a regra, muda o script.
- `modeling-conventions.md` — convenções do modelo semântico, conferidas pelo `audit_model.py`.
- `pbi-forge:report-visuals` — criação de cada tipo de visual.
- `pbi-forge:report-layout` — edição do layout depois de inspecionar.
