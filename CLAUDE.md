# ai-analyst — roteador das sessões

Repositório público de ferramenta: o plugin `pbi-forge` (Power BI com Claude Code) e o método de
trabalho em volta dele. **A sessão abre aqui.** O trabalho de cada cliente vive em `clients/<nome>/`,
pasta **ignorada pelo git**.

## Onde está cada coisa

| Caminho | O que é |
|---|---|
| `plugins/pbi-forge/` | o plugin: skills, convenções, hooks, comandos, templates, temas (ver o README dele) |
| `showcase/` | galeria de visuais com dados sintéticos (portfólio e banco de provas) |
| `docs/working-method.md` | spec × plano, formato do plano executável, Review Focus, gates |
| `docs/client-work.md` | como começar um trabalho em `clients/` e o fluxo git por modo de entrega |
| `docs/machine-setup.md` | Windows, CLIs do Power BI, Claude Code, conector MySQL, SSL/TLS, DPAPI, Desktop Bridge |
| `docs/ideas.md` | ideias de ferramenta ainda não construídas |
| `docs/specs/`, `docs/plans/` | specs e planos de trabalho do próprio `ai-analyst` |
| `setup/` | `user-CLAUDE.md` (estilo de trabalho pessoal) e `user-settings.example.json` |
| `clients/` | trabalho de cliente (ignorado); o `README.md` dela explica o modelo de `NOTES.md` |

## Regras

- **Power BI segue as skills `pbi-forge:*`** (`power-query`, `semantic-model`, `report-inspector`,
  `report-layout`, `report-mockup`, `report-visuals`, `report-docs`, `pbip-lifecycle`, `table-usage`; tema por
  `/pbi-forge:theme-update`). **Se elas não estiverem disponíveis na sessão, avise que o plugin
  precisa ser instalado** (`SETUP.md`). Skills da Microsoft vêm do plugin
  `powerbi-authoring@fabric-collection` e nunca são copiadas para cá.
- **Cliente primeiro.** Antes de trabalhar em `clients/<nome>/`, leia o `NOTES.md` dele: convenção do
  cliente prevalece sobre o estilo da casa (seção `> **Estilo da casa**`); fato da ferramenta não tem
  exceção.
- **Repositório público: nada de cliente, empregador anterior, pessoa ou caminho de máquina** em
  arquivo versionado, em exemplo, em mensagem de commit ou em issue. Exemplos usam `dim_customer`,
  `fact_sales`, "Cliente Exemplo".
- **Nunca versionar nada de `clients/`** além do `README.md`, nem `.pbix`, `.pbit`, `.abf`, extração
  ou planilha (o `.gitignore` já barra; confira `git status` antes de commitar).
- **Git deste repositório:** commit direto na `main`, seguido de `git pull --rebase` e `git push`,
  sem perguntar (é repositório de ferramenta, não canal de entrega); `git pull` antes de começar.
  Mensagem em inglês, gitmoji, verbo no presente; nunca `fix`/`close`/`resolve` logo antes de
  `#<id>`. A régua de commit do `setup/user-CLAUDE.md` vence o "commit the design doc" de skills de
  terceiros (por exemplo, `brainstorming`).
- **Git dentro de `clients/<nome>/` segue o modo de entrega do cliente**, registrado no `NOTES.md`:
  *git integration* é canal de entrega (branch, PR, commit só autorizado, push e stage do humano);
  publicação pelo Desktop e arquivo têm versionamento local opcional, nunca no `ai-analyst`. Detalhe
  em `docs/client-work.md`.
- **Spec × plano.** Trabalho grande gera spec (decisão, sobrevive) e plano (execução, descartável),
  com data na frente do nome: `docs/specs/` e `docs/plans/`; trabalho de cliente, dentro de
  `clients/<nome>/`. Trabalho pequeno não precisa de nenhum. Formato em `docs/working-method.md`.
- **Mudança no plugin** segue `plugins/pbi-forge/MAINTENANCE.md` (edição na fonte, nunca no cache;
  seções numeradas não se renumeram). Fato de Power BI descoberto no trabalho: `/pbi-forge:lesson`.
- **Este `CLAUDE.md` não recebe notas de tópico:** receita, troubleshooting e insumo de trabalho
  não iniciado vão no documento do tema, não aqui. Muda só quando mudam a estrutura ou uma convenção
  de todas as sessões.
- Documentação em português (PT-BR); nomes de arquivo, skill e comando em inglês.
