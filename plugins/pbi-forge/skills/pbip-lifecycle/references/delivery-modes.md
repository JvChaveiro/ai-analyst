# Modos de entrega e o fluxo git de cada um

O repositório **não presume** modo de entrega. O modo é combinado com cada cliente e registrado em
`clients/<nome>/NOTES.md`. Este arquivo descreve os três modos e a regra de git que acompanha cada
um. A regra de git **segue o acoplamento**: o que decide a política é o quanto a branch principal
está ligada ao que o cliente enxerga.

## 1. Os três modos

| Modo | Como o relatório chega ao cliente | A branch principal é canal de entrega? |
|---|---|---|
| **Publicação pelo Desktop** | *Publish* do Power BI Desktop para o workspace | não |
| ***Git integration*** | merge na branch conectada + *Update* no workspace | **sim** |
| **Arquivo** | `.pbix`/`.pbip` entregue ao cliente (e-mail, pasta compartilhada) | não |

Deployment pipelines do Fabric são uma variação do modo com workspace: a promoção entre estágios
substitui o *Publish*, e a regra de git é a do modo de publicação.

Registro: 2026-11 · observado, sem reprodução

## 2. *Git integration*

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Fluxo de entrega e mecânica: `git-integration.md` §1 e `promotion.md`.

Regras de git para o repositório do cliente:

- **A branch principal é canal de entrega.** Commit ruim nela chega ao cliente. Todo trabalho nasce
  em **branch própria** e entra por **PR**, inclusive quando a mudança é "só um arquivo de
  configuração".
- **Commit** só quando o pedido autoriza ("pode fazer os commits"). Sem autorização, o agente edita,
  valida e entrega a mensagem de commit como **texto**. "Me manda uma mensagem de commit" é texto,
  não execução.
- **Push nunca é do agente.** O João confere no Desktop antes. Sequência de comandos para colar
  termina em `git status` + `git log --oneline`, **sem push** (um push no fim já levou um filtro
  vazio).
- **Staging** é o checkpoint de "lote validado" do João: o agente não stageia por conta própria nem
  desfaz o stage dele.
- Trava opcional: `deny: Bash(git commit *)` no `settings.local.json` do trabalho. Se bloquear,
  avisar; não contornar.
- **Não usar o Serviço como via de correção.** Defeito previsível (clone, `logicalId` duplicado) se
  corrige no repositório, em branch, antes do sync (`item-identity.md` §5).
- **Worktree por tarefa**, fora do repositório do cliente (para não commitar infraestrutura lá),
  criada com `--no-track` a partir da branch principal remota, conferindo antes se a branch já
  existe. Push sempre com destino explícito (`git push origin <local>:refs/heads/<remota>`).
- Trabalho em ondas vai em **uma branch só**: o que o Serviço faz é decidido no *Update* por
  workspace, independente da fronteira do PR. Problema no *Update* de um workspace se corrige com
  commit de acerto na mesma branch.

Registro: 2026-11 · observado, sem reprodução

## 3. Publicação pelo Desktop

O Desktop publica o que está aberto; não há branch principal a proteger.

- Versionamento local é **opcional**, dentro da pasta do trabalho (`clients/<nome>/`), nunca no
  repositório `ai-analyst`.
- Como não há *Update* nem `logicalId` casando pasta com item, o risco principal é publicar por
  cima do item errado: conferir workspace e nome do relatório antes de publicar, e conferir o
  artefato publicado depois.
- Ids do Embedded, se houver, são os do item no workspace: anotar antes de republicar com outro
  nome ou em outro workspace.

Registro: 2026-11 · observado, sem reprodução

## 4. Arquivo

- Entrega do `.pbix`/`.pbip` ao cliente; o cliente publica (ou não).
- Versionamento local opcional, dentro da pasta do trabalho. **Nunca** versionar `.pbix`, extração
  nem planilha com dado de cliente no `ai-analyst` (o `.gitignore` já protege `clients/`).
- Conferir antes de entregar que o cache (`cache.abf`, que guarda dados) não carrega dado que o
  destinatário não deveria ver.

Registro: 2026-11 · observado, sem reprodução

## 5. Escolhendo e registrando

1. Perguntar ao cliente como o relatório chega a quem o usa (e se há Embedded).
2. Registrar em `clients/<nome>/NOTES.md`: modo, workspace, quem faz o *Update* ou a publicação,
   fluxo git.
3. Em *git integration*, rodar `scan_logical_ids.py` antes do primeiro sync e a cada clone.
4. Conferir, depois de cada entrega, o **artefato publicado** (item no Serviço, o que o cliente
   abre), não o log verde.

Registro: 2026-11 · observado, sem reprodução
