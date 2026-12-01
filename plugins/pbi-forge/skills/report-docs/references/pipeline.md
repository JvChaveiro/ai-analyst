# Pipeline de documentação

Como um relatório Power BI (PBIP/PBIR) vira um documento Markdown, em etapas, com um gate humano
entre cada uma. Os scripts citados ficam em `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/scripts/`.

---

## 1. Princípios

```
 relatório (PBIR) + modelo (TMDL)
        │
 Etapa 0  build_report_context.py ──► contexto do relatório e do modelo (+ hash git)
        │
 Etapa 1  build_report_inventory.py ─► inventário estrutural ──► revisão LLM ──► GATE humano
        │
 Etapa 2  enriquecimento (LLM) ──────► rascunho com [TODO] nos campos humanos ──► GATE humano
        │
 Etapa 3  montagem (LLM) ────────────► documento final, `Regra` lida do DAX
        │
 Validação  validate_doc.py (camadas 1 a 3) + agente doc-validator (semântica)
```

- **Nunca rodar as etapas de uma vez.** Cada uma termina apresentando o resultado e esperando
  confirmação explícita.
- **Determinístico em Python, LLM só onde há interpretação.** Ler PBIR/TMDL, ordenar visuais,
  resolver posição, ler sincronização de slicer, traduzir filtro, puxar DAX e texto de tooltip,
  validar estrutura: tudo isso é script, só com biblioteca padrão. O LLM classifica casos
  ambíguos, redige em linguagem de negócio e descreve a `Regra` lendo o DAX.
- **Campo humano fica `[TODO]`, nunca inventado.** Objetivo do documento, nome do relatório,
  fontes de dados, link de design, frequência de atualização e definição de termo sem entrada no
  glossário só o João (ou o cliente) sabe. Sem resposta, o marcador segue no documento e a entrega
  lista cada um.
- **Um módulo de parsing.** O inventário e o validador leem o relatório pelo mesmo módulo
  (`pbip_model.py`). Duas implementações do mesmo parsing divergem em silêncio (página de
  tooltip lida por chaves diferentes, grupo contado como visual desconhecido) e geram bug que só
  aparece no documento.

---

## 2. Configuração do trabalho

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Idioma, público, perfil de publicação e opções ficam na ficha do trabalho
(`clients/<nome>/NOTES.md`), ou vêm por argumento. Sem configuração, vale o padrão.

| Chave | Padrão | O que muda |
|---|---|---|
| idioma | PT-BR | idioma da prosa; a fraseologia de `content-rules.md §8` é traduzida mantendo a regra |
| público | leitor de negócio | nível de jargão; nome técnico sempre acompanhado de nome legível |
| perfil de publicação | `markdown` | nome de arquivo e âncora; ver `publishing-profiles.md` |
| aviso de fora do estilo da casa | ligado | liga/desliga o aviso de `document-format.md §2` (seção 4.2) |
| catálogo | nenhum | caminho do `catalog.yml` do trabalho |

**Onde ficam os artefatos.** Tudo do trabalho vive em `clients/<nome>/docs/` (pasta ignorada pelo
git do `ai-analyst`). Disposição sugerida; os caminhos reais de cada relatório saem do
`catalog.py --catalog <yml> where <id>`, nunca de dedução pelo nome:

```
clients/<nome>/docs/
├── catalog.yml          ← liga relatório ↔ documento ↔ status
├── glossary.md          ← termos canônicos do cliente
├── contexts/            ← Etapa 0 (`<id>_context.md`)
├── inventory/           ← Etapa 1 (`<id>_inventory.md`)
├── enriched/            ← Etapa 2 (`<id>_enriched.md`)
└── <Título>.md          ← documento final
```

**Privacidade.** O contexto do modelo concatena todo o TMDL, inclusive `expressions.tmdl` e as
partições M, que carregam servidor, banco e nomes de tabela e coluna do cliente. O contexto do
relatório traz títulos, textos e filtros com valores do cliente. Por isso `contexts/`,
`inventory/`, `enriched/` e o documento de cliente nunca saem de `clients/`.

---

## 3. Etapa 0: contexto

```
python build_report_context.py <pbip> --out <md>
python build_report_context.py <pbip> --out <md> --check
```

- Concatena os JSON do relatório (`<nome>.Report/definition/**`) e os TMDL do modelo que ele
  consome (`<nome>.SemanticModel/definition/**`) **num único `.md`**, com o hash do último commit
  que tocou essas pastas no cabeçalho. `<pbip>` é o `.pbip`, a pasta do projeto ou a pasta `.Report`.
- O modelo é descoberto lendo o `definition.pbir` (modelo de outro projeto entra do mesmo jeito),
  nunca pelo nome do relatório.
- `--check` não grava nada: compara o hash gravado em `--out` com o commit atual e sai com 1 se o
  contexto estiver **DESATUALIZADO** ou **SEM HASH** (pasta sem commit nenhum, ou que não existe
  mais, o que denuncia relatório renomeado).
- **Hash só depois do commit.** O hash vem de `git log -1 -- <pasta>`. Com a mudança só no
  working tree o comando volta vazio e o script grava o último commit do repositório, que o
  commit seguinte já invalida. Rodar a atualização **depois** do commit no repositório do
  relatório.

---

## 4. Etapa 1: inventário

```
python build_report_inventory.py <pbip> --out <md> [--no-style-check] [--style-regex <regex>]
```

`--style-regex` é o padrão de nome de medida da casa (padrão `.+__.+`) e `--no-style-check` omite a
linha `Nomenclatura` quando o cliente tem convenção própria. O script gera o inventário **sem nenhuma redação de conteúdo**. Depois, o LLM revisa; só então o
inventário vai ao gate.

### Formato do inventário

```markdown
# Inventário: <Nome do relatório>

Gerado em: <data>
Report context: <arquivo>

---

## Página 1: <displayName> [visível]

### Filtros
1. [y:120, x:40] slicer — campo: `dim_customer[customer_name]` — syncGroup: "grupo1"

### Indicadores
- Grupo: "<texto do textbox>" (parentGroup: <id>)
  1. [y:200, x:40] cardVisual — medida(s): `sales__sum` — (i): sim (medida: `sales__tooltip`)
- Sem grupo:
  1. [y:200, x:300] card — medida: `orders__count` — (i): não

### Gráficos e Tabelas
1. [y:400, x:40] clusteredColumnChart — título: "Vendas por produto" — (i): não
   → ajuda (?): "texto do cabeçalho"

### Ignorados
- [y:10, x:10] actionButton — motivo: navegação

---

## Página 2: <displayName> [oculta:suporte]
```

- Uma linha por visual. A posição `[y, x]` é a **absoluta** (cadeia de grupos somada), sem
  arredondar. Dentro de cada seção a ordem é a de leitura (§10).
- Visual ignorado entra em "Ignorados", com o motivo: facilita auditoria.
- O rótulo visível do campo aparece entre aspas antes da referência técnica:
  `eixo: "Cliente" (`dim_customer[customer_name]`)`.
- Marcação de página: `[visível]`, `[oculta:suporte]`, `[oculta:tooltip]`.

### Revisão do LLM

1. Classificação correta de cada visual (`donutChart`: indicador ou gráfico, ver
   `visual-types.md`).
2. Grupos de indicadores e seções de gráficos identificados.
3. Informativos (i) associados ao visual certo.
4. Visuais ignorados com motivo adequado.
5. Ordem de leitura respeitada.

**Gate:** apresentar o inventário e perguntar "A ordem dos visuais está correta? Algum visual foi
classificado errado?". Não passar à Etapa 2 sem resposta.

---

## 5. Etapa 2: enriquecimento

**Pré-requisito:** inventário validado. Entradas: inventário, contexto do modelo e glossário do
cliente.

1. Ler o inventário inteiro.
2. Ler o glossário (`glossary.md`) e marcar os termos canônicos que aparecem em títulos, medidas e
   campos.
3. Montar o mapa `medida → expressão DAX` a partir do contexto do modelo.
4. Conferir no cabeçalho do inventário se o relatório está dentro ou fora do estilo da casa de
   nomenclatura; se estiver fora e o aviso estiver ligado, a seção 4.2 leva o aviso.
5. Gerar as seções 1 a 4 (formato em `document-format.md §2`), com `[TODO]` nos campos humanos.
6. Para cada página, na ordem do inventário: filtros, indicadores, gráficos e tabelas, conforme
   `content-rules.md`.

**A ordem dos itens não muda.** O inventário é a fonte da ordem.

**Nome legível:** copiar o rótulo entre aspas que o inventário traz (é o `displayName` da
projeção, o texto que o usuário lê na tela). Nunca derivar nome da coluna ou da medida: derivação
produz termo que não existe no relatório e quebra a ligação entre documento e tela. Sem rótulo no
inventário, a projeção não tem `displayName` (caso típico de slicer e cartão): o texto visível é o
título do visual.

**Exclusivamente humanos (sempre `[TODO]`):** seção 1; nome do relatório e link de design (2.1,
2.3); fontes de dados (2.2); frequência de atualização (4.1); definição de termo sem entrada no
glossário. `Regra` fica `[TODO]` aqui e é preenchida na Etapa 3.

Ao terminar: apresentar o arquivo, listar os `[TODO]`, sugerir ao glossário os termos novos e
esperar validação.

---

## 6. Etapa 3: montagem

**Pré-requisito:** rascunho validado.

1. **Campos humanos numa única mensagem.** Perguntar de uma vez: título (H1), objetivo, nome do
   relatório, fontes de dados, link de design, frequência de atualização. Esperar a resposta.
2. **Preencher `Regra`** a partir do DAX (`content-rules.md §10`). Sem o contexto do modelo:
   `[TODO — DAX não disponível]` e lista das medidas sem cobertura no fim.
3. Substituir os valores no rascunho, remover os `[TODO]` respondidos, atualizar o sumário para
   espelhar as subseções reais (links no formato do perfil de publicação).
4. Se o catálogo tiver variantes deste documento, montar "Variantes deste painel"
   (`document-format.md §9`).
5. Salvar no caminho `documento` do `catalog.py where`.
6. Rodar `validate_doc.py` (§7), corrigir tudo e rodar mais uma vez. Não rodar em loop.
7. Passar o `checklist.md`.

Entregar: caminho do arquivo, `[TODO]` que sobraram, itens do checklist que pedem revisão humana.
O rascunho da Etapa 2 só é apagado se o usuário confirmar.

---

## 7. Validação

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O que as camadas 1 e 3 conferem (seções obrigatórias, `Regra`, glossário em tabela) é o formato da
casa de `document-format.md` e `content-rules.md`; a camada 2 confere fato do relatório.

```
python validate_doc.py <doc.md> --pbip <pbip> [--glossary <md>] [--catalog <yml>]
    [--layer 1,2,3] [--profile markdown|azure-devops-wiki] [--docs-root <pasta>] [--wiki-root <pasta>]
```

Sem `--pbip`, a camada 2 é pulada com aviso. `--layer` roda só algumas camadas (padrão: todas).
`--wiki-root` confere o caminho nos links do sumário do perfil `azure-devops-wiki`.

| Camada | O que confere |
|---|---|
| 1. sintática | seções obrigatórias, sumário espelhando o corpo, separadores `---`, medidas em backticks, links do sumário |
| 2. estrutural | documento × relatório real: nomes e ordem de páginas, nota 🔒 nas ocultas, estrutura de página de tooltip, campos dos filtros, visual do relatório ausente do documento |
| 3. conteúdo | campo `Regra` presente e sem ponto final, glossário do documento × glossário canônico (tabela) |

- Com `--catalog`, a validação **completa** (sem `--layer`) sem erro promove o relatório principal do
  documento e as variantes a `documentado` no catálogo (§8).
- O agente `doc-validator` cobre só a **semântica** (clareza, coerência, uso de termo canônico).
  Tem escopo negativo explícito: não repete o que o script já confere.
- Para cada erro ou aviso: corrigir direto no documento.

---

## 8. Catálogo e status

```
python catalog.py --catalog <yml> [--profile markdown|azure-devops-wiki] [--docs-root <pasta>] <subcomando>
    list [--status documentar|documentado|nao_documentar]
    where <id> [--root <pasta dos projetos>] [--exclude <pasta de topo>]
    set-status documentar|nao_documentar <id>...
    check [--root <pasta>] [--exclude <pasta de topo>]
    freshness <id> [--root <pasta>] [--exclude <pasta de topo>] [--branch <branch>]
```

`--profile` e `--docs-root` vêm **antes** do subcomando. `--root` é a pasta onde estão os projetos
(padrão: a pasta do catálogo) e `--exclude` ignora uma pasta de topo (repetível).

- O catálogo liga **id do relatório** (nome do projeto PBIP) ↔ **documento** (nome comercial) ↔
  **status**. Um por trabalho, em `clients/<nome>/docs/catalog.yml`; nunca versionado no
  `ai-analyst`.
- `where <id>` imprime o status, o cliente, o relatório encontrado, o modelo consumido e os
  caminhos de contexto, inventário, enriquecido e documento, cada um marcado `existe` ou `ausente`.
  Contexto, inventário e enriquecido são procurados em `contexts/`, `inventory/` e `enriched/` **ao
  lado do catálogo**, com os nomes `<id>_context.md`, `<id>_inventory.md` e `<id>_enriched.md`;
  variante só tem o contexto. O documento fica em `--docs-root` (padrão: a pasta do catálogo).
  **Nunca deduzir caminho pelo nome do relatório:** o documento tem nome comercial e o modelo pode
  ser de outro projeto.
- Status: `documentar` e `nao_documentar` são escritos por pessoa (`set-status`); `documentado`
  **só** pelo `validate_doc.py --catalog`, quando a validação completa passa, e o `set-status`
  **recusa** esse valor. Status com dono impede "aprovação" por engano.
- `check` confere a integridade do catálogo contra as pastas `.Report` encontradas (todo `.Report`
  tem linha e vice-versa, documento referenciado existe, `documentado` só com o arquivo do
  documento presente). `freshness <id>` compara a data do último commit do documento com a do
  último commit, na `--branch` (padrão `main`), da pasta `.Report` e da `.SemanticModel` que ele
  consome (§11).
- Relatório que usa o documento de outro é **variante** (`title` + `variant` no catálogo) e não
  tem inventário, enriquecimento nem documento próprios.

---

## 9. Fonte de dados: contexto para estrutura, MCP para o modelo

Estrutura do relatório (páginas, visuais, posição, tipo, grupo, filtro) vem do contexto do
relatório. Expressão DAX, lógica de filtro e texto de tooltip vêm do modelo: via servidor MCP do
modelo semântico quando disponível, e consultando só a medida necessária em vez de ler o TMDL
inteiro; sem o MCP, via o contexto do modelo.

---

## 10. Como o PBIR é lido

| O quê | Onde (JSON) | Regra |
|---|---|---|
| Ordem das páginas | `pages.json` | também dá a página ativa ao abrir |
| Nome da página | `page.json` → `displayName` | nunca de textbox |
| Página oculta | `page.json` → `visibility: "HiddenInViewMode"` (ou o `hiddenInViewMode` legado) | ler as duas grafias |
| Página de tooltip | `page.json` → `"type": "Tooltip"` | é a chave atual; `pageType` é legado |
| Tipo do visual | `visual.visualType` | ver `visual-types.md` |
| Título do visual | `visual.visualContainerObjects.title[0].properties.text.expr.Literal.Value`, depois `visual.objects.header[0]...` | o primeiro prevalece; nenhum → "(sem título)" |
| Grupo | arquivo com `visualGroup` em vez de `visual` | é grupo, não visual desconhecido; título em `visualGroup.displayName` ou em textbox dentro dele |
| Posição absoluta | `position.x`/`y` somados ao longo da cadeia de `parentGroupName` | grupo aninhado entra na soma |
| Ordem de leitura | `round(y_abs / 50) * 50` ascendente, depois `x_abs` | **nunca** `tabOrder` (é ordem de camada, invertida em relação à tela) |
| Rótulo visível | `queryState.<Role>.projections[N].displayName` | não usar `queryRef` nem `nativeQueryRef`: congelam o estado de criação |
| Medida × coluna | `Expression.Measure` (eixo de valores) × `Expression.Column` (categoria, legenda) | nunca trocar |
| Sincronização de slicer | `visual.syncGroup.groupName` (ou `syncSlicerData.syncGroup`, legado) | ✅ só se **mais de uma página** usa o mesmo `groupName` |
| Filtro do visual | `filterConfig.filters[]` com `Where` não vazio | ignorar o que veio só de `howCreated`, que não é filtro do usuário |
| Filtro de relatório e de página | `report.json` e `page.json` → `filterConfig` | vira nota na seção 4.2 |
| Informativo (i) | `visualContainerObjects.visualLink[0].properties.tooltip.expr.Measure.Property` em `image` | ver `content-rules.md §6` |
| Ajuda (?) | `visualContainerObjects.visualHeaderTooltip[0].properties.text.expr.Literal.Value` | ver `content-rules.md §6.A` |
| Texto de textbox | `visual.objects.general[0].properties.paragraphs[N].textRuns[N].value` | concatenar tudo |

**Filtro legível.** O `Where` é traduzido para texto (`tabela[coluna] = valor`, `em (a, b)`,
intervalo) por uma função única, usada pelo inventário e pelo validador.

**Medidas no TMDL.** `measure <nome> = <expressão>`; a expressão pode ocupar várias linhas e
termina quando a indentação volta ao nível da própria medida (corte por desindentação), não na
primeira linha em branco. Texto de tooltip: copiar o literal sem aspas externas e trocar
`UNICHAR(10)` por ` | `.

---

## 11. Atualizar e manter frescor

**Atualizar documento existente:**

1. Ler o documento atual e o contexto atualizado.
2. Rodar a Etapa 1 e comparar: visual adicionado, removido ou reordenado.
3. Apresentar o diff e esperar validação.
4. Só então atualizar as seções afetadas.
5. Não alterar as seções 1 a 4 sem instrução explícita.

**Frescor.** A data de revisão de um documento vem de `git log --follow` sobre o arquivo, com o
filtro de mensagem feito em Python. Commit que só move ou ajusta a forma (sem revisar conteúdo)
leva o trailer `Doc-Revision: none`; sem ele, o documento passa a contar como revisado. O filtro
**não** usa `--invert-grep` do git: combinado com `--follow` ele perde o rename.
A comparação de "documento defasado" é com a `main` do repositório do relatório, não com o `HEAD`
de uma branch de trabalho: `catalog.py --catalog <yml> freshness <id> [--root <pasta>] [--branch <b>]`
imprime `revisao_doc`, `mudanca_painel` e `frescor` (`em dia` ou `DOC ATRÁS DO PAINEL — revisar`) e
avisa quando o clone está em outra branch.

---

## 12. Relatório renomeado

O documento tem nome comercial e **não muda** quando o `.pbip` é renomeado. O lado técnico é que
muda: a linha do catálogo e os arquivos de `contexts/`, `inventory/` e `enriched/`, nomeados pelo
id do relatório.

1. **Rodar depois do commit** do rename no repositório do relatório (hash, §3).
2. **Detectores de órfão, antes e depois:** `catalog.py --catalog <yml> check` (id antigo = "linha
   sem relatório", id novo = "relatório sem linha") e `build_report_context.py --check` (pasta não
   encontrada). Depois tem que dar zero.
3. Trocar o id no catálogo (e em `documents` e nas variantes que apontam para ele).
4. `git mv` de cada artefato (contexto, inventário, enriquecido). Renomear, nunca apagar: preserva
   o histórico.
5. Regerar contexto e inventário do id novo.
6. Commit com o trailer `Doc-Revision: none`.
7. **Prosa que script não toca.** Varrer o id antigo fora das pastas geradas: campos "Nome do
   relatório" e "Arquivo Power BI" do documento, coluna "Painéis onde aparece" do glossário,
   exemplos em docstring. Corrigir só as linhas que a mudança tocou.

Renomear a **pasta** (não só o arquivo) deixa desatualizado o contexto de todo item dentro dela:
`--check` acusa por hash, e isso não é órfão. Conferir a causa antes de regerar em lote.
Relatório derivado não tem `.pbip`; o campo "Arquivo Power BI" diz `.Report`.

---

## 13. Organizar pelo leitor e medir o impacto de uma mudança

**Organizar a documentação pelo leitor.** A estrutura do repositório de relatórios serve ao Serviço
(pastas de família, homologação, promoções); espelhada na documentação, mudaria o endereço de cada
página a cada mudança operacional. O leitor pensa por cliente:

- a pasta publicada é por cliente, com uma pasta só de documentação (fonte única, sem cópia gerada);
- o documento leva **nome comercial**; contexto, inventário e enriquecido levam o **id técnico**
  estável e moram fora da pasta publicada (§2);
- a ligação documento ↔ contexto ↔ relatório é o catálogo (§8), nunca coincidência de nome;
- cliente que sai é exclusão pura da pasta (o git restaura); cliente sem documento ganha pasta
  desde o início, e é o caso de teste dos scripts;
- a origem do dado é descrita no **nível de negócio** ("meta da planilha do time comercial"), não
  pela tabela técnica, para o documento não envelhecer a cada troca de carga.

**Impacto de uma mudança no painel.** Separe documento **errado** (descreve rótulo ou visual que
saiu: urgente) de documento **incompleto** (falta o novo: pode esperar). Meça o delta entre as
versões comparando as árvores `definition/pages/` (visual só na antiga, só na nova ou alterado;
bookmark novo; TMDL alterado) para escopar a reescrita por seção. Gere contexto e inventário só
depois de o projeto estar no caminho final. Revise os textos informativos (i) que sobram de visual
removido e passam a explicar outra coisa.

Registro: 2026-10 · observado, sem reprodução
