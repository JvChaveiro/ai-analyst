# ai-analyst

Ambiente para trabalhar **Power BI (PBIP, PBIR e TMDL) com o Claude Code**: um plugin com skills,
convenções, hooks, comandos, templates e temas, mais o método de trabalho em volta dele e uma galeria
de visuais com dados sintéticos.

O repositório é de **ferramenta**. O trabalho de cada cliente fica em `clients/<nome>/`, pasta
ignorada pelo git, e nunca entra aqui.

## O plugin `pbi-forge`

Cobre as camadas de um projeto Power BI: consultas M, modelo semântico e DAX, layout e visuais do
relatório (30 tipos), tema, documentação em etapas com validação, ciclo de vida do projeto
(identidade de item, rename, promoção, modos de entrega) e uso de tabela. A lista completa, o fluxo
de manutenção e o sistema de lições estão em
[`plugins/pbi-forge/README.md`](plugins/pbi-forge/README.md) e
[`plugins/pbi-forge/MAINTENANCE.md`](plugins/pbi-forge/MAINTENANCE.md).

Instalação a partir do GitHub (escopo de usuário, para valer em qualquer sessão):

```bash
claude plugin marketplace add <usuario>/ai-analyst
claude plugin install pbi-forge@ai-analyst --scope user
```

Pré-requisitos (Windows, Power BI Desktop, Node, Python, CLIs do Power BI, Claude Code) em
[`docs/machine-setup.md`](docs/machine-setup.md). Passo a passo do repositório em
[`SETUP.md`](SETUP.md). As skills de Power BI da Microsoft vêm do plugin
`powerbi-authoring@fabric-collection` e não são copiadas para cá.

## Estrutura

```
ai-analyst/
├── CLAUDE.md                 ← roteador e regras das sessões
├── SETUP.md                  ← passos de instalação no ambiente pessoal
├── THIRD_PARTY_NOTICES.md    ← atribuições (Tabler Icons, schema de tema da Microsoft)
├── .claude/settings.json     ← marketplace local, plugins externos, permissões de leitura
├── .claude-plugin/           ← marketplace "ai-analyst"
├── plugins/pbi-forge/        ← o plugin
├── showcase/                 ← galeria de visuais (dados sintéticos)
├── setup/                    ← estilo de trabalho pessoal e exemplo de settings do usuário
├── docs/                     ← método, trabalho de cliente, preparo de máquina, ideias, specs e planos
└── clients/                  ← trabalho de cliente (ignorado pelo git; só o README é versionado)
```

## Método

[`docs/working-method.md`](docs/working-method.md) descreve a separação entre spec (decisão) e
plano (execução), o formato do plano executável e os gates.
[`docs/client-work.md`](docs/client-work.md) descreve como começar um trabalho de cliente e o fluxo
git de cada modo de entrega. [`docs/ideas.md`](docs/ideas.md) lista o que ainda não foi construído.

## Licença

Todos os direitos reservados. O código pode ser lido, mas não reaproveitado sem autorização. O
conteúdo de terceiros mantém as licenças originais, listadas em
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).
