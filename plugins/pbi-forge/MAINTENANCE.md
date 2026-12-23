# Manutenção do plugin `pbi-forge`

Como evoluir o plugin: edição, estrutura, lições, núcleo de regras, hooks e temas. As seções são
numeradas e citadas por comandos e documentos (`/pbi-forge:lesson` cita a §3): **não renumerar**;
seção nova entra depois da última.

## 1. Ciclo de desenvolvimento

**Toda edição é na fonte** (`plugins/pbi-forge/` do repositório `ai-analyst`), nunca na cópia em
cache (`~/.claude/plugins/cache/...`): o plugin instalado roda da cópia, e a edição feita ali some
no próximo update.

- **Testar sem publicar:** `claude --plugin-dir ./plugins/pbi-forge`, a partir da raiz do
  repositório. Nesse modo `${CLAUDE_PLUGIN_ROOT}` aponta para a própria fonte.
- **Validar o manifesto:** `claude plugin validate ./plugins/pbi-forge` (o plugin) e
  `claude plugin validate .` (o marketplace).
- **Testar as skills de relatório** numa **cópia** de `templates/blank-report/` ou na galeria
  `showcase/`, nunca num relatório de cliente. Scripts testam-se com `pytest` em
  `skills/<skill>/tests/`.
- **Levar a mudança às sessões:** `claude plugin marketplace update ai-analyst`, depois
  `claude plugin update pbi-forge@ai-analyst --scope user` e `/reload-plugins`. Sem `--scope`, o
  comando atualiza só o escopo da pasta atual e deixa o do usuário velho, sem aviso; conferir em
  `claude plugin list` que os escopos `user` e `project` mostram a mesma `Version`.
- **Versão:** o `plugin.json` traz `version`. Suba o número a cada mudança que deva chegar às
  máquinas; sem isso o `update` pode não enxergar a mudança.

**Idioma e commits.** Documentação, skills e convenções em português. Nomes de arquivo, skill,
comando e identificador em inglês. JSON e TMDL em inglês (padrão do schema Microsoft e do PBIP).
Commits em inglês, com gitmoji e verbo no presente (`✨ add bar chart reference`).

**Caminhos.** Dentro do plugin, `${CLAUDE_PLUGIN_ROOT}/...` no Markdown e no `hooks.json`;
`Path(__file__)` nos scripts, nunca o diretório corrente. Nada aponta para fora da pasta do plugin.

## 2. Estrutura e onde cada coisa mora

**Convenções** (`conventions/`): um arquivo por camada do projeto. O critério para arquivar uma
regra nova é **onde ela mora no projeto**, não o assunto.

| Arquivo | Camada | Carregado por |
|---|---|---|
| `theme-conventions.md` | o arquivo de tema | `/pbi-forge:theme-update`, `report-visuals` |
| `pbip-conventions.md` | o `.Report` | `report-inspector`, `report-layout`, `report-visuals`, `audit_conventions.py` |
| `modeling-conventions.md` | o `.SemanticModel` | `semantic-model` |
| `dax-conventions.md` | medidas e colunas calculadas | `semantic-model` |
| `power-query-conventions.md` | as consultas M | `power-query` |
| `house-style.md` | índice do estilo da casa | todas (ver §8) |

Cada convenção abre com um bloco "Não cobre: → outro arquivo". Seção numerada é API: o auditor e as
skills citam `§N`; seção nova entra no fim ou como subletra (`18.D`), e seção retirada vira só o
título com "(retirada: motivo)".

**Formatação vai para o tema; o resto vira regra escrita.** Há propriedades que *parecem* de tema e
não são (o `selfFilterEnabled` do slicer existe no schema e o Power BI o **ignora** quando vem do
tema). Antes de assumir que algo é configurável por tema: redefinir o visual para o padrão no
Desktop e comparar com um gabarito.

**Skills** (`skills/<nome>/`). Três formatos:

| Formato | Estrutura | Exemplos |
|---|---|---|
| visual | `SKILL.md` com tabela de roteamento + `references/<visual>.md` + `templates/<visual>/` (tokens `<TOKEN_NAME>`) | `report-visuals` |
| ferramenta | `SKILL.md` + `scripts/` (Python, só biblioteca padrão) + `tests/` | `report-inspector`, `report-layout`, `report-mockup`, `report-docs`, `pbip-lifecycle`, `table-usage` |
| camada | `SKILL.md` curto apontando para a convenção da camada | `semantic-model`, `power-query` |

- **Visual novo:** `references/<visual>.md` + `templates/<visual>/` + uma linha na tabela de
  roteamento do `report-visuals/SKILL.md`. Não criar skill nova.
- **Skill nova:** pasta com `SKILL.md`; a `description` traz os gatilhos concretos (extensões e
  nomes de arquivo, termos, verbos da tarefa), porque é ela que faz a skill disparar.

**Templates.** `templates/blank-report/` não se edita no lugar: versão e receita de recriação em
`templates/blank-report/VERSION.md`; `check_template_version.py` avisa se ele está atrás do
relatório mais novo.

## 3. Sistema de lições

Caminho de escrita: `/pbi-forge:lesson`. O hook `PostToolUse` lembra disso quando o Claude grava
uma nota na memória local.

**Restrição que decide quase tudo:** o plugin roda de uma cópia em cache e não alcança nada fora da
própria pasta. Se o agente precisa da lição durante um trabalho de Power BI, ela tem de estar
**dentro do plugin**.

### Filtro de entrada

Três testes, em ordem. Reprovou em um, não entra.

1. **Fato da ferramenta ou equívoco da IA?** Se a IA conhecesse bem a ferramenta (documentação
   Microsoft, doc oficial), o erro teria acontecido? **Não** → equívoco: não entra. Se o equívoco
   nasceu de um texto ambíguo do repositório, corrige-se **o texto**, uma vez. **Sim**
   (comportamento não documentado, mensagem enganosa, documentação atrasada, decisão de estilo)
   → segue.
2. **Ainda vale?** Lição que perdeu o objeto não entra.
3. **Tem evidência?** Fonte oficial (documentação Microsoft, doc do Claude Code, o schema que o
   Desktop embarca) ou reprodução no Desktop **com versão e data**. Fontes divergem → decide quem
   renderiza (o Desktop). Sem evidência → perguntar ao humano.

**Grau de prova.** Anotação antiga com sintoma, sem reprodução formal, entra com o grau
`observado, sem reprodução`. Quando o problema voltar a aparecer, a lição é **promovida**: a
reprodução com versão ou a fonte oficial substitui o grau; se contrariar o registro, a lição é
corrigida ou sai. Registros que se contradizem: vale o mais recente que diz "testado no Desktop".

### As 7 perguntas de destino

A primeira resposta "sim" define o destino.

| # | Pergunta | Destino |
|---|---|---|
| 1 | É regra de negócio de um cliente? | `clients/<nome>/NOTES.md`, **nunca o plugin** |
| 2 | É sobre a pessoa ou o harness, e valeria igual fora do Power BI? | memória local |
| 3 | Vale em toda sessão, antes de qualquer skill, e o erro é silencioso e caro? | `context/core.md` (teto: §4) |
| 4 | Diz **o que** o arquivo deve ser, é decisão e valeria sem o Claude? | `conventions/` da camada (tabela da §2): DAX em `dax-conventions.md`, modelagem em `modeling-conventions.md` |
| 5 | Diz **como** operar a ferramenta, diagnosticar ou executar um passo? | skill da camada: o passo no `SKILL.md`, o detalhe em `references/` (desktop, validação e RLS em `semantic-model/references/`; carga em `power-query/references/`; SVG e ícones em `report-layout/references/`; um tipo de visual em `report-visuals/references/<visual>.md`) |
| 6 | É sobre o Serviço, o Fabric ou a entrega? | `skills/pbip-lifecycle/references/` (identidade, rename, promoção, git integration, modos de entrega) |
| 7 | É estado de um trabalho? | o spec ou o plano do trabalho; não é lição |

Se a lição é **escolha** e não fato, ela leva o selo de estilo da casa (§8) além do destino.

### Formato

Título curto → regra → porquê, ou sintoma → causa → correção → linha final:

`Registro: AAAA-MM · <testado no Desktop | documentação Microsoft | observado, sem reprodução>`

- Curta: o fato, o sintoma (quando houver) e o que fazer. Sem a narrativa de como se descobriu.
- Nunca cita demanda, card, PR, repositório ou pessoa de origem.
- Passo de `SKILL.md` que só aponta para uma convenção ou referência não repete a linha de
  registro: ela fica no destino.
- Sem dado de cliente: nome de cliente, de pessoa, documento, valor, geometria, extração e caminho
  de máquina não entram. Exemplos usam o domínio neutro (`dim_customer`, `fact_sales`).
- Seção numerada não se renumera: seção nova entra depois da última.

### Migrar um passivo de notas

Ao transformar notas antigas (memória, anotações) em lições:

- **Um lote por arquivo de destino:** ler a fonte, aplicar o filtro de entrada, escrever no formato
  e só então apagar a nota original.
- Memória não vira repositório por atacado: parte das notas registra equívoco da IA, não fato da
  ferramenta.
- Correção de trecho errado só com fonte oficial. Migração **confere a fonte**, não copia a nota (uma
  revisão final independente pegou um enum errado que vinha de nota antiga).
- Regra de negócio de cliente nunca vai para o plugin (pergunta 1 da tabela acima).
- Hook que chama Python leva `2>/dev/null || true`, para não gerar erro a cada escrita em máquina sem
  Python (§6).

## 4. Núcleo de regras (`context/core.md`)

Texto curto injetado pelo hook `SessionStart` em toda sessão (`startup|clear|compact`). Só entra
regra que vale **antes** de qualquer skill disparar ou independentemente da camada; o resto fica
nas convenções.

**Teto: 8 itens.** Lição nova que mereça o núcleo vai, por padrão, para a skill da camada; só
entra no núcleo **no lugar** de um item existente, e quem decide qual sai é o humano. O primeiro
item roteia para as skills; o segundo traz a regra de precedência do estilo da casa.

## 5. MCP só para leitura

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Para mudar modelo ou relatório, **editar os arquivos** (`.tmdl`, `visual.json`). O MCP
`powerbi-modeling` serve para ler: DAX de conferência e perfil de dado. Isso inclui **não disparar
reload nem refresh pelo MCP**: o humano aplica a mudança pelo botão de mudanças externas do Desktop
(ou *Refresh now*, para dado) e o Claude confere por DAX de leitura.

Motivo técnico (fato): modelo vivo e TMDL divergem em silêncio, então a única fonte da verdade é o
disco. A proibição em si é decisão de método; quem quiser outro fluxo registra a mudança no
`NOTES.md` do cliente. Exceção documentada: a tabela-sonda temporária de neutralidade de troca de
fonte (`skills/semantic-model/references/validation-playbook.md`).

Registro: 2026-10 · testado no Desktop

## 6. Hooks

O plugin tem dois, em `hooks/hooks.json`:

| Evento | O que faz |
|---|---|
| `SessionStart` (`startup\|clear\|compact`) | imprime `context/core.md`; o stdout entra como contexto, inclusive depois de `/clear` e de compactação |
| `PostToolUse` (`Write\|Edit`) | `memory_write_hint.py`: ao gravar nota na memória local, lembra do `/pbi-forge:lesson` |

Regras de construção:

- **O hook nunca bloqueia.** Lê o JSON do evento no stdin; qualquer entrada inesperada ou exceção
  dá saída vazia e código 0. O comando traz `2>/dev/null || true` como segunda barreira.
- `PostToolUse` só entrega texto ao modelo como JSON
  `{"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "..."}}`
  (`ensure_ascii=False`); texto solto não chega.
- Normalizar a barra invertida e a caixa do caminho antes de casar a regex (Windows).
- Script de hook só usa biblioteca padrão e roda com `python -I`. Depende de `python` no PATH.
- **Mover ou renomear o script quebra toda edição:** o hook roda a cada Write/Edit e falha se o
  caminho mudar. Ajuste o `hooks.json` no mesmo commit.
- `Stop` dispara a cada turno e `SessionEnd` roda quando o Claude já não age: ambos são ruins para
  captura de lição.
- Teste de hook: caminho Windows, POSIX e de caixa mista; pasta homônima fora do alvo; stdin
  vazio, lixo e `null`.

## 7. Tema nomeado novo

O repositório versiona temas **nomeados** (`default_theme` hoje; `dark_theme` e `sober_theme`
depois, ver `docs/ideas.md`). Cliente com identidade própria **não** ganha tema nomeado: o tema dele
é gerado em `clients/` e fica fora do versionamento (`conventions/theme-conventions.md`, "Tema de
cliente").

Para criar um tema nomeado novo:

1. Partir de `themes/default_theme.json` e trocar só as cores, com `themes/derive_theme.py --base
   themes/default_theme.json --tokens <tokens>.json --out themes/<tema>.json` (tokens a partir de
   `themes/theme-tokens.example.json`).
2. Conferir o `name` do JSON (`<tema>`, sem versão) e os blocos de `visualStyles` na ordem real do
   `default_theme.json`.
3. Abrir a seção `## <tema> 1.0.0 — AAAA-MM` no `themes/CHANGELOG.md`.
4. Testar importando no Desktop (Exibição → Temas → Procurar temas) e conferir o render.
5. Ao lançar, criar a tag `<tema>-vX.Y.Z`, no mesmo commit que fecha o CHANGELOG.
6. Editar um tema existente: `/pbi-forge:theme-update`. Não editar o schema da Microsoft
   (`reportThemeSchema-*.json`) nem renomear o arquivo do tema.

## 8. Estilo da casa

Seção ou item que vem de **escolha** (nomenclatura, ordem de camadas, título registrado, período
decrescente, layout etc.), e não de comportamento da ferramenta, abre com a linha

`> **Estilo da casa** — convenção do cliente, quando houver, prevalece.`

e entra no índice `conventions/house-style.md`, com caminho e número de seção. Fato da ferramenta
não leva o selo. O auditor (`audit_conventions.py`, `audit_model.py`) segue a mesma separação:
checagem de fato é sempre ligada; checagem de estilo é ligável por configuração
(`audit-config.default.json`, sobreposta por `--config`).

**Conferir o índice** depois de acrescentar ou retirar um selo: a contagem de linhas de selo no
plugin tem de bater com o número que o `house-style.md` informa no topo. A busca é por linha que
começa com `>`, seguido de `**Estilo da casa**` e do travessão `—`, em todo `*.md` do plugin
(fora do próprio `house-style.md`, que só cita o selo entre crases):

`rg -c -g "*.md" "^\s*> \*\*Estilo da casa\*\* —" plugins/pbi-forge`

Cada seção ou item selado ganha uma linha na tabela (referências que repetem a mesma seção podem
dividir uma linha).

## 9. Agentes

Agentes vivem em `agents/<nome>.md`; o orquestrador é o comando `commands/engagement-lead.md`.

- **Agente fino.** Define papel, o que entrega, o que não faz e quando para e devolve. Manda
  carregar as skills pela ferramenta `Skill` (`pbi-forge:<skill>`); as convenções chegam por dentro
  delas. **Não copia regra** de convenção ou skill: só aponta o arquivo. Sem regra de estilo no
  agente (o selo de §8 não se aplica a ele).
- **Todo agente** termina com relatório curto ao chamador (o que fez, arquivos, achados,
  pendências), não faz commit nem push e escreve trabalho de cliente só em `clients/<nome>/`.
- **Acrescentar um agente:** criar `agents/<nome>.md` com `name`, `description` (gatilhos e "Use
  PROATIVAMENTE quando…"), `model` e `tools` mínimas (omitir `tools` só quando o agente precisa
  herdar ferramentas de conector, como o `ux-designer` com o Figma); acrescentar à tabela do
  `README.md` e, se entra no fluxo, a uma fase do `engagement-lead`.
- **Modelo por papel.** Opus para julgamento: `business-analyst`, `data-architect`, `qa-analyst` e
  o orquestrador. Sonnet para executores.
- **Por que o orquestrador é comando.** Subagente não dispara subagente: quem delega precisa rodar
  na sessão principal. Por isso `engagement-lead` é comando (roda na sessão) e os agentes são
  folhas.
