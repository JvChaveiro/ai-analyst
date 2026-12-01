# Identidade de item: como o repositório se liga ao Power BI Serviço

Referência do vínculo entre uma pasta do repositório e um item de workspace no Power BI Serviço
(Fabric *git integration*). Responde a uma pergunta só, que aparece em toda mudança de nome, pasta
ou id: **esta mudança preserva ou destrói a identidade do item?**

Destruir identidade não é erro de git: é o item ser **recriado** no Serviço, com ids novos. Isso
quebra o Embedded do cliente (os ids gravados na aplicação deixam de existir) e derruba credencial
da fonte, agendamento de refresh e permissões, que nunca estão no git.

Complementos: `rename-and-clone.md` (receitas de rename e clone), `promotion.md` (homologação →
produção), `git-integration.md` (pasta conectada, gate do *Update*, limites do Fabric).

## 1. O que é a identidade

Com *git integration*, cada pasta de topo do repositório é a **pasta conectada** de um workspace.
Dentro dela, cada `.Report` e cada `.SemanticModel` é um item, e o que amarra a pasta ao item do
workspace é o **`logicalId`** do arquivo `.platform` do item: **não** o nome, **não** o caminho.

O `.pbip` não é item do Fabric (ver `git-integration.md` §7).

Fluxo de entrega nesse modo: ver `delivery-modes.md` §2.

Registro: 2026-08 · observado, sem reprodução

## 2. `logicalId` e o id do Serviço: mesmo GUID, 16 bytes invertidos

O `reportId` e o `datasetId` que o Embedded usa são o `logicalId` com os **16 bytes invertidos**.
A conversão é simétrica:

```python
import uuid

def flip(g):
    """logicalId <-> id do item no Serviço."""
    return str(uuid.UUID(bytes_le=uuid.UUID(g).bytes_le[::-1]))
```

Buscar no repositório o id que o Serviço mostra não acha nada porque a busca é **literal**, não
porque não haja vínculo.

### Impressão digital, não invariante

O Fabric cunha `id = flip(logicalId)` **no momento em que cria o item**. Os dois seguem casados
enquanto nada os perturbar, e **qualquer recriação desacopla, sem volta** (conversão PBIR → PBIX →
PBIR, migração de formato, colisão de id, rotação de `logicalId`).

| Resultado de `flip(logicalId) == id do Serviço` | O que prova |
|---|---|
| Bate | o item **não foi recriado** desde a criação; a identidade está ancorada no repositório |
| Não bate | nada sobre a estabilidade atual; só que houve desacoplamento em algum momento |

O flip serve como **evidência**, não como previsão (a previsão "o id esperado é X" falhou no
primeiro teste real). A verificação confiável de qualquer mudança continua sendo **anotar os três
ids do Embedded antes** (workspace/`groups`, modelo/`datasets`, relatório/`reports`) **e conferir
depois**.

Registro: 2026-08 · observado, sem reprodução

## 3. O que preserva e o que destrói a identidade

| Operação | Identidade | Por quê |
|---|---|---|
| Renomear item (pasta `.Report`/`.SemanticModel`, `displayName`) | preserva | o `logicalId` não muda; o Fabric casa por id e atualiza em lugar |
| Renomear ou mover subpasta dentro da pasta conectada | preserva | é pasta de workspace; o item mantém o id |
| Renomear a pasta conectada | preserva, mas exige reconexão | ver `git-integration.md` §2 |
| Mover projeto com `git mv` | preserva | o `.platform` viaja junto |
| Promover **copiando** conteúdo por cima | destrói | sobrescreve o `logicalId` de produção com o da origem |
| Rotacionar `logicalId` de item **já vinculado** | destrói | é trocar a identidade: o item é excluído e recriado |
| Rotacionar `logicalId` de item **nunca vinculado** | de graça | não há vínculo a romper; a janela fecha no primeiro sync |
| Clonar projeto copiando a pasta | herda o id do original | é a armadilha da seção 4 |

**Corolário:** rename não quebra o Embedded, por construção: não toca no `logicalId`. Em dezenas de
renames reais nenhum id de Serviço mudou. O que recria item é rotação de id, não rename.

Registro: 2026-08 · observado, sem reprodução

## 4. Clonar copiando a pasta herda o `logicalId` (armadilha nº 1)

- **Sintoma:** sync recusado, item duplicado ou item recriado.
- **Causa:** "criar a v2" ou "criar o clone do cliente" é copiar a pasta, e a cópia leva o mesmo
  `logicalId` nos dois `.platform`. O Serviço passa a ver dois itens com o mesmo id no mesmo escopo.
  A mensagem de erro fala de nome; a raiz é o id.
- **Escopo:** duplicidade em workspaces diferentes é inofensiva (o escopo é o workspace). No mesmo
  workspace estoura no primeiro sync.
- **Correção:** gerar `logicalId` novo (um `uuid4` por arquivo) nos dois `.platform` do clone faz
  parte da receita de clonar (seção 7). O original mantém o id.

**Varredura, 100% repositório, sem acesso ao Fabric.** Rodar antes de qualquer sync grande e antes
de mover, consolidar ou clonar:

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/scan_logical_ids.py" <pasta> --orphans
```

O script imprime, para cada id repetido, a pasta de topo de cada ocorrência (cada pasta de topo é
um workspace). Saída com código 1 quando há duplicado. Esses são exatamente os dois erros que o
Fabric recusa:

- mesmo `displayName` + tipo no mesmo workspace;
- mesmo `logicalId` no mesmo workspace.

Versão de uma linha, sem o script:

```bash
grep -rh --include=".platform" '"logicalId"' . | sed 's/.*: *"//;s/".*//' | sort | uniq -d
```

Registro: 2026-08 · observado, sem reprodução

## 5. `Auto fixing` é commit direto na branch principal

- **Sintoma:** aparece no histórico um commit `Auto fixing #N items`, só com `.platform`, sempre em
  pares Report + Model, com **um pai só** e sem PR.
- **Causa:** o Serviço "conserta" sozinho `logicalId` duplicado gravando direto na branch conectada.
- **Por que importa:** isso fura a política de branch → PR e esconde no Serviço um defeito que é do
  repositório.
- **Correção:** se o problema é previsível (clone, cópia), antecipar a correção no repositório, em
  branch, antes de sincronizar. Não usar o Serviço como via de correção.
- **Como conferir:** `git rev-list --parents -n1 <commit>` mostra um único pai.

Registro: 2026-08 · observado, sem reprodução

## 6. Quem vincula primeiro fica com o id em silêncio

`Auto fixing` só aparece quando o id que chega **colide com um já vinculado** no mesmo escopo. O
primeiro a vincular fica com o id **sem gerar commit nenhum**. Ler "sem `Auto fixing`" como "nunca
sincronizou" custa um sync recusado.

- **Prova de vínculo:** o `ObjectId` no painel ou no erro de *git integration*. `00000000-…` é item
  novo; qualquer outro valor é item já vinculado. Ou o teste do flip (seção 2), quando bate.
- **Saída quando um item vinculado precisa trocar de id:** só com **nome diferente** o Serviço
  aceita a troca (antecipar o rename no mesmo commit). Se o Serviço recusa com "same name and type",
  é rename + id novo no mesmo commit.
- **Item recriado de qualquer jeito:** custo e checklist em `git-integration.md` §6.

Registro: 2026-08 · observado, sem reprodução

## 7. Trocar o `logicalId` por substituição de bytes

Substituir a string do GUID em bytes (36 → 36 caracteres), um `uuid4` por arquivo. **Nunca**
reescrever o JSON nem passar por `sed`: pode achatar o CRLF. Assim BOM, CRLF e o resto do
`.platform` ficam intactos.

```bash
python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/new_logical_id.py" "<pasta>.Report" "<pasta>.SemanticModel"
```

Conferir depois:

- só `.platform` foram alterados;
- uma linha por arquivo (a do `logicalId`);
- contagem de CR igual à de um `.platform` não tocado;
- JSON válido;
- `scan_logical_ids.py` sem duplicado.

Só em item **nunca vinculado** (clone novo). Item cujo id está amarrado a item real do workspace
não se toca.

Registro: 2026-08 · observado, sem reprodução

## 8. Id de arquivo-pai é imutável; quando colide, rotaciona-se o clone

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Em um produto replicável (ver `replicable-template.md`), o arquivo-pai **mantém o `logicalId`
original para sempre**; quem recebe id novo é o clone. Razão de arquitetura: id de pai estável é
âncora de rastreabilidade da linhagem. Se o pai mudasse de id, os clones futuros descenderiam de um
id diferente dos históricos.

Registro: 2026-08 · observado, sem reprodução
