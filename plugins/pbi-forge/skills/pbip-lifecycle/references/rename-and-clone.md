# Rename e clone de projeto PBIP

Receitas de renomear, clonar e criar projeto PBIP sem perder (nem duplicar) a identidade do item.
O porquê está em `item-identity.md`; aqui está o como.

Scripts desta skill: `scripts/rename_pbip_project.py`, `scripts/new_logical_id.py`,
`scripts/scan_logical_ids.py`.

## 1. Três naturezas de projeto, e o inventário que perde projeto

Cada natureza tem uma receita de rename diferente:

| Natureza | O que tem | Rename |
|---|---|---|
| Projeto completo | `.pbip` + `.Report` + `.SemanticModel` | 3 renames + 4 arquivos de conteúdo (seção 2) |
| Relatório fino (derivado) | só `.Report`; consome o modelo de outro projeto via `definition.pbir` (`byPath`) | 1 rename + 1 arquivo (seção 3) |
| Projeto sem `.pbip` | `.Report` + `.SemanticModel` sem o arquivo que o Desktop abre | criar o `.pbip` à mão ou abrir e salvar como projeto; depois, projeto completo |

Existe também modelo-base que só serve para carregar ETL e modelo para os filhos, e o formato
antigo do PBIR (`report.json` ao lado, sem a pasta `definition/`).

**O inventário que lista `.pbip` perde projeto** (a lista de `.pbip` achou cerca de 3/4 dos
relatórios de um repositório real). Inventariar varrendo `*.Report` e `*.SemanticModel` e montar o
mapa pai → filhos.

- Pasta `.Report`/`.SemanticModel` sem `.platform`, sem `definition.pbir` e sem TMDL é **resíduo de
  checkout**: cache `.pbi/` ignorado que ficou no disco ao trocar de branch. Procurar o projeto nas
  branches antes de declarar perda.
- Antes de padronizar nomes, excluir o que está morto (inativo, `_legacy`, protótipo defasado,
  PBIR legado com `report.json` ao lado). Renomear morto é retrabalho. Para excluir, ver
  `git-integration.md` §10.

**A relação relatório → modelo é sempre lida do `definition.pbir`** (`datasetReference.byPath.path`).
Ele muda sozinho quando alguém reaponta o relatório; catalogar essa relação à parte é cópia que
desatualiza.

Registro: 2026-08 · observado, sem reprodução

## 2. Receita de rename de projeto completo: 4 arquivos, 3 renames

| Arquivo | Campo |
|---|---|
| `<nome>.pbip` | `artifacts[0].report.path` |
| `<nome>.Report/.platform` | `metadata.displayName` |
| `<nome>.Report/definition.pbir` | `datasetReference.byPath.path` |
| `<nome>.SemanticModel/.platform` | `metadata.displayName` |

Mais os 3 renames de disco: `<nome>.Report`, `<nome>.SemanticModel`, `<nome>.pbip`. O `logicalId`
não muda.

Com o script (dry run por padrão, lista as 7 operações):

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/rename_pbip_project.py" "<pasta>/<nome-atual>.pbip" "<nome-novo>"
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/rename_pbip_project.py" "<pasta>/<nome-atual>.pbip" "<nome-novo>" --apply
```

Em repositório git, dá para usar `git mv` nos três e o script só nas quatro edições; o git detecta
o rename pelo conteúdo. Os `sed` manuais, quando preferidos, ancoram em aspas e extensão
(`"path": "OLD.Report"`, `"displayName": "OLD"`, `"path": "../OLD.SemanticModel"`) para não casar
nome que é **prefixo** de outro. O script faz o mesmo por substituição exata do literal JSON, e
recusa se o valor aparecer mais de uma vez.

Nome novo que é prefixo do antigo vai por último numa onda de renames.

Registro: 2026-08 · observado, sem reprodução

## 3. Relatório fino e modelo compartilhado

Relatório fino não tem `.pbip` nem `.SemanticModel`. Rename = renomear a pasta `.Report` e trocar o
`displayName` do `.platform` (2 arquivos):

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/rename_pbip_project.py" "<pasta>/<nome>.Report" "<nome-novo>" --apply
```

**Renomear o modelo compartilhado obriga a repontar o `definition.pbir` de cada filho no mesmo
commit**; senão eles apontam para uma pasta que não existe. Ordem: rename do pai, rename dos
filhos, edição do `definition.pbir` de cada filho. O teste que pega o órfão de verdade:

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/scan_logical_ids.py" <pasta> --orphans
```

Registro: 2026-08 · observado, sem reprodução

## 4. Conferir o rename por hash de blob, não pela contagem de `R` do `git status`

- **Sintoma:** em lote de clones, parte dos arquivos aparece como `A` + `D` em vez de `R`.
- **Causa:** `.pbip` e `definition.pbir` de clones são quase idênticos **entre si**, e a heurística
  de rename do git emparelha entre projetos errados. É só metadado de exibição (o commit guarda
  árvore), mas invalida o sinal.
- **Correção:** comparar (caminho relativo normalizado, hash de blob) entre `HEAD` e o índice. Por
  projeto: mesma contagem de arquivos e **exatamente 4 blobs diferentes** (2 em relatório fino).

```bash
git -c core.quotepath=false ls-tree -r HEAD --format='%(objectname)|%(path)' -- "$D/$OLD.Report" "$D/$OLD.SemanticModel" "$D/$OLD.pbip" \
  | sed "s|$D/$OLD|@|" | sort > antes.txt
git -c core.quotepath=false ls-files -s -- "$D/$NEW.Report" "$D/$NEW.SemanticModel" "$D/$NEW.pbip" \
  | sed 's/^[0-7]* \([0-9a-f]*\) [0-9]\t/\1|/' | sed "s|$D/$NEW|@|" | sort > depois.txt
comm -13 antes.txt depois.txt                                         # esperado: 4 linhas (2 em fino)
git diff --cached -M -- "*/.platform" | grep -E "^[+-].*logicalId"    # esperado: vazio
```

Mais as provas de "só o nome mudou":

- `git diff --cached -M --numstat`: exatamente 4 arquivos com conteúdo alterado, o resto rename
  puro;
- `grep` do nome antigo em `*.pbip`, `.platform` e `*.pbir` vazio;
- CRLF preservado;
- validação diferencial igual (seção 12).

Registro: 2026-08 · observado, sem reprodução

## 5. Três armadilhas de caminho que fazem a conferência mentir

Todas deram falso positivo de "blob novo" em ondas diferentes. O rename estava certo; o script de
conferência é que mentia.

| Armadilha | O que quebra | Correção |
|---|---|---|
| Espaço no nome de **arquivo** | `git ls-files -s` emite `<modo> <hash> <estágio>` e só então o caminho, separado por **TAB**; cortar por espaço trunca nomes como `Script 1.tmdl` | `sed 's/^[0-7]* \([0-9a-f]*\) [0-9]\t/\1\|/'` |
| Acento no nome de **pasta** | o git escapa caminho não-ASCII, e `ls-tree` × `ls-files` escapam diferente; o `sed` de normalização não casa e todos os blobs viram "novos" | `git -c core.quotepath=false` nos dois |
| Espaço no nome de **pasta** | `for p in $(find ...)` estilhaça o caminho | `find ... -print0 \| while IFS= read -r -d '' p`, e citar tudo |

**Sintoma para reconhecer:** "blobs novos" igual ao **total** de arquivos do projeto. Rename não
altera o conteúdo de 142 arquivos; se a conta der isso, o bug é do script.

Registro: 2026-08 · observado, sem reprodução

## 6. Rename só de caixa no Windows não chega ao git

Com `core.ignorecase=true`, `git mv Nome nome` não faz nada. Em dois passos, por um nome temporário:

```bash
git mv Nome.Report tmp.Report && git mv tmp.Report nome.Report
git ls-files | grep -i nome        # conferir o que o git guardou
```

Vale para qualquer arquivo, não só projeto: tabela, role, perspectiva, cultura. Arquivo com caixa
diferente do objeto que ele declara (nome do `.tmdl` × nome na primeira linha) passa batido no
Windows e é cobrado depois pela ponta *case-sensitive* (Fabric, checkout em Linux, script que deriva
o nome do arquivo). O `rename_pbip_project.py` já faz o rename de disco em dois passos quando só a
caixa muda.

Registro: 2026-10 · observado, sem reprodução

## 7. O que não se toca ao renomear, clonar ou promover

- Ids de página e de visual (as pastas com hash).
- Os SVGs de fundo em `StaticResources/RegisteredResources/`, que seguem com o nome antigo.
- O `logicalId` (a não ser na receita de clone, seção 10).

Fica inconsistente e é inofensivo; arrumar é caro porque o nome está referenciado dentro dos
`visual.json`. Se o projeto for modelo compartilhado, incluir no mesmo commit o `definition.pbir` de
cada relatório derivado.

Nome com ponto (`_v3.1`) funciona no `validate` e em script com `Path.stem`; quebra em script que
faz `split(".")`.

Registro: 2026-08 · observado, sem reprodução

## 8. Mapa de nomes validado antes de renomear em massa

Antes de um rename em massa, um documento de-para com três colunas:

| Coluna | Conteúdo |
|---|---|
| Nome atual | o nome do `.pbip` hoje |
| Nome proposto | a aplicação da norma (é proposta, não decisão) |
| Nome comercial | como quem atende e o cliente chamam o painel; **é dele que sai o foco** do nome |

Marcadores úteis: `?` quando não dá para decidir sem o cliente; `fino` para relatório sem modelo
próprio; `excluir` para o que sai em vez de renomear.

O mapa é validado com o cliente **antes** de qualquer rename. Depois de executado, vira referência
fechada do de-para: projeto que nasceu depois com nome conforme **não entra** (senão um instantâneo
fechado vira cadastro vivo de todo relatório).

Registro: 2026-08 · observado, sem reprodução

## 9. Nomes de projeto, pasta e família

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- **Forma:** `<cliente>__<foco>[_vX.Y].pbip`. `<cliente>` é o nome curto do cliente final; o foco
  sai do nome comercial (como o cliente fala). `__` é o **único** separador entre cliente e foco:
  um segundo `__` deixaria o nome ambíguo, sem dar para saber onde o foco começa.
- **Caracteres:** minúsculas, sem acento, sem espaço, sem hífen, com `_` entre palavras. Pastas
  seguem a mesma regra. Motivo: caminho sem acento e sem espaço é uma conferência que ninguém
  precisa refazer (seção 5). Checável por script (NFD sem marcas `Mn`, espaço, `!= lower()`).
- **Versão:** sufixo com ponto (`_v3.1`), entra como está; derivado dele usa `_` simples.
- **Siglas do cliente ficam como estão.** Traduzir cria um nome que ninguém reconhece. Termo técnico
  que ninguém usa no dia a dia sai do nome.
- **Derivado** (relatório fino) usa `_` simples: a variante é mais palavras no mesmo foco. O
  parentesco se descobre pela estrutura (`definition.pbir`), não pelo nome. Pela mesma razão,
  **modelo compartilhado não se marca no nome**.
- **O foco não é imutável.** Painel que acumulou assuntos não cabe em nome curto: o foco é escolha
  de bom senso com quem atende o cliente, não derivação mecânica.
- **Famílias:** demonstração comercial = `demo__<foco>`; arquivo-pai de produto replicável =
  `template__<linha>`; clone do produto leva o marcador `template_` no início do foco
  (`<cliente>__template_<linha>`), o que permite `grep __template_` quando uma correção precisa
  chegar a todos. Clones fiéis têm contagens de desvio idênticas entre si: corrigir o pai e propagar
  resolve a família. Painel com a cara da linha mas sem o marcador fica fora da propagação;
  customizou, tira o marcador. Ver `replicable-template.md`.
- **Pastas:** pasta de topo = pasta conectada de um workspace (ver `git-integration.md` §2); mover
  pasta usa a mecânica do rename e não se mistura com ondas de rename de arquivo.
- **Prova:** `find . -name "*.Report"` sem nenhum nome fora da forma `__` (excluída a pasta de
  homologação).

Registro: 2026-08 · observado, sem reprodução

## 10. Clonar um projeto com identidade nova

Clonar = copiar `.pbip` + `.Report` + `.SemanticModel` para a pasta nova e:

1. ajustar os mesmos 4 ponteiros da seção 2 (o script de rename serve);
2. gerar `logicalId` novo **nos dois** `.platform` (`new_logical_id.py`);
3. trocar o parâmetro de cliente, se o modelo é um template (ver `replicable-template.md`);
4. provar: `scan_logical_ids.py --orphans` limpo e `git grep -n <id-novo>` mostrando que cada id só
   aparece no próprio arquivo;
5. `validate` diferencial contra um clone irmão (mesma contagem de diagnósticos, seção 12).

Conferência: nº de arquivos igual ao original, exatamente 4 blobs diferentes por projeto, CRLF
preservado, nenhum `.pbir` órfão.

**Armadilha de merge:** se a branch principal renomeou uma pasta com vários projetos, mover a pasta
inteira arrasta os vizinhos com o nome antigo. Mover só os caminhos do projeto e conferir os
`.platform` como `R100`.

**Clone muito defasado se re-clona, não se remenda.** Clonar do conteúdo versionado na branch
principal, não do que está aberto no Desktop.

Registro: 2026-08 · observado, sem reprodução

## 11. Criar projeto a partir do relatório em branco

O template `templates/blank-report/` do plugin é a base de um projeto novo.

1. Copiar a pasta; renomear arquivos e pastas; ajustar os 4 ponteiros (seção 2).
2. **Gerar `logicalId` novos** nos dois `.platform` e provar com `git grep -n <id>` que cada um só
   aparece no próprio arquivo.
3. O que o Desktop deve registrar faz-se **pela interface** e se lê depois: tema
   (`customTheme`), fundo SVG (o Desktop escolhe o nome do arquivo), GeoJSON da camada de
   referência.
4. Partições copiadas de outro modelo: conferir `queryGroup`; tabela de medidas com partição
   "Enter Data".

Registro: 2026-11 · observado, sem reprodução

## 12. Validação diferencial

`powerbi-report-author validate` costuma ter erros de tema pré-existentes em quase todo projeto,
então o valor absoluto não diz nada. O que vale é **antes × depois do mesmo item**, comparando
`errorCount`/`warningCount` e a contagem **por código de diagnóstico**. Igual = o rename não mexeu
em nada semântico.

```bash
powerbi-report-author validate "<pasta>/<nome>.pbip" --format json > antes.json   # fino: passar o .Report
```

Quando o schema do PBIR responde 404, `--no-schema` permite comparar do mesmo jeito.

Registro: 2026-08 · observado, sem reprodução
