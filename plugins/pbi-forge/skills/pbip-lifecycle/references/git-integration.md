# Git integration do Fabric: pasta conectada, gate do *Update*, limites e baixa

Mecânica do vínculo entre o repositório e o workspace, para quem entrega por *git integration*.
O porquê (identidade do item) está em `item-identity.md`.

## 1. Fluxo: dois estados convivem

```
commit na branch → PR → merge na branch principal → Update no painel de Source control do workspace
```

O *Update* **não é automático**. Convivem dois estados (a branch principal e o Serviço), e o
cliente só vê o do Serviço. Nada chega ao cliente por *Publish* do Desktop **neste modo**. Os
outros modos de entrega estão em `delivery-modes.md`.

Registro: 2026-08 · observado, sem reprodução

## 2. Pasta conectada × subpasta

Duas operações diferentes, com custos diferentes.

|  | Subpasta dentro da pasta conectada | Pasta conectada |
|---|---|---|
| O que é | pasta de workspace | a pasta que a conexão de *git integration* aponta |
| Rename | *Update* normal; o item mantém o id | **`Invalid folder path`** no *Update* |
| Custo | nenhum | *Disconnect* + reconectar apontando o nome novo |

Os caminhos internos (`.pbip`, `.pbir`) são relativos ao projeto, então mover pasta não altera
conteúdo (só renames puros).

**Como descobrir qual é a pasta conectada:** é a que aparece como raiz nos commits feitos pelo
próprio Fabric:

```bash
git log --grep="Committing" -i --name-only
```

### Procedimento de reconexão

O campo "Git folder" é **somente leitura** no painel de conexão. O caminho é:

1. **Disconnect workspace.** Não apaga item nenhum. O aviso sobre *branch workspace* só importa se
   houver workspace derivado; confirmar antes.
2. Reconectar com o **Git folder novo**.
3. O Fabric pergunta a direção do sync. Escolher **"Sync content from Git into this workspace"**.
   A outra opção commitaria o estado do workspace, com os nomes antigos, direto na branch principal,
   sem PR.
4. O aviso "This will override all items in this workspace" é sobre **conteúdo, não identidade**:
   os três ids do Embedded saem idênticos aos de antes.

Registro: 2026-08 · observado, sem reprodução

## 3. Depois de renomear pasta: duas consequências previsíveis

- **Pasta vazia no workspace não é apagada automaticamente** (comportamento documentado do Fabric).
  As antigas sobram vazias e removem-se à mão.
- **Artefato derivado que se baseia em `git log -- <pasta>`** (contexto ou documentação gerada a
  partir do repositório) fica desatualizado para todos os itens dentro da pasta, mesmo os que não
  foram renomeados, porque o histórico da pasta avançou.

Registro: 2026-08 · observado, sem reprodução

## 4. O guard do Fabric só cobre colisão de nome + tipo

O Fabric **recusa em vez de recriar em silêncio** quando um item adicionado e um excluído têm o
mesmo nome e tipo:

> *We can't update from Git because one item was added and another with the same name and type was
> deleted. Rename one of them and try again.*

Isso torna o *Update* uma **sonda segura**, mas só até aí. Quando o nome muda **junto** com o id, o
guard não dispara e o item é recriado sem aviso. Da documentação do Fabric:

> *Git operations (such as Undo or Update from Git) re-create deleted items by assigning a new item
> ID.*

Registro: 2026-08 · documentação Microsoft

## 5. O gate do *Update*: contar as linhas antes de aplicar

Em *Source control → Updates*, ler como o item aparece **antes de aplicar**:

| O que aparece | Significado | Ação |
|---|---|---|
| **2 linhas** por projeto completo (Report + Model), modificado | casou pelo `logicalId`; rename em lugar, ids preservados | aplicar |
| **1 linha** por relatório fino | idem (só tem Report) | aplicar |
| **4 linhas** (2 excluídos + 2 novos), ou tela de conflito | não casou; o item será recriado, ids novos, Embedded quebra | **não aplicar**; ajustar o `logicalId` do `.platform` para o que o workspace conhece |

Conflito não se resolve na tela: é sinal de que o `.platform` está errado. Aceitar "a versão do
git" foi o que criou item duplicado num caso real.

Exceção (workspace onde o item ainda não existe): `promotion.md` §5.

As duas condições de erro do Serviço (mesmo nome + tipo; mesmo `logicalId`) são checáveis no
repositório, por pasta conectada, antes do sync (`scan_logical_ids.py`).

Registro: 2026-08 · observado, sem reprodução

## 6. Quando a recriação do item é inevitável: pagar de olhos abertos

Não existe trocar id preservando o item. Quando a recriação é inevitável (rotacionar id de item
vinculado, promover para workspace novo):

1. Anotar os **três ids do Embedded antes**: `groups/`, `datasets/` (modelo) e `reports/`.
2. Depois do sync, reapontar o vínculo na **aplicação que embeda** (ids novos).
3. Refazer **credencial da fonte de dados**, **agendamento de refresh** e
   **permissões/compartilhamento**: nunca estão no git.

Registro: 2026-08 · observado, sem reprodução

## 7. Limites do Fabric a conferir antes do sync

| Limite | Como conferir |
|---|---|
| Caminho completo ≤ **250 caracteres** | `git ls-files \| awk 'length($0)>250'` |
| **1.000 itens** por workspace | contagem de `.platform` por pasta de topo |
| Nome de item não pode terminar em `.` ou espaço, nem ter `":<>\|*?` | senão o Fabric renomeia a pasta para o `logicalId` + tipo |
| `.pbip` **não é item do Fabric** | o Fabric só vê `.Report` e `.SemanticModel`: o painel conta 2 por projeto, não 3 |

Conferir contra a documentação atual do Fabric: limites mudam.

Registro: 2026-08 · documentação Microsoft

## 8. Dois estados convivem: a consequência prática

Como o cliente só vê o estado do Serviço, "está na branch principal" não é "está entregue". A
conferência de uma entrega é o **artefato publicado** (item no Serviço, versão que o cliente abre),
não o log verde de uma automação nem a presença do commit.

Uma automação de publicação com destino errado já falhou em silêncio por meses com o pipeline
verde. Para qualquer publicação: conferir o que foi publicado.

Registro: 2026-08 · observado, sem reprodução

## 9. Baixa completa de um relatório

Ordem:

1. tirar o relatório do portal ou da aplicação de consumo;
2. apagar o projeto do repositório (por branch + PR, se a branch principal é canal de entrega);
3. como a pasta é conectada ao workspace, o merge + *Update* remove os itens do Serviço;
4. a pasta conectada e o workspace **continuam existindo**; pasta vazia não some sozinha.

Se a decisão for apagar o **workspace inteiro**, o *Update* é dispensável (apagar o workspace leva
itens e conexão): PR primeiro, para o repositório refletir a realidade, depois a baixa do
workspace. **Decidir "esvaziar ou apagar o workspace" antes de começar.**

Registro: 2026-10 · observado, sem reprodução

## 10. Checklist antes de excluir um relatório

1. Confirmar com o responsável do cliente que o relatório não é usado. Dado de acesso corrobora,
   mas não decide.
2. Conferir se está publicado no Serviço: apagar do repositório **não** apaga do Serviço (exceto em
   pasta conectada por *git integration*, onde merge + *Update* remove).
3. Conferir documentação apontando para ele: doc órfã é o mesmo problema.
4. Exclusão é sempre decisão e commit humanos, nunca automatizada.

O git torna a exclusão reversível; o irreversível é o usuário perder acesso sem aviso. "Inativar"
e "apagar" são ações em lugares diferentes (portal, Serviço, repositório): dizer qual delas.

Registro: 2026-08 · observado, sem reprodução

## 11. Inventário de projetos pelo sistema de arquivos

Para auditar um repositório PBIP herdado, o passo 0 é o inventário pelo sistema de arquivos, não
pela lista de `.pbip`: por pasta, tem `.pbip`? tem `definition.pbir` e `.platform`? PBIR novo ou
legado (`report.json`)? Naturezas de projeto e receita em `rename-and-clone.md` §1.

Registro: 2026-08 · observado, sem reprodução
