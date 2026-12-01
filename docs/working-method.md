# Método de trabalho com IA

Como este repositório (e o trabalho de cliente) é conduzido com o Claude Code. As seções são
numeradas e citadas por outros documentos: não renumerar; seção nova entra depois da última.

## 1. Spec × plano

Trabalho grande gera **dois documentos que não se misturam**:

| | Spec (`docs/specs/`) | Plano (`docs/plans/`) |
|---|---|---|
| Responde | o quê e por quê | como e em que ordem |
| Conteúdo | o que muda, o que ficou fora e por quê, critérios de aceite | tarefas numeradas com caminho, edição exata, comando de validação e checkpoints |
| Vida | **sobrevive**: meses depois explica por que a solução é aquela | **descartável**: morre quando a execução termina |

Trabalho pequeno não precisa de nenhum dos dois. Nome com data na frente (`AAAA-MM-DD-assunto.md`).
Em trabalho de cliente, ficam dentro de `clients/<nome>/`.

**Spec com emendas datadas.** Decisão que muda durante a execução ganha, no topo, o bloco
"Emendada em <data>" dizendo o que mudou e por quê; o texto original fica preservado quando é ele
que explica por que uma rota foi descartada. Pergunta aberta lista as saídas possíveis (a), (b), (c)
e "nenhuma é escolhida sem o usuário"; respondida ganha "RESPONDIDA em <data>, saída (x)". Número
medido em ambiente de construção é marcado como tal.

## 2. Formato do plano executável

Objetivo: executar **sem redecidir nada**. Estrutura:

1. **Cabeçalho para o executor:** como executar (subagentes ou inline), passos com `- [ ]`, quem
   commita.
2. **Objetivo** (1 frase), **Arquitetura** (2 a 4 frases com a decisão central), **Stack**, links
   para o spec.
3. **Restrições globais:** o que vale para todas as tarefas (origem só leitura, quem commita,
   idioma, "nunca X", validação diferencial, Desktop fechado ao editar).
4. **Review Focus** (§3) e mapa de arquivos.
5. **Tarefas**, cada uma com `Arquivos:` (criar, modificar, apagar, com caminho exato),
   `Interfaces:` (o que produz e o que consome: nomes de tabela, medida, função que a tarefa
   seguinte usa) e passos numerados, cada um com a edição literal, o comando e o **Esperado**.
6. **Mensagem de commit** pronta por tarefa e **checkpoints** humanos explícitos.
7. **Auto-revisão** (§6) no fim.

**Passo 0: remedir antes de executar.** Plano que cita número de linha ou contagem medida numa
data traz um passo inicial com o comando que remede tudo. Se divergir da tabela, use o que o comando
devolveu **e corrija a tabela** para o próximo executor. Baseline diferente do registrado significa
que o projeto mudou: refaça o diferencial em vez de comparar.

## 3. Review Focus

Lista de 3 a 5 **modos de falha que nenhum teste unitário pega sozinho**, cada um com o que se
espera e **a tarefa ou o passo dono da verificação**. Exemplos: "mover o documento o faz parecer
revisado"; "script de skill rodando do cache e não do repositório"; "hook recebendo stdin vazio ou
não-JSON deve sair 0 sem saída"; "caminho com espaço ou acento passado a script". Obriga a pensar no
que quebra antes de escrever as tarefas; vai logo depois das restrições globais.

## 4. Gates e condições de parada

Três tipos, sempre com dono (você, o cliente ou o Claude):

- **Parada obrigatória condicionada a número:** "se `COUNTROWS` ≠ `DISTINCTCOUNT`, parar: é mudança
  de arquitetura"; "se o volume do fato mudar, parar e reverter".
- **Antes de commit:** mostrar `git status` e `git diff --stat` e esperar o ok.
- **Checkpoint de fase:** não começar a fase seguinte sem ok; decisão de negócio (rótulo, chave de
  consolidação, régua de vitória) não se decide sozinho. Gate que só humano faz (VPN, credencial,
  painel do Serviço) aparece como passo com dono.

## 5. Plano vivo

Durante a execução o plano recebe: (1) "Concluída (data)" com os números medidos; (2) "Correção de
rumo" quando a premissa caiu, explicando o erro da versão anterior; (3) seção datada "o que a
execução corrigiu", que vale para as fases seguintes; (4) "Emenda" com a resposta do humano, que
vale por cima de tarefas já escritas. Ao fim, o cabeçalho "esgotado" aponta **para onde o
conhecimento durável foi** (documento, convenção, skill) e diz que o arquivo pode ser apagado.

## 6. Auto-revisão do plano

Checklist fixo no fim: **cobertura** (cada decisão e critério do spec tem tarefa); **placeholder
scan** (nenhum "TBD"); **consistência de nomes** (o produzido é o consumido); **riscos** com
tratamento explícito; **desvios** declarados (onde o plano foi além do spec); **pendências** que o
plano não resolve; **o que ficou fora** e por quê.

## 7. Fases, piloto e ondas

- **Fases com entrega fechada.** Trabalho grande vira fases que validam sozinhas, cada uma com
  critério de pronto mensurável. A fase 0 é diagnóstico, sem mudar arquivo. **Acrescentar e provar
  antes de demolir:** remoções vão numa tarefa final, depois das provas, porque a prova pode
  reverter a decisão.
- **Piloto e ondas crescentes.** Mudança em massa começa pelo menor caso que exercita a mecânica
  inteira, passa por gate de aprovação e segue em ondas por tamanho; casos críticos um por vez. Onda
  que deixa de comprar informação é fundida. Ondas são de execução, não de PR: **uma branch e uma
  PR** por trabalho; conserto é commit de acerto na mesma branch.
- **Levantamento com viabilidade e estimativa.** Pedido do cliente (e-mail, planilha) decomposto
  em R1..Rn com a fonte de cada um; estado atual levantado no arquivo; **viabilidade** por
  requisito (viável, condicionado, pendente, inviável, com o motivo técnico); fases com estimativa em
  dias e gate antes da fase incerta; inviabilidade registrada com alternativa fora do produto; seção
  "riscos a comunicar ao cliente". Serve de base para orçamento.

## 8. Determinismo onde dá, julgamento onde precisa

- **Python determinístico; LLM só onde há interpretação.** O script extrai mecanicamente tudo que
  não exige julgamento (inventário de relatório, carimbo de contexto, validação estrutural); o LLM
  recebe o resultado compacto e revisa só o que é interpretação (classificação ambígua, agrupamento,
  redação). O validador por LLM leva a lista do que **não** verificar.
- **Falha de conferência pede script, não agente.** Script que lê o PBIR é barato, reproduzível e
  não alucina. Agente dedicado só quando comandos e skills se mostrarem insuficientes. **Meça a
  adesão às regras antes de escrever mais regra:** se o desvio persiste, mais documento não o
  endereça.
- **Campo humano fica `[TODO]`, nunca inventado.** O que não está no projeto (objetivo do painel,
  nome no portal, ids do cliente, link do desenho, frequência de atualização) é perguntado numa única
  mensagem; o que não for respondido continua `[TODO]` e é listado na entrega.
- **Medir antes de fixar padrão.** Padrão de convenção vem de contagem de uso real num conjunto de
  relatórios, não de gosto.

## 9. Conferir o artefato, não o log

- Conferir o **artefato publicado** (item no Serviço, página no destino), não o log verde.
- Registrar **o que a mudança NÃO alterou** (o que foi provado neutro e como), junto do que alterou.
- Validação **diferencial**: comparar diagnósticos antes e depois, porque há erro pré-existente.
  Baseline de comparação fica no scratchpad.
- Depois de gerar arquivo por script, varrer caractere de controle (`< 0x20` fora de TAB, LF e CR);
  o `validate` do PBIR não vê o modelo.
- **Prova antes de construir:** premissa de modelagem (unicidade de chave, grão, neutralidade de uma
  conversão) se prova com consulta, e a decisão cita o número.

## 10. Script descartável

Script de execução e baseline (`antes.json`, `*.before.txt`) ficam no scratchpad, nunca no
repositório. O plano ou o spec guarda o **código como texto** (receita suficiente para refazer sem
o arquivo). Dado intermediário de cliente (CSV, extração) fica em pasta não versionada. Script
reaproveitável de verdade vira ferramenta do plugin, com teste e manutenção.

## 11. Comunicação de mudança

Aviso só para quem é afetado, dizendo o que mudou por relatório. Mensagem ao time ou ao cliente é
**redigida e entregue a você, não enviada**. Número que muda de base (percentual que cai porque o
denominador cresceu) é avisado **antes** de o cliente estranhar. Estudo de homologação ou prova de
conceito diz o limite: mostra até onde os visuais nativos chegam e registra o custo do dado, sem
esconder a restrição atrás de um relatório bonito.

## 12. Verificar e ler sem se enganar

### 12.A Verificador que passa verde sem verificar nada

**Regra.** Zero itens verificados é falha (ou aviso), nunca sucesso; o que o script não consegue
conferir vira aviso.

**Sintoma → causa → correção.** A checagem de sumário × títulos dizia "consistente" (12 de 13 verdes
eram falsos): o regex exigia `](#ancora)`, com links absolutos a lista extraída vinha vazia, os
órfãos eram zero e o laço não checava nada. Correção: tratar lista vazia como falha e testar com os
casos reais. Mesma família: inventário que lia a chave errada do `page.json` (`pageType` em vez de
`type`) e classificava página de tooltip como suporte; script que só lia a grafia legada de
visibilidade de página.

Registro: 2026-09 · testado no Desktop

### 12.B Erros de leitura do agente que se repetem

1. Quando você constrói no Desktop entre sessões, diferença entre documento e arquivo significa
   **documento atrasado**: pergunte "o que mudou de decisão?", não "o que quebrou?".
2. Número de ambiente de teste ou de construção não é dado de qualidade nem pendência de negócio.
3. Prova só nasce de sintoma, não de dúvida do agente; troca de tabela é operação normal.
4. Regra inferida lendo um arquivo não vira convenção sem testar o comportamento (um isolamento
   errado de parâmetro de campo quebrou dois toggles).
5. Visual que parece órfão pode ser padrão em uso em outra página (cartão atrás da rosca): conferir
   antes de apagar.

Registro: 2026-08 · observado, sem reprodução

### 12.C Investigar por que um filtro existe antes de mudá-lo

Antes de alterar um filtro herdado, reconstrua a origem dele: `git log -S` no projeto e o histórico
de chamados (quem pediu, quando, com que comportamento combinado). Trocar o texto de um filtro de
placeholder restaurou o comportamento acordado com o cliente sem decisão nova, e mostrou por que a
tabela antiga entrou em produção.

Registro: 2026-11 · observado, sem reprodução

### 12.D Plano parado envelhece: revalidar e reescrever

Um plano parado há dois meses tinha cerca de 60 caminhos que não existiam mais (renomes e remoções)
e uma leitura errada: um estado tido como "transitório a encerrar" era a própria solução, e a
execução o teria apagado em dois relatórios. Ao retomar, **revalide as premissas contra o
repositório atual e reescreva** spec e plano do zero, em vez de adaptá-los. Na execução, registre o
que o plano não previa.

Registro: 2026-10 · observado, sem reprodução

## 13. Levantamento de conformidade com as convenções

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**Quando.** Convenção que nasce depois de muitos painéis deixa desvio generalizado (num parque real,
só um relatório passava sem erro no auditor).

**Levantamento (só leitura).**

1. Snapshot da branch remota: `git archive origin/main | tar -x -C <pasta>` (o checkout local pode
   estar atrás).
2. Rodar só ferramentas de leitura: `audit_conventions.py` e `audit_model.py`
   (`pbi-forge:report-inspector`).
3. Classificar cada achado por **nível de certeza**: *objetivo* (verificável, desvio sem
   julgamento), *heurístico* (candidato, pode ser exceção legítima) e *regra a reconfirmar* (o uso
   real contradiz a regra).
4. Listar o que **não** foi conferido e por quê (`KEEPFILTERS` exige julgamento; o tema aplicado só o
   Desktop responde; o `validate` é diferencial).
5. Amostrar os achados, corrigir os falsos positivos do script e rodar de novo.
6. O documento do levantamento é **linha de base datada**, com a contagem por regra.

**Correção em ondas por risco, numa branch só.** (1) risco real: `logicalId` duplicado, bidirecional
`AutoDetected_*`, `MySQL.Database` sem `ReturnSingleDatabase`, slicer de período fora da ordem;
(2) relatório: painel de filtros nativo visível, título registrado, ordem de camadas, começando
pelos pais e propagando aos clones; (3) modelo: `summarizeBy: none` em chave e ordem, `dataCategory`
geográfica, medida fora da tabela de medidas e sem pasta; (4) nomenclatura de medida só quando o
painel for mexido por outro motivo (rename mexe em visual e documento). **Critério de saída:**
nenhuma contagem maior que a linha de base.

**Regra escrita que o uso contradiz** vai para decisão **antes** das ondas (ex.: uma opção de
conexão dada como "trava o Desktop" convivia com centenas de chamadas em modelos que funcionam:
reproduzir ou reescrever).

**Padronização carona.** No trabalho de um cliente, pode-se aplicar correção de padrão que **não
muda número nem nada que o cliente vê** (ordenar slicer de período, registrar título, desligar o
"?" do navegador). Não entram: medida, campo, posição de visual, cor. O commit declara que é
padronização, e com cliente externo combina-se antes.

Registro: 2026-11 · observado, sem reprodução

## 14. Git: importar histórico e migrar repositório

### 14.A Importar um repositório dentro de outro preservando o histórico

1. **Consolidar a origem localmente:** commitar o que só existe na máquina, sem push.
2. **Clone descartável** (`--no-local`, sem `origin`). `git filter-repo` em **duas passadas**:
   remoção (`--invert-paths --path-glob …`, para o que não pode entrar: dado real, testes) e
   renomeação (`--path-rename origem:destino`).
3. Verificar que **nenhum caminho do histórico** cai fora dos destinos
   (`git log --all --name-only | sort -u | grep -v …` vazio).
4. No destino: `fetch` + `merge --allow-unrelated-histories --no-ff`; tags mantidas; colisão
   resolvida a favor da versão mais nova.
5. Reestruturar com `git mv` (o `--follow` continua funcionando).

**Aceite:** conferência por hash de conteúdo, arquivo a arquivo (`git rev-parse HEAD:<origem>` ×
`HEAD:<destino>`), e `git log --all -- <caminho excluído>` vazio.

Registro: 2026-10 · observado, sem reprodução

### 14.B Migrar um repositório e encerrar a cópia em conta pessoal

`git clone --mirror <origem>` numa pasta temporária, `git push --mirror <destino>` e, em cada clone
de trabalho, só `git remote set-url origin <destino>` (sem reclonar); conferir que o hash da `main`
é igual nos três lugares. **Encerramento em dois tempos:** arquivar a origem (congela em leitura) →
conferir com um **clone limpo feito por outra pessoa** (prova que o acesso não depende do login
pessoal) → só então apagar. Arquivar não resolve governança: o conteúdo continua lá.

Registro: 2026-10 · observado, sem reprodução

## 15. Execução de scripts e permissões

Num repositório de ferramenta, a allowlist libera leitura e escrita de arquivo, `git status`, `log`,
`diff` e `branch`, e **um padrão por tipo de script** (`python -I *`, `powerbi-report-author *`).
Regras (num repositório cuja allowlist é por script): só rodar `.py` do próprio repositório,
chamado pelo caminho relativo, nunca script de fora; **nunca** `python -c`, `python -m` nem caminho
absoluto do interpretador (a regra de permissão casa pelo comando literal); script novo entra na
allowlist **versionada**, e quem mantém confere o `settings.local.json` pessoal (variantes `python`
e `python3`). Para editar texto, edição direta ou `sed`. Neste repositório a allowlist é por forma
(`python -I *`), então vale a mesma disciplina de só rodar código do repositório.

Registro: 2026-10 · observado, sem reprodução
