# pbi-forge — Power BI com Claude Code

Plugin do Claude Code para trabalhar projetos Power BI (PBIP/PBIR/TMDL): Power Query, modelo
semântico, DAX, layout e visuais de relatório, tema, documentação e ciclo de vida de projeto
(identidade, rename, promoção, entrega). Vive no repositório `ai-analyst` e é distribuído pelo
marketplace `ai-analyst`, declarado na raiz dele (`.claude-plugin/marketplace.json`).

Instalado no escopo do usuário, vale em **qualquer** sessão, inclusive dentro de `clients/<nome>/`.
O trabalho de cliente fica em `clients/` (ignorado pelo git); o plugin traz só o método, as
convenções e as ferramentas.

## O que tem

| Peça | Uso |
|---|---|
| `pbi-forge:power-query` | consultas M, partições, expressões, parâmetros, diagnóstico de carga |
| `pbi-forge:semantic-model` | TMDL: tabelas, colunas, relacionamentos, medidas DAX, RLS; provas e validação de modelo |
| `pbi-forge:report-inspector` | leitura e auditoria do relatório e do modelo (não altera arquivos) |
| `pbi-forge:report-layout` | páginas, fundo (SVG do Figma), posição, grupos, ícones; relatório novo a partir do template |
| `pbi-forge:report-mockup` | mockup e fundo de página a partir de uma spec, antes de o relatório existir |
| `pbi-forge:report-visuals` | criação e estilo de cada visual (30 tipos) com o tema |
| `pbi-forge:report-docs` | documentação em Markdown do relatório, em etapas com gate humano e validação em 3 camadas |
| `pbi-forge:pbip-lifecycle` | `logicalId`, rename, clone, promoção, git integration, modos de entrega, template replicável |
| `pbi-forge:table-usage` | quais relatórios leem uma tabela da origem (Power Query ou SQL, mesmo renomeada) |
| `/pbi-forge:lesson` | registra uma lição de Power BI no plugin; `/pbi-forge:lesson triagem` tria a memória local |
| `/pbi-forge:theme-update` | fluxo de edição e versionamento de tema |
| `/pbi-forge:doc-create` | conduz a documentação completa de um relatório, etapa por etapa |
| `/pbi-forge:doc-context`, `doc-inventory`, `doc-enrich`, `doc-assemble`, `doc-validate` | as etapas da documentação, uma a uma |
| agente `doc-validator` | validação semântica da documentação (escopo restrito) |
| `/pbi-forge:engagement-lead` | orquestrador: conduz um trabalho de ponta a ponta, delegando aos agentes, com checkpoint humano por fase |
| agentes (tabela abaixo) | papéis finos que carregam as skills; o orquestrador os chama |
| hook `SessionStart` | injeta o núcleo de regras (`context/core.md`) em toda sessão |
| hook `PostToolUse` | ao gravar nota na memória local, lembra que fato de ferramenta vai para o plugin |
| `conventions/` | convenções por camada: PBIP, modelo, DAX, Power Query, tema; `house-style.md` indexa o que é escolha, não fato |
| `themes/` | `default_theme.json`, tokens de exemplo, `derive_theme.py` (tema de cliente), CHANGELOG e schema |
| `templates/blank-report/` | relatório em branco versionado (ver `VERSION.md`) |

## Agentes

| Agente | Papel | Modelo |
|---|---|---|
| `business-analyst` | requisitos, escopo, critérios de aceite, modo de entrega | opus |
| `data-engineer` | revisa consultas M, partições e conexões (sem editar) | sonnet |
| `data-architect` | desenha e revisa o modelo semântico (TMDL, relacionamentos, RLS) | opus |
| `dax-developer` | escreve e prova medidas DAX | sonnet |
| `report-developer` | monta páginas e visuais PBIR | sonnet |
| `qa-analyst` | valida número, modelo e relatório; parecer aprovado ou reprovado | opus |
| `tech-writer` | documenta pelo `report-docs`, etapas 0 a 3 | sonnet |
| `doc-validator` | portão independente da documentação | sonnet |
| `delivery-manager` | prepara a apresentação da entrega | sonnet |
| `ux-designer` | mockups no Figma (exige o conector Figma do claude.ai autorizado) | sonnet |

**Fato × estilo da casa.** Fato da ferramenta vale sempre. Seção marcada
`> **Estilo da casa**` é escolha de convenção: a do cliente, quando houver, prevalece. Índice em
[`conventions/house-style.md`](conventions/house-style.md).

## Instalar e atualizar

```bash
# uma vez por máquina (escopo usuário); <origem> é a URL git do repositório ou o caminho do clone
claude plugin marketplace add <origem> --sparse .claude-plugin plugins
claude plugin install pbi-forge@ai-analyst --scope user

# atualizar
claude plugin marketplace update ai-analyst
claude plugin update pbi-forge@ai-analyst --scope user    # e /reload-plugins
```

Sem `--scope user`, o `update` atinge só o escopo da pasta atual e deixa o do usuário velho, sem
aviso. O plugin roda de uma **cópia em cache** (`~/.claude/plugins/cache/...`): editar a fonte não
muda a sessão até atualizar, e nada do plugin aponta para fora da pasta dele (caminhos internos usam
`${CLAUDE_PLUGIN_ROOT}` no Markdown e `Path(__file__)` nos scripts).

As skills de Power BI da Microsoft vêm do plugin `powerbi-authoring@fabric-collection`, que o
repositório declara em `.claude/settings.json`; elas não são copiadas para cá.

## Aplicar o tema no Power BI Desktop

**Exibição → Temas → Procurar temas** → `plugins/pbi-forge/themes/default_theme.json`. Formatação
aplicada à mão num visual não é substituída pelo tema; para voltar ao padrão, **Redefinir para
padrão** no painel de formatação. Tema de cliente: `themes/derive_theme.py --base
themes/default_theme.json --tokens <tokens>.json --out clients/<nome>/<tema>.json` (ver
`conventions/theme-conventions.md`).

## Manter

Fluxo de edição, estrutura, sistema de lições, núcleo de regras, hooks e temas:
[`MAINTENANCE.md`](MAINTENANCE.md). Testar uma mudança antes de publicar:

```bash
claude --plugin-dir ./plugins/pbi-forge     # a partir da raiz do repositório
claude plugin validate ./plugins/pbi-forge
```
