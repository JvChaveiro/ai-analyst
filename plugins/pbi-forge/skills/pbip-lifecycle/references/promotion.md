# Promoção de um projeto da homologação para a produção

Receita de promoção de relatório Power BI entregue por *git integration*, com ou sem troca de nome.
Só faz sentido quando o cliente tem uma pasta de homologação ligada a um workspace de homologação;
sem isso, a promoção é só um rename (`rename-and-clone.md`).

O porquê (identidade do item) está em `item-identity.md`. O gate do *Update* e os limites do Fabric
estão em `git-integration.md`.

## 1. Regra de ouro: mover, não copiar

Promover **movendo** a pasta (`git mv`). Nunca copiar o conteúdo por cima da pasta de produção.

Copiar sobrescreve o `logicalId` de produção com o da homologação. O Fabric então recebe uma pasta
cujo nome colide com um item existente sob um id que ele não conhece e trata como item novo.

Se a cópia for inevitável, os dois `.platform` têm que ficar com o `logicalId` que o **workspace de
produção** conhece (o que já estava na pasta de produção), não o que veio da homologação.

Um projeto de homologação funciona bem para mover quando nasceu como cópia da produção: ele carrega
os ids de produção, e o mesmo `logicalId` em dois workspaces diferentes é inofensivo. Projeto de
homologação que não nasceu assim precisa receber os ids de produção à mão antes de mover.

Registro: 2026-08 · observado, sem reprodução

## 2. Receita passo a passo (com troca de nome)

Pré-requisito: Power BI Desktop fechado ou aberto em outro projeto. Variáveis:

```bash
OLD="cliente_relatorio"          # nome atual em produção
SRC="cliente_relatorio_v2"       # nome da pasta na homologação
NEW="cliente__relatorio_v2"      # nome alvo (ver rename-and-clone.md §9)
DEST="cliente/subpasta"          # pasta de produção
```

```bash
# 0. pré-requisitos
git status --porcelain             # tem que sair vazio
git checkout -b promote-<slug>

# 1. baseline de validação do projeto da homologação (diferencial)
powerbi-report-author validate "homolog/$SRC.pbip" --format json > base.json

# 2. apagar a produção antiga: git rm NÃO basta (seção 3)
git rm -r --quiet "$DEST/$OLD.Report" "$DEST/$OLD.SemanticModel" "$DEST/$OLD.pbip"
rm -rf "$DEST/$OLD.Report" "$DEST/$OLD.SemanticModel"
ls -d "$DEST/$OLD."* 2>/dev/null   # TEM que sair vazio antes de seguir

# 3. mover para a pasta de produção (ainda com o nome de origem)
git mv "homolog/$SRC.Report"        "$DEST/$SRC.Report"
git mv "homolog/$SRC.SemanticModel" "$DEST/$SRC.SemanticModel"
git mv "homolog/$SRC.pbip"          "$DEST/$SRC.pbip"

# 4. renomear para o nome alvo: 3 renames + os 4 ponteiros (é tudo o que muda de conteúdo)
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/rename_pbip_project.py" "$DEST/$SRC.pbip" "$NEW" --apply

# 5. conferência
grep -rn "$SRC" "$DEST/$NEW.pbip" "$DEST/$NEW.Report/definition.pbir" \
                "$DEST/$NEW.Report/.platform" "$DEST/$NEW.SemanticModel/.platform"   # vazio
grep -n logicalId "$DEST/$NEW.Report/.platform" "$DEST/$NEW.SemanticModel/.platform" # iguais aos de antes

# 6. validação diferencial
powerbi-report-author validate "$DEST/$NEW.pbip" --format json > depois.json
#    errorCount/warningCount IDÊNTICOS aos de base.json. Diagnóstico novo = ponteiro errado.
git status --short | awk '{print $1}' | sort | uniq -c
#    esperado: só R (renames) e D (deleções do projeto antigo). Nada de A em massa.
```

Modelo compartilhado: acrescentar o `definition.pbir` de cada relatório derivado no mesmo commit.

Registro: 2026-08 · observado, sem reprodução

## 3. Armadilha: arquivos ignorados sobrevivem ao `git rm`, e o `git mv` aninha com exit 0

- **Sintoma:** projeto inválido, com `$NEW.Report/$SRC.Report/...` e o `cache.abf` do modelo
  **antigo** dentro do novo.
- **Causa:** `**/.pbi/localSettings.json` e `**/.pbi/cache.abf` estão no `.gitignore` (o cache tem
  dados). Então:
  1. `git rm -r` só remove o que está no índice; esses dois sobrevivem e a pasta continua existindo;
  2. `git mv origem destino`, com o destino já sendo um diretório, move **para dentro** dele (como o
     `mv` do Unix);
  3. os dois comandos retornam **exit 0**: não há erro para o script parar.
- **Correção:** `rm -rf` das pastas antigas e o guard `ls -d` vazio **antes** do `git mv`.

Registro: 2026-09 · observado, sem reprodução

## 4. Armadilha inversa: pasta que existe no disco e não na branch

Pelo mesmo motivo (o cache é ignorado), trocar de branch deixa pastas `.Report`/`.SemanticModel`
contendo só o cache. Parecem projeto quebrado e enganam inventário.

Antes de promover, conferir se a pasta de destino existe **na árvore da branch**
(`git ls-tree HEAD <pasta>`), não só no disco. Se a branch é anterior a um rename de pasta, fazer o
merge da branch principal primeiro.

Registro: 2026-09 · observado, sem reprodução

## 5. O gate depois do merge, e a exceção do workspace novo

Depois do merge, abrir *Source control* no workspace de produção e **olhar antes de aplicar**
(`git-integration.md` §5):

- 2 linhas modificadas, com o nome novo: casou pelo `logicalId`; pode aplicar;
- 4 linhas (2 excluídos + 2 novos) ou tela de conflito: não casou; não aplicar; ajustar o `logicalId`
  do `.platform` para o que o workspace conhece.

**Exceção: promoção para um workspace onde o item ainda não existe** (primeiro relatório de um
cliente numa pasta conectada que nada no workspace carrega com aquele `logicalId`). A tabela acima
**não se aplica**: o esperado é **2 linhas de item novo** no workspace de destino e **2 de excluído**
no de homologação. É resultado correto, não conflito. Os três ids do Embedded mudam, e credencial,
refresh e permissões se refazem no workspace novo (`git-integration.md` §6).

Registro: 2026-10 · observado, sem reprodução

## 6. Sincronizar também o workspace de homologação

Depois da promoção, o item aparece como **excluído** no workspace de homologação. É o esperado,
porque a pasta saiu da homologação. Fazer o *Update* lá também.

Registro: 2026-08 · observado, sem reprodução

## 7. Anatomia dos casos que deram errado

| Caso | O que houve | Lição |
|---|---|---|
| "Inserir mudanças da homologação em produção" por cópia | trocou o `logicalId` de produção pelo da homologação; horas depois o conserto renomeou para `_v2` mantendo o id errado: item novo, ids novos, o antigo excluído à mão | sufixo `_v2` pode ser **cicatriz de diagnóstico**, não versão de produto; conferir a história do nome antes de herdá-lo |
| Mesma operação, outro relatório | de novo cópia por cima, ids trocados, ajuste de nome no mesmo dia | copiar por cima é o padrão do erro, não o acidente |
| Promoção por `git mv` de uma cópia que já carregava os ids de produção | 2 linhas em Updates, sincronizou sem conflito | o caso limpo é `git mv` com id herdado |

Um precedente "limpo" de *deploy* de item **novo** não serve de referência para rename de item no
ar: não havia o que colidir.

Registro: 2026-08 · observado, sem reprodução

## 8. A homologação é uma etapa do fluxo, não uma pasta a padronizar

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O projeto sai da pasta de homologação para a pasta do cliente **como parte da promoção**. O nome se
acerta ao promover, não antes. Prova de conceito de prospect fica na homologação sem renomear até
fechar negócio.

Registro: 2026-08 · observado, sem reprodução

## 9. Fechamento

- O commit e o *Update* seguem o modo de entrega do cliente (`delivery-modes.md` §2).
- Se a promoção mudar o nome da **pasta conectada** (não é o caso da promoção comum, que mexe em
  subpasta), a conexão de *git integration* precisa ser refeita: `git-integration.md` §2.
- Documentação gerada a partir do repositório que depende do nome ou do caminho do relatório precisa
  ser atualizada (`git-integration.md` §3).
- Antes de mover: conferir duplicidade de `logicalId` (`scan_logical_ids.py`), consumidores do
  modelo (skill `table-usage`), caminho ≤ 250 caracteres e ≤ 1.000 itens por workspace
  (`git-integration.md` §7).

Registro: 2026-10 · observado, sem reprodução
