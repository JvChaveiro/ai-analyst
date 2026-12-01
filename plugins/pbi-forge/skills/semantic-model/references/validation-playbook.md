# Playbook de validação do modelo

Como provar uma premissa antes de construir e como provar que uma mudança **não alterou** os números.
Toda prova é uma consulta DAX de leitura (MCP `powerbi-modeling` ou DAX query view do Desktop), com
resultado esperado e **limiar de parada** escritos antes de rodar. Prova que passa sem ter dito o que
esperava não prova nada.

## 1. Princípios

- **Premissa se mede, não se assume.** "A chave é única", "o id é 1:1 com a chave substituta", "a
  tabela está no grão do registro": cada uma tem uma consulta que a confirma.
- **Escrever antes o que se espera e quando parar.** Ex.: "contagem de órfãos > 0 → parar e pedir
  decisão".
- **Dado velho não prova nada.** O Desktop abre pelo cache (`desktop.md` §3): medir logo depois de
  abrir mede o último refresh. "Antes × depois" só vale com os dois lados no mesmo instante.
- **Uma prova por pergunta,** com o número ao lado do esperado.
- **Registrar o que não mudou** (§15): a prova fecha a tarefa com a lista do que ficou igual.

Registro: 2026-09 · observado, sem reprodução

## 2. Provas DAX de premissa antes de construir

Cinco provas que cobrem a maioria das premissas de modelagem:

1. **Grão único:** `ROW("linhas", COUNTROWS(t), "chaves", DISTINCTCOUNT(t[k]))`. Os dois iguais; senão,
   parar.
2. **Chave casa entre tabelas:** `COUNTROWS(FILTER(A, NOT ISEMPTY(FILTER(B, B[k] = A[k]))))` ≈
   `COUNTROWS(A)`.
3. **Filtro propaga:** `CALCULATETABLE(ROW(...), dim[x] = "v")` menor que o mesmo `ROW` sem filtro, em
   todas as tabelas que deveriam obedecê-lo. Se alguma devolver o mesmo total, falta caminho (ver
   `modeling-conventions.md` §10).
4. **A soma fecha:** realizadas + pendentes = total; vitória + derrota + empate = total; soma dos
   baldes = total. Senão há nulo ou sobreposição.
5. **Unicidade da chave primária** de uma ponte depois de mudança de carga.

Registro: 2026-08 · observado, sem reprodução

## 3. Sanity check de coluna e de chave por DAX antes de usar

Antes de assumir a semântica pelo nome:

1. **Coluna que "deveria" ser contagem de X** e passa do total de X em parte das linhas: não é
   contagem de X; perguntar à origem.
2. **Chave candidata a relacionamento:** contar distintos × linhas e a sobreposição de valores com a
   outra tabela. Faixas disjuntas = é a chave da própria linha, não uma estrangeira.
3. **Zero órfão** na fato antes de relacionar.
4. **Grão:** se a fato não está no grão da entidade, verificar a dependência funcional (zero entidades
   com mais de um status). Havendo dependência, os baldes ainda particionam exato (§9).
5. **Aritmética:** soma dos baldes = total, percentual = parte/total, cada uma numa consulta DAX.

Registro: 2026-08 · observado, sem reprodução

## 4. Gates de dado antes de mudar filtro de linha

Mudança que altera **quais linhas entram** só depois de medir o efeito. Montar consultas de contagem
(G1…Gn) contra a origem, cada uma respondendo uma pergunta:

- quantas linhas o filtro extra traz;
- quantos fatos ficariam órfãos ao restringir a dimensão;
- quantas linhas entram ao remover um `IS NOT NULL`;
- se o valor a reclassificar existe.

Cada gate leva **interpretação esperada e limiar de parada** escritos antes (ex.: "G2 > 0 → parar e
pedir decisão"). Registrar a hipótese sobre onde as linhas vão parar (fato principal × tabela
complementar) para confirmar depois. Antes de mudar um filtro, também investigar por que ele existe:
o comentário de negócio da consulta costuma dizer.

Registro: 2026-08 · observado, sem reprodução

## 5. Grão da contagem: linha × identificador × documento

O "cliente" de um cartão pode ser a linha da dimensão (a unidade), um identificador externo (não 1:1
com a chave substituta) ou o documento fiscal (agrupa várias linhas). Antes de comparar o número do
painel com a planilha do cliente, **medir a contagem nos três grãos**: no caso observado, o documento
dava ~1/3 a menos. A premissa "o id é 1:1 com a chave" se mede (`DISTINCTCOUNT` por grupo), não se
assume.

Registro: 2026-08 · observado, sem reprodução

## 6. Paridade entre modelos irmãos

Artefatos nascidos por cópia (dois modelos da mesma base; páginas de um relatório) divergem bem mais
do que se supõe: a divergência é a regra. Comparar **mecanicamente**, lendo TMDL e `visual.json` e
diffando, não olhando a tela:

- **No modelo:** tabela a tabela, relacionamentos e medidas (DAX idêntico / só rename de tabela / só
  comentário / diferença real) e as propriedades de coluna em todas as tabelas comuns (`dataType`,
  `summarizeBy`, `dataCategory`, `sortByColumn`, `formatString`, `isHidden`, `isKey`, `displayFolder`,
  `SummarizationSetBy`).
- **Nas páginas:** campos e papéis (eixo, legenda, tooltip), rótulo de cada campo, título, tooltip de
  cabeçalho e formatação dos visuais equivalentes.

Cada divergência é **intencional** (registrar com justificativa, para ninguém "corrigir") ou **não
intencional** (corrigir). Montar a tabela "divergência → direção decidida", com fora do escopo
explícito. **Fechamento** por `diff -u` com dois checklists: o que **deve ter sumido** e o que **deve
continuar** (intencional). Projetos irmãos recebem cada mudança nos dois; o comum é copiado, não
compartilhado por arquivo. Cada tarefa: fechar o Desktop sem salvar → editar → `validate` diferencial
→ DAX antes × depois.

Registro: 2026-09 · observado, sem reprodução

## 7. Comparar dois modelos ao vivo: dois Desktops e uma bateria de DAX

Referência (o PBIX de produção, ou uma worktree destacada da `main`) num Desktop e a branch em outro,
ambos com dado real. A **mesma bateria** de medidas, com os mesmos nomes, nos dois.

- **Comparação por linha** (pares chave × produto): exportar de cada Desktop pelo cliente **ADOMD**
  (DLL que vem com o próprio Desktop) para arquivo e cruzar **fora da conversa**; não trazer milhares
  de linhas para o contexto do agente.
- **Normalizar placeholders** ("sem produto") dos dois lados antes de cruzar.
- **Método:** num relatório muito usado por cliente sensível a erro, "a tabela antiga era teste" não
  basta para descartar a comparação: a troca só conclui sem perda.

Registro: 2026-11 · observado, sem reprodução

## 8. Neutralidade de troca de fonte ou de consulta

Provar que trocar SQL nativo por M, repontar a partição ou trocar a dimensão **não muda o dado**.

**8.1 Mapa campo a campo.** Quando "trocar a tabela X pela Y" muda o grão, move colunas para
satélites, transforma flag em dimensão de motivo ou retipa a chave, não é rename. Montar antes a
tabela "campo antigo → campo novo → observação de grão" e confirmar com quem entrega a origem o
formato (views reescritas no lugar × objetos novos). O modelo de referência de outro painel **não é o
teto do esquema**.

**8.2 Ordem de execução.**
1. **Snapshot por DAX** das medidas-chave;
2. repontar as partições;
3. trocar a dimensão (preferir os nomes nativos da nova origem; alias com `Table.RenameColumns` logo
   após o `SelectColumns` só onde o nome é usado em relacionamento);
4. refresh;
5. comparar e **explicar** cada diferença pela causa esperada;
6. `validate` diferencial (baseline com `git stash push -u` / `stash pop`).

**8.3 Checkpoints** no mesmo filtro de cliente/período:
1. contagem distinta da chave;
2. `EXCEPT(VALUES(antiga[chave]), VALUES(nova[chave]))` **nos dois sentidos**;
3. cada medida migrada, por período;
4. existência (não vazio) para o que não tem equivalente 1:1.

Critério: diferença zero ou tolerância combinada. Comentários de negócio do M (por que um filtro
existe) sobrevivem ao reponte.

**8.4 Troca 1:1 de coluna** (código pelo identificador, ou qualquer substituição 1:1): contar distintos
dos dois em cada painel tocado. Diferença é erro de ligação (join ou coluna errada), não de dado. Mais
abertura e refresh no Desktop onde houve edição de SQL nativo (o `validate` não pega erro de M).

**8.5 Conversão SQL nativo → M.** (1) a lista exata de colunas que o TMDL declara: a M nova entrega
**as mesmas** (a menos = coluna quebrada; a mais = ruído); (2) tabela de equivalência regra SQL →
passo M; (3) DAX `ROW(...)` com 4 ou 5 métricas (linhas, linhas com documento, contagem de um rótulo,
volume, clientes) antes e depois do refresh, **todas idênticas**, ou reverter (`git checkout`) e
reportar qual divergiu; (4) amostra visual de valores formatados.

**8.6 Tabela-sonda no modelo vivo** (a exceção de `desktop.md` §8):
1. criar, pelo MCP, uma tabela oculta com a variante antiga da consulta e `columns` explícitas (o
   schema não é inferido da M);
2. dar refresh das duas partições **na mesma chamada**, para baterem na fonte no mesmo instante (senão
   a deriva da fonte entre cache e refresh aparece como "efeito da mudança");
3. comparar por DAX com `COUNTROWS` dos dois lados e `EXCEPT` **nos dois sentidos** sobre
   `SELECTCOLUMNS` de todas as colunas (igualdade linha a linha, não de agregado);
4. apagar as sondas; nada é salvo em disco. Sem cliente SQL na máquina, o próprio Desktop vira o
   ambiente de medição.

Registro: 2026-08 · observado, sem reprodução

## 9. Prova de partição de baldes: grão × dependência funcional

Para medidas ou baldes que devem particionar uma base:

- a soma dos baldes = a contagem distinta da base coberta;
- nenhum registro tem mais de um balde.

Uma tabela pode não estar no grão do registro (1,45 linha por registro) e ainda assim particionar
corretamente se o atributo for **funcionalmente dependente da chave**. Medidas no grão do **par**
entram em dois baldes (soma > total). Medir também a **cobertura** (registros sem linha ficam fora dos
baldes) e reportar como achado de negócio, não como defeito.

Registro: 2026-08 · observado, sem reprodução

## 10. Cobertura de chave entre fatos, antes de ligar e antes de "corrigir"

**Sintoma:** um cartão de área ~20× menor que o real. **Causa:** a fato auxiliar usava uma chave de
entidade que quase não casava com a fato principal (~6% de match); a tabela nova casava ~100%.

**Receita:**
1. medir a **% de chaves que casam** antes de ligar fatos;
2. para explicar as faltas, SQL com CTEs que classifica cada linha da fato principal no primeiro caso
   em que acha valor: 1 = mesmo grão (já aparece), 2 = mesma entidade em outro período do recorte,
   3 = período fora do recorte, 4 = mesma entidade e período em outro território, 5 = território fora
   do escopo, 6 = sem valor nenhum;
3. conferir que o caso 1 bate com o cartão.

Isso separa defeito do BI de lançamento incompleto na origem (que fica para o cliente tratar, **sem
paliativo no BI** que mude o significado do número). Cuidado: valor repetido por território infla a
soma agregada.

Registro: 2026-11 · observado, sem reprodução

## 11. Invariantes para conferir troca de medida (antes × depois)

Ao trocar a base de uma contagem (ex.: contas → documentos distintos), rodar no mesmo dado as medidas
antigas e novas por recorte (total, abertura do painel, cada período) e checar:

- **desigualdades que têm de valer:** distintos do nível mais grosso ≤ do mais fino; subconjunto ≤
  soma das linhas quando há sobreposição;
- **igualdades por construção:** cartão = total de outro visual que usa a mesma medida.

**Armadilha correlata:** conferir o **estado de filtro de abertura**. Números "validados" sem a
seleção padrão somavam dois períodos.

Registro: 2026-11 · observado, sem reprodução

## 12. Página de validação oculta com casos reais lado a lado

Para validar uma regra com quem decide, criar uma página **oculta** no modo de leitura e fora do
navegador, com slicers de recorte e uma tabela de detalhe que reproduz as colunas da planilha do
cliente **lado a lado** com as do modelo, mais colunas calculadas de apoio ("caso da regra", flag de
caso especial). A tabela abre ordenada pela flag, então os casos difíceis aparecem no topo sem filtro.
Medidas de validação numa pasta própria, sem tocar nas oficiais; o `.Report` das páginas oficiais fica
intocado. Serve também de roteiro quando a regra vai para a origem (`modeling-conventions.md` §22).

Registro: 2026-07 · observado, sem reprodução

## 13. Validação contra o banco por amostra

1. Escolher no modelo uma **amostra média** que contenha todas as categorias (tipos, usuários,
   valores). Mapear os ids do modelo para os da fonte e montar a tabela "fonte × painel", KPI a KPI.
2. **Registrar o que a amostra não cobre** e escolher uma segunda amostra que cubra.
3. **Protocolo em banco de produção:** começar por `information_schema` (estrutura, estimativa de
   linhas) e só depois contagens filtradas pela chave indexada; hint de tempo máximo
   (`/*+ MAX_EXECUTION_TIME(5000) */` no MySQL; `statement_timeout` no Postgres); `EXPLAIN` antes (sem
   varredura total nas tabelas grandes); **só leitura**; coluna BLOB ou imagem nunca no `SELECT`;
   atenção ao cliente SQL que corta o resultado (200 linhas) e preferir a versão agregada; resultados
   em arquivo fora do versionamento.
4. Guardar as consultas parametrizadas para repetir em outra amostra.

Registro: 2026-11 · observado, sem reprodução

## 14. Construir a arquitetura nova em paralelo e virar depois

Manter as tabelas e medidas antigas intactas; adicionar as novas ao lado, com **medidas de checkpoint
de sufixo `_new`** numa pasta própria, e comparar numa tabela no Desktop. **Na virada:**

1. desativar os relacionamentos antigos e ativar os novos (**nunca os dois lados ativos ao mesmo
   tempo**, senão há ambiguidade);
2. reescrever as medidas **originais** com a lógica nova (o nome se mantém, os visuais não quebram);
3. apagar as `_new`;
4. reapontar os visuais que usam **coluna** direta da tabela antiga;
5. só então remover a tabela antiga, depois de `grep` confirmar zero referência no `.Report`.

Ao apagar ou renomear medida, varrer também tabelas calculadas
(`modeling-conventions.md` §19).

Registro: 2026-09 · observado, sem reprodução

## 15. Registrar a evidência e "o que esta mudança NÃO alterou"

Ao mexer em número entregue, fechar a tarefa com:

1. uma tabela de **antes × depois medida**, com fonte, data e método reproduzível;
2. a lista das **condições pré-existentes que continuam iguais** (erros antigos do `validate`,
   divergências aceitas, deriva da fonte no intervalo).

Serve para responder um apontamento futuro ("esse número mudou por causa de vocês?") sem reabrir
investigação nem remedir. Funciona como seção de template de nota técnica de entrega (sem os números).

Registro: 2026-09 · observado, sem reprodução

## 16. O que o `validate` não prova sobre o modelo

O `powerbi-report-author validate` lê só a pasta `.Report`. Logo: mudança só no TMDL não deve mover os
números (se mover, é erro de edição, ex.: campo usado por visual que sumiu), e `validate` limpo **não
prova nada** sobre o modelo. Ele não acusa ambiguidade de relacionamento, `queryGroup` faltando nem
opção de conexão que trava o Desktop, e não executa M nem SQL. O que cobre o modelo são as provas
deste arquivo e a abertura com refresh no Desktop.

Registro: 2026-09 · testado no Desktop
