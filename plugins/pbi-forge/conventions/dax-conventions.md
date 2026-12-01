# Convenções de DAX

Referência de nomenclatura, escrita, organização e armadilhas de medidas e colunas calculadas.
Vale para o TMDL de qualquer modelo semântico PBIP. Tabelas, relacionamentos e colunas ficam em
`modeling-conventions.md`; Power Query em `power-query-conventions.md`; o que fica de fora do DAX
e vai para o visual, em `pbip-conventions.md`.

Como ler as marcas:

- Seção ou item com o selo **Estilo da casa** é convenção, não fato da ferramenta. Convenção do
  cliente, quando existir (registrada em `clients/<nome>/NOTES.md`), prevalece. O índice de todos
  os selos está em `house-style.md`.
- Seção sem selo descreve comportamento do DAX ou do Desktop e não tem exceção por cliente.
- Exemplos usam o domínio neutro: `dim_customer`, `dim_product`, `dim_date`, `fact_sales`.

---

## 1. Princípios

1. **O nome diz o cálculo.** Quem lê `sales__sum--eqOnline` sabe o que a medida devolve sem abrir a
   expressão. Nome que mente sobre o cálculo é pior que nome antigo (ver §6.1 e §7.4).
2. **Flag devolve booleano.** Medida chamada `flag` devolve `TRUE`/`FALSE`, não `1`/`BLANK()`
   (§6.1).
3. **Toda medida mora numa pasta de exibição** (`displayFolder`). Medida solta é desvio (§3).
4. **Todas as medidas ficam na tabela `measure`**, nunca numa tabela de eixo, de parâmetro ou de
   dado.
5. **Todo código (DAX, M, SQL) em inglês.** O texto que o usuário vê (rótulo, título) segue o
   idioma do relatório.
6. **Formatação mora na medida**, não na coluna (§4.4).
7. **O filtro de negócio mora na medida**, não no filtro do visual (§4.1).
8. **Vocabulário do cliente nunca entra como constante em DAX** de modelo replicável (§6.16).
9. **A regra de negócio mora na camada mais a montante que o cliente controla** (DW, view,
   dataflow, planilha mestre). DAX que redefine uma classificação conforme o filtro aplicado é
   sinal de que a regra está na camada errada.

---

## 2. Nomenclatura

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### 2.1 Formato

```
<bloco>__<elemento>--<modificador>
```

- **Bloco**: entidade ou métrica principal, em `camelCase`, em inglês (`sales`, `orders`,
  `customers`, `unitPrice`).
- **Elemento**: o tipo de cálculo ou a natureza do retorno. Lista fechada (§2.2).
- **Modificador** (opcional): filtro ou condição aplicada, depois de `--` (§2.3).

`__` aparece uma vez só por nome: separa o bloco do elemento e nada mais.

### 2.2 Elementos

| Elemento | Significado | Exemplo |
|---|---|---|
| `sum` | soma | `sales__sum` |
| `avg` | média | `rating__avg` |
| `count` | contagem simples | `status__count` |
| `countd` | contagem distinta | `customers__countd` |
| `countrows` | contagem de linhas | `orders__countrows` |
| `pct` | percentual | `conversion__pct` |
| `text` | texto (rótulo, tooltip, título dinâmico) | `salesTitle__text` |
| `flag` | booleano (visibilidade, formatação condicional) | `customerStrategic__flag` |
| `img` | URL de imagem ou SVG | `statusIcon__img` |

Exceções aceitas, porque não cabem em nenhum elemento: a medida que devolve **cor** (formatação
condicional) fica sem elemento; a medida que devolve o **número da etapa atual** (§6.12) é
`currentStage`. Exceção nova se registra aqui antes de ser usada.

### 2.3 Modificadores

| Modificador | Operador | Exemplo |
|---|---|---|
| `gt` | `>` | `rating__avg--gt0` |
| `lt` | `<` | `sales__sum--lt1000` |
| `gte` | `>=` | `status__count--gte10` |
| `lte` | `<=` | `customers__count--lte50` |
| `eq` | `=` | `orders__countrows--eqCompleted` |
| `ne` | `<>` | `orders__count--neCancelled` |

- No máximo **2 modificadores** por medida. Se precisar de mais, o bloco está mal nomeado:
  renomear o bloco.
- **Sem herança de modificador**: a medida que referencia outra não replica os modificadores da
  referenciada.
- Condição de **3 ou mais ramos** não recebe `--eq<Coisa>`: o nome mentiria.
- `--current` marca a variante "só na etapa atual da entidade" (§6.12).

Leitura de exemplo: `orders__countrows--eqCompleted` conta linhas de pedido com status
"Completed"; `rating__avg--gt0--eqLastPeriod` é a média das notas maiores que zero no período
anterior.

### 2.4 Requisito: `--req<Coisa>` e `emptyState`

`--req<Coisa>` significa "só responde quando `<Coisa>` está selecionada" (gate com
`ISFILTERED(dim[col])` ou `HASONEFILTER`). O padrão de estado vazio é
`emptyState<Aspecto>__<elemento>--req<Coisa>`: quando nada está selecionado, o visual mostra um
SVG (`__img`) e textos ou cores (`__text`) de estado vazio em vez de número. Receita e armadilhas em
§6.9.

Forma mais limpa para modelo replicável: isolar o gate numa medida
`<coisa>__flag--eqOne` e fazer as variantes usarem `IF( NOT [gate], … )`.

### 2.5 Variáveis internas

Variável usa `_` no lugar de `--`, porque `--` comenta linha em DAX. Prefixo `_` para todo tipo de
variável interna, inclusive coluna criada em `ADDCOLUMNS`:

```dax
VAR _sales__sum_eqOnline = CALCULATE( [sales__sum], KEEPFILTERS( dim_channel[channel] = "Online" ) )
```

### 2.6 Camadas: base → `--gt0` → `Formatted`

Um valor exposto em vários lugares pode ter até três medidas encadeadas, cada uma referenciando a
anterior:

1. **base crua** (soma, contagem): número cheio, usado em tabela;
2. **`--gt0`**: só o filtro `> 0`;
3. **`<bloco>Formatted__sum--gt0`**: formatação dinâmica (Bi/Mi/mil) e `--` para branco ou zero,
   usada em cartão.

Regras:

- contagem de entidade não leva camada `Formatted` (é sempre inteiro), e o `cardVisual` já mostra
  `--` para branco por conta própria;
- número no prefixo ou na pasta indica "tem contexto de etapa"; sem número é a base;
- medidas que parecem duplicadas mas têm contexto diferente se separam por **nome e pasta**, não
  por um sufixo extra.

### 2.7 Medidas de tooltip

Prefixo `tooltip` marca medida do tipo `text` sem modificador, que devolve o texto literal do
ícone "i" (`tooltipSalesByCategory`). Para ler o texto, leia a expressão: o valor está entre
aspas.

### 2.8 Medida de eixo

Medida que entrega uma medida-base vista por um eixo customizado se chama
`<prefixo da coluna>-<medida-base>` (hífen simples), por exemplo `region-sales__sum--eqOnline`.
O prefixo segue a **coluna** da tabela de eixo (`sup_axis_<campo>`, ver `modeling-conventions.md`),
não o rótulo de negócio da página. Medida que mora na tabela de eixo mas não é versão de eixo de
nenhuma base (um gate) fica sem prefixo.

---

## 3. Organização do modelo

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- **Prefixos de tabela** pela natureza semântica, não pela origem técnica: `dim_` (atributos),
  `fact_` (eventos e transações, inclusive tabela DAX cuja fonte são lançamentos reais), `bridge_`
  (M:N), `sup_` (apoio: eixo, parâmetro, carimbo de atualização; quase sempre tabela calculada).
  Tabela de eixo: `sup_axis_<campo>`, nomeada pelo campo que expõe e não pelo rótulo de negócio.
- **Tabela `measure`** (minúscula) guarda todas as medidas.
- **`displayFolder` obrigatório, no plural**: `volumes`, `customers`, `tooltips`, `measures`.
  Critério de agrupamento por entidade ou assunto, com subpasta quando um corte se repete
  (`volumes\brands`).
- **`others`** é para o que não tem grupo, inclusive a medida de texto de título ou rótulo.
  `tooltips` guarda só o texto do ícone "i".
- **Coluna calculada** segue a mesma nomenclatura das medidas e vive na pasta `calculated_columns`
  (underscore, não espaço).
- **Pasta nova se combina antes de criar**: o custo de uma pasta errada é ela se propagar para todo
  clone do relatório.
- **DAX sempre com `tabela[coluna]`** para coluna, e medida sem prefixo de tabela (`[sales__sum]`,
  não `measure[sales__sum]`).
- **Rename estrutural não traduz vocabulário**: mudar a família do nome não é ocasião para
  trocar idioma de rótulo.

---

## 4. Escrita de medida e comentários

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### 4.1 Escrita

1. **Medida com filtro cita a medida-base** (`CALCULATE( [orders__countd], … )`), nunca repete a
   agregação crua.
2. **Medida de mais de uma linha começa na linha 2**: linha em branco depois do `=` no TMDL
   (forma SQLBI).
3. **Filtro de negócio na medida**, não no filtro do visual.
4. Nunca usar a sintaxe abreviada do `CALCULATE`, isto é, `[medida](filtro)`. O predicado booleano
   dentro de `CALCULATE` ou de `KEEPFILTERS` não é sintaxe abreviada: é a forma certa.
5. Operador abre nova linha quando a expressão quebra; indentação de 4 espaços; vírgula no fim do
   argumento anterior.
6. O bloco de fórmula de negócio é propagado igual para todas as variantes de uma medida, copiado do
   ancestral documentado.

### 4.2 Comentários

- Comentário só de **porquê**, nunca de "o quê" (o código já diz).
- **Sem changelog em comentário**: nada de `///` datados nem bloco `/* */` de histórico.
  Histórico é do git.
- Medida **complexa** (mais de 1 variável, ou que referencia mais de 2 outras medidas) leva
  cabeçalho antes da expressão:

```dax
/*
  Descrição: <descrição breve>
  Dependências: <medidas referenciadas>
*/
```

  Medida simples (`SUM`, `DISTINCTCOUNT`, `CALCULATE` com filtro direto) não leva cabeçalho.
- Quando há escolha de negócio embutida (média simples × ponderada, §6.5), o comentário registra
  qual foi escolhida e por quê.

### 4.3 `formatString`

`formatString` explícito em toda medida. `0` puro é desvio.

| Tipo | `formatString` |
|---|---|
| contagem | `#,0` |
| média, volume | `#,0.0` |
| percentual | `#,0.0%;-#,0.0%;#,0.0%` |
| moeda | `"R$" #,0` (o símbolo é configuração do cliente) |

### 4.4 Formatação só na medida; unidade no cabeçalho

Coluna do modelo não recebe `formatString` de percentual: a formatação mora na medida, para os
visuais não divergirem. Quando uma tabela exibe uma coluna crua que é percentual, a unidade vai no
rótulo do cabeçalho ("Clay (%)").

---

## 5. `KEEPFILTERS`

### 5.1 Mecanismo (fato)

`CALCULATE( m, dim[col] = "x" )` equivale a `FILTER( ALL( dim[col] ), dim[col] = "x" )`. Por embutir
o `ALL`, o predicado **sobrescreve** a seleção do usuário naquela coluna. Com `KEEPFILTERS`, o filtro
da medida se **cruza** com o que já existe na coluna.

Exemplo: numa tabela com a coluna `status`, `CALCULATE( [base], KEEPFILTERS( t[status] = "Done" ) )`
mostra valor só na linha "Done". Sem `KEEPFILTERS`, o valor de "Done" se repete em todas as
linhas. Se nada filtra a coluna hoje, o resultado é idêntico, mas a medida passa a ignorar a seleção
em silêncio no dia em que entrar um slicer ou ela for copiada.

Fontes: Microsoft Learn (KEEPFILTERS; CALCULATE, expressões de filtro booleanas) e SQLBI.

### 5.2 Régua

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

1. **Um filtro por coluna** dentro de `CALCULATE` leva `KEEPFILTERS`. É padrão, não escolha por
   medida.
2. **Forma curta**: `CALCULATE( [base], KEEPFILTERS( t[col] = "x" ) )`. Não trocar por `FILTER` +
   `ALL`, que é verboso e não agrega.
3. **Dois ou mais filtros: caso a caso.** Um predicado booleano só referencia colunas de **uma
   tabela**; filtros em tabelas diferentes pedem um `KEEPFILTERS` para cada, e a medida cresce. Em
   medida composta que traduz uma definição específica do cliente (vários critérios para dizer o que
   conta como "concluído"), o `KEEPFILTERS` perde o valor: a medida já não varia de forma útil numa
   tabela com a coluna `status`.
4. Não se mediu custo de desempenho que justifique avaliar caso a caso o filtro único.
5. **Comparação de duas colunas** no `CALCULATE` (filtro de tabela implícito) não leva
   `KEEPFILTERS`.

### 5.3 Exceções

Não leva `KEEPFILTERS`:

- filtro em **coluna booleana de controle** construída pela engenharia de dados (1/0, true/false),
  não exibida ao usuário;
- filtro em **chave** `_nk`/`_sk`: essas colunas nunca aparecem num visual ao lado da medida, então
  não há o que proteger;
- **predicado nu que sobrepõe de propósito** (§6.17);
- `KEEPFILTERS` que contradiz um `ALL( dim )` no mesmo `CALCULATE`;
- filtro na própria coluna do `SELECTEDVALUE` (é indiferente).

Cada exceção mapeada se registra junto da medida ("não acrescentar `KEEPFILTERS` aqui") ou numa
tabela de exceções do relatório, com o motivo. Exemplo de linha:

| Medida | Relatório | Motivo |
|---|---|---|
| `orders__countd--eqVisited` | funil de vendas | vários filtros (tipo de visita e status) e nada no painel filtra essas colunas. Revisitar se entrar segmentação por elas, ou se a medida for copiada para relatório que as filtre |

---

## 6. Padrões e armadilhas

Cada item segue o formato: título, regra, sintoma ou porquê, causa, correção e a linha de
`Registro`.

### 6.1 Flag é booleana, não sentinela

**Regra.** Medida chamada `flag` devolve `TRUE()`/`FALSE()`.

**Sintoma.** A medida devolve `1`/`BLANK()` e os consumidores testam `ISBLANK([…])`.

**Causa.** O nome mente sobre o que a medida é, e quem a reaproveita herda a inversão.

**Correção.** Reescrever para booleano (`cond1 || cond2 || cond3`, preservando a tabela-verdade e a
ordem de avaliação), dar à medida um `formatString` de booleano (`"TRUE";"TRUE";"FALSE"`, no escape
que o TMDL pedir) e trocar os consumidores por `NOT [flag]`. Condição de 3 ou mais ramos não recebe
`--eq<Coisa>`.

Registro: 2026-08 · observado, sem reprodução

### 6.2 `+ 0` explode visual de tabela

**Regra.** Medida usada em tabela, matriz ou listagem devolve `BLANK()` fora do dado. O "0" do
cartão vem da exibição, não da medida.

**Sintoma.** Tabela com várias dimensões no eixo não termina de carregar, ou gera cerca de 10 vezes
mais linhas que o esperado (178 mil em vez de 15 mil) e fica cerca de 10 vezes mais lenta.

**Causa.** As colunas usavam as medidas dos cartões, que terminam em `+ 0` (ou `COALESCE( …, 0 )`,
ou `IF( ISBLANK( … ), 0 )`) e por isso nunca devolvem `BLANK`. O motor não consegue descartar as
combinações sem dado e monta o produto de todas as dimensões do eixo antes de filtrar.

**Correção.** A medida devolve `BLANK()` fora do dado; o cartão mostra o zero por `showBlankAs` no
rótulo. A consulta equivalente ao visual caiu para cerca de 0,1 s.

Registro: 2026-10 · testado no Desktop

### 6.3 Listagem no grão da fato: coluna física vence medida

**Regra.** Tabela que lista linhas no grão de uma fato e precisa de valores de outra fato no mesmo
grão usa **coluna física** (do Power Query ou calculada), somada por medida simples.

**Prova.** Três alternativas medidas com a consulta DAX equivalente ao visual, com cache limpo:

| Alternativa | Tempo | Pico de memória | Observação |
|---|---|---|---|
| medidas com `TREATAS` | 0,76 s | 135 MB | perde as linhas sem valor |
| medidas que devolvem 0 quando a linha existe | 3,79 s | 486 MB | |
| coluna física (calculada ou do M) | 0,25 s | 42 MB | cerca de 1 s no refresh, ~150 KB no modelo |

**Definitivo.** O valor vir pronto da origem, com o mesmo nome de coluna. O método (comparar
alternativas pela consulta DAX do visual, cache frio, registrando linhas, tempo e memória) serve
para qualquer decisão medida × coluna.

Registro: 2026-10 · testado no Desktop

### 6.4 Formato dinâmico de unidade

**Regra.** Para mostrar a unidade só no nível de linha, use **expressão de formato dinâmico** na
própria medida, não uma medida espelho com outro formato.

```dax
IF( ISINSCOPE( dim_customer[customer_id] ), "#,0 ""un""", "#,0" )
```

No escopo da linha o valor sai como `350 un`; fora dele (cartão, total) sai `350`. Uma medida, dois
formatos.

Registro: 2026-10 · testado no Desktop

### 6.5 Média de razões × razão de somas

**Regra.** `AVERAGE` de uma razão por linha e `Σ numerador ÷ Σ denominador` são medidas
diferentes. Escolher com o negócio e registrar a escolha.

**Sintoma.** Os dois cálculos diferem por fator grande (no caso, quase metade).

**Causa.** A média simples dá o mesmo peso a linhas de tamanhos muito diferentes; a razão de somas
pondera pelo denominador.

**Correção.** Decidir com o dono do negócio e deixar no comentário da própria medida qual foi
escolhida e por quê (comentário de "porquê", §4.2).

Registro: 2026-10 · testado no Desktop

### 6.6 Média de diferença só com pares completos

**Regra.** Antes de calcular a diferença média entre dois lados (tratamento − controle), filtrar só
as unidades que têm **os dois lados** presentes.

**Sintoma.** Uma "taxa de sucesso" (diferença média) absurda em alguns produtos.

**Causa.** Unidades sem o par (só um lado medido) entravam com o valor inteiro de um lado como se
fosse a diferença.

**Correção.** A medida restringe a unidades com os dois lados antes de calcular a média.

Registro: 2026-11 · observado, sem reprodução

### 6.7 Unidade mista: expor a unidade

**Regra.** Quando a unidade (litro, quilo, dose) é atributo por linha da fato, `SUM( quantidade )`
soma grandezas diferentes. Não decidir no BI: levar ao dono do negócio.

**Sintoma.** O volume somado mistura unidades no mesmo eixo.

**Opções.** Quebrar por unidade; manter a unidade como legenda ou série do visual (evita comparar
unidades sem perceber), sem medida nova nem restrição a uma unidade; ou trocar a métrica para valor
monetário, que não tem o problema.

Registro: 2026-08 · observado, sem reprodução

### 6.8 Tempo em gráfico

**Regra.** Duração em gráfico: ou decimal com máscara no rótulo, ou medida de texto com guarda de
vazio.

1. **Decimal.** A medida devolve a duração como **fração de dia** (`formatString: #,0.0000`) e a
   máscara `hh:mm:ss` entra na formatação do **rótulo de dados** do visual.
2. **Texto.** Medida de texto `FORMAT( TIME( … ), "hh:mm:ss" )` sobre a decimal, **com guarda de
   vazio**, entrando como rótulo personalizado (`labels.dynamicLabelValue`).

```dax
IF( ISBLANK( [duration__sum] ), BLANK(), FORMAT( [duration__sum], "hh:mm:ss" ) )
```

**Sintoma sem a guarda.** A medida devolve "00:00:00" para quem não tem tempo e o visual passa a
listar todo mundo.

A mesma técnica vale para subtítulo dinâmico ("Total de pontos: N") com medida de texto.

Registro: 2026-10 · testado no Desktop

### 6.9 Estado vazio: `HASONEFILTER` × `ISFILTERED`

**Regra.** Gráfico que exige seleção devolve `BLANK()` quando a condição falha, e um cartão de
estado vazio aparece **por baixo** dele.

**Montagem.**

1. Uma flag por slicer, combinadas numa flag única.
2. A medida do gráfico leva o sufixo de requisito (`--req<Condição>`) e devolve `BLANK()` quando a
   condição falha.
3. O cartão de estado vazio fica com `z` menor que o gráfico (o tema sem fundo de visual deixa ver),
   com ícone (medida `__img` SVG), título e subtítulo vindos de medidas que só aparecem quando a
   condição falha.
4. Os slicers do bloco filtram só o gráfico e o cartão (`NoFilter` para o resto).

**Escolha da função pelo requisito.** `HASONEFILTER` exige exatamente um item (trava com dois ou
mais); `ISFILTERED` aceita qualquer seleção. Nomear a flag pelo comportamento:
`customerFiltered__flag` (qualquer seleção) × `customer__flag--eqOne` (exatamente um).

```dax
sales__sum--reqCustomer =
    IF( [customerFiltered__flag], [sales__sum] )
```

**Armadilha.** Não usar `strictSingleSelect` no slicer: ele seleciona o primeiro item sozinho e mata
o estado vazio. Quando o modelo muda, rever as dependentes (medida, estado vazio, rótulo fixo de
cartão) e remover as flags que deixaram de ser necessárias.

Registro: 2026-10 · testado no Desktop

### 6.10 Ausente de um lado da comparação: balde explícito

**Regra.** Comparação lado a lado com valor ausente num dos lados cai num **balde explícito** ("Sem
resultados"), carregado como dimensão inline.

**Sintoma.** Erro de conversão na comparação.

**Cuidado.** O mesmo rótulo em duas dimensões com significados diferentes (sem disputa × sem
parâmetro cadastrado) precisa ser separado no glossário e na documentação do painel.

Registro: 2026-09 · observado, sem reprodução

### 6.11 Recorte fixo: variante de medida × slicer pré-selecionado

**Regra.** Para fixar uma visão (uma marca, um canal) numa página, avaliar primeiro um **slicer de
seleção única com o valor pré-selecionado**. Variante de medida com o filtro embutido (`--eqOnline`)
só quando o usuário não pode trocar a visão.

**Porquê.** A variante custou 15 medidas novas e cerca de 23 visuais repontados, porque as medidas
base eram usadas em outras páginas. O slicer pré-selecionado atingiu o mesmo objetivo sem medida
nova. Medida usada em várias páginas não se edita no lugar: cria-se a variante, usada só onde o
recorte vale (checar uso cruzado antes).

Registro: 2026-08 · testado no Desktop

### 6.12 Estágio atual por entidade e medida de etapa de funil

**Regra.** Para um kanban ou funil em que cada entidade aparece só na etapa mais avançada, uma
medida de apoio devolve a etapa atual e as medidas por etapa a usam como filtro.

```dax
currentStage =
    SWITCH(
        TRUE(),
        [stage3__countd] > 0, 3,
        [stage2__countd] > 0, 2,
        [stage1__countd] > 0, 1
    )

stage2__countd--current =
    CALCULATE(
        [stage2__countd],
        FILTER( VALUES( dim_customer[customer_sk] ), [currentStage] = 2 )
    )

funnel__countd =
    COUNTROWS( FILTER( VALUES( dim_customer[customer_sk] ), NOT ISBLANK( [currentStage] ) ) )
```

- Usar `> 0` e não `NOT ISBLANK`, quando algum placeholder devolve 0 (cairia na etapa).
- O escopo vai **dentro** da medida, porque filtro de medida em `cardVisual` sem agrupamento é
  avaliado no contexto total, e o escopo por filtro de visual não recorta o cartão.
- O total do funil vem de uma só fonte (a medida de apoio), em vez de somar N medidas.
- "Total da etapa" (sem recorte) e "total da coluna" (com recorte) são leituras diferentes e podem
  conviver: cabeçalho de coluna mostra o total da coluna; faixa de totalizadores mostra o total da
  etapa.
- Cadeia de medidas: base → `--gt0` → `--current` → `Formatted--current`.

**Alternativas testadas e descartadas.** Filtro de medida no visual (não funciona em cabeçalho sem
agrupamento); tabela calculada de etapa no grão da entidade (erra quando a etapa depende de outro
filtro, como o período); tabela "magra" de etapa como filtro (filtro em coluna de uma fato não
propaga para outra); tabela desconectada com `SWITCH` genérico (menos medidas, mas recusada por
dificultar a manutenção).

Registro: 2026-08 · testado no Desktop

### 6.13 Alternar duas medidas: parâmetro de campo, não grupo de cálculo

**Regra.** Para o usuário alternar entre duas medidas **diferentes** no mesmo visual, use
**parâmetro de campo**. Grupo de cálculo não serve.

**Causa.** Um grupo de cálculo aplica um modificador sobre `SELECTEDMEASURE()`. Trocar por outra
medida exigiria `CALCULATE( [outra] )` ignorando `SELECTEDMEASURE()`, o que anula o recurso.

**Correção.**

```dax
sup_measure_toggle = {
    ( "Volume", NAMEOF( [volume__sum] ), 0 ),
    ( "Value", NAMEOF( [amount__sum] ), 1 )
}
```

O toggle é um `advancedSlicerVisual` ligado à coluna visível. Forma do TMDL do parâmetro (coluna
oculta com `ParameterMetadata`, coluna de ordem) em `modeling-conventions.md`; o mecanismo no
visual (`fieldParameters`, `active` por projeção) e a regra de decisão field parameter × grupo de
cálculo × bookmark em `pbip-conventions.md`.

Registro: 2026-08 · testado no Desktop

### 6.14 Slicer "não vazio" com `factRows__countrows`

**Regra.** Para o slicer listar só os membros com dado, aplique como filtro de visual oculto e
travado ("não está em branco") a medida de apoio `factRows__countrows` (um `COUNTROWS` da fato).
Substitui relacionamento bidirecional.

**Cuidados.**

1. Se uma dimensão só alcança uma das fatos, somar contagens de várias fatos não poda nada (a soma
   nunca fica vazia). Uma medida por fato (`salesRows__countrows`, `returnsRows__countrows`) e cada
   slicer usa a da fato que sua dimensão alcança. Dimensão que não liga a fato nenhuma não poda.
2. Slicer sincronizado entre páginas soma o `COUNTROWS` das fatos de **todas** elas, senão as outras
   abas mostram só parte.
3. Não aplicar em toggle de parâmetro de campo (tabela desconectada) nem, por hábito, em slicer de
   data.
4. Depois de limpar filtros, conferir que nenhum slicer perdeu a condição.

**Sintoma de erro real.** Slicer usando a medida de apoio de **outra** página omitia períodos com
dado.

O filtro é invisível ao usuário: registrar na documentação do painel.

Registro: 2026-10 · testado no Desktop

### 6.15 Texto composto no rótulo de referência

**Regra.** Dois rótulos de referência não cabem num cartão pequeno: use **um** rótulo cujo valor é
uma medida DAX que já monta os dois textos, com `textWrap: false`.

**Porquê.** `showBlankAs` é literal: texto que varia com o dado só sai por medida. Texto composto é
problema de DAX, não de layout.

Registro: 2026-08 · testado no Desktop

### 6.16 Vocabulário do cliente nunca como constante em DAX

**Regra.** Em relatório replicável (clonado para vários clientes), os valores de certas dimensões
("tipo de campo" com o nome da empresa e dos concorrentes) são vocabulário de cada cliente. A
dimensão entra só como **eixo, série ou slicer**, com uma medida no Y.

**Sintoma.** `CALCULATE( …, dim[col] = "Cliente Exemplo" )` crava o cliente no produto: a cópia para
o cliente seguinte herda uma customização.

**Correção.** Não pôr o valor como constante; a coluna de ordem serve para ordenar e não se inventa
que "ordem 1 somos nós". Checável por busca de literais no TMDL das medidas.

Registro: 2026-08 · testado no Desktop

### 6.17 Predicado nu que sobrepõe de propósito

**Regra.** Ler o requisito antes de aplicar a régua do `KEEPFILTERS`.

**Sintoma.** Depois de "aplicar a régua", uma coluna do gráfico some (valor → vazio).

**Causa.** O predicado `CALCULATE( …, dim[col] = _sel )` sem `KEEPFILTERS` **sobrepõe** o filtro
externo em vez de cruzar, e era isso que permitia mostrar as outras categorias do mesmo grupo (todos
os períodos do mesmo ano quando um período está selecionado).

**Correção.** Reverter e registrar a medida como exceção mapeada (§5.3). Antes de padronizar um
`CALCULATE`, ver o que ele entrega no visual.

Registro: 2026-08 · testado no Desktop

### 6.18 "Melhor classificação" com `EXCEPT`

**Regra.** Para contar cada entidade agregada uma única vez, no melhor tipo que ela tem, sem coluna
de ranking: cada tipo conta as entidades que têm aquele tipo **menos** as que já têm algum tipo
melhor, seguindo a ordem de precedência (A > B > C).

```dax
customersTierB__countd =
    VAR _withB = CALCULATETABLE( VALUES( fact_sales[customer_sk] ), KEEPFILTERS( fact_sales[tier] = "B" ) )
    VAR _withA = CALCULATETABLE( VALUES( fact_sales[customer_sk] ), KEEPFILTERS( fact_sales[tier] = "A" ) )
    RETURN COUNTROWS( EXCEPT( _withB, _withA ) )
```

A soma dos tipos bate com o total. É técnica DAX genérica (conjuntos de `VALUES` com `EXCEPT`).

**Ressalva.** Usar só quando a classificação é **lançada**. "Herdar o melhor tipo" é uma
classificação derivada no BI: a regra pertence à origem (§1, item 9).

Registro: 2026-10 · testado no Desktop

### 6.19 Bridge muitos-para-muitos: soma maior que o total

**Regra.** Entidade mapeada em várias hierarquias por uma bridge conta em cada uma, e a soma das
categorias passa do total.

**Sintoma.** Soma das categorias maior que o total; `DISTINCTCOUNT` na fato deduplica só sem filtro
de hierarquia.

**Correção.** Trocar slicer travado por **filtro fixo dentro das medidas**, que precisa sobreviver a
`ALLEXCEPT` e a `KEEPFILTERS` das medidas de eixo. Numerador e denominador de bases diferentes podem
passar de 100%: registrar por escrito com o cliente.

Registro: 2026-08 · observado, sem reprodução

### 6.20 `CROSSFILTER` e `TREATAS` em vez de relação bidirecional

**Regra.** Quando a classificação é específica por entidade dentro de uma ponte M:N, relação
bidirecional filtra todas as entidades do grupo. Com dois caminhos até a mesma dimensão, resolver
com `TREATAS` ou `CROSSFILTER` em medida (tabelas auxiliares desconectadas), em vez de criar relação
física.

**Pergunta de leitura.** "E se o relacionamento fosse bidirecional?" se responde sem mexer no
modelo:

```dax
CALCULATE( [sales__sum], CROSSFILTER( fact_sales[customer_sk], dim_customer[customer_sk], BOTH ) )
```

O DAX compara texto **sem diferenciar maiúscula**: troca só de caixa não se testa por igualdade.
Para ver a grafia real antes de comparar: `EVALUATE SUMMARIZECOLUMNS( tabela[coluna] )`.

Registro: 2026-08 · testado no Desktop

### 6.21 Membro sentinela com ordem 9999

**Regra.** Técnica, caso a caso (não regra): o membro sentinela ("Sem classificação") recebe ordem
9999 para abrir no topo de um slicer em ordem decrescente.

**Atenção.** É escolha de exibição e exceção à regra "não inventar ordem de exibição"; registrar a
exceção na documentação do painel.

Registro: 2026-11 · observado, sem reprodução

---

## 7. Rename em massa e verificação de integridade

### 7.1 Rename de medida e de tabela

- **No Desktop**, renomear a medida pelo painel atualiza sozinho as referências DAX. Script de
  arquivo só quando muda a "família" do nome.
- **No disco**, o nome aparece em quatro papéis distintos: medida, coluna, coluna SQL/M e texto
  exibido. Mexer por texto sem separar os papéis quebra o que não devia. Partição não acompanha o
  rename da tabela (ver `skills/semantic-model/references/desktop.md`).
- A varredura cobre o `.Report` inteiro (todo `visual.json`, `page.json` e `.bookmark.json`),
  classificando cada string pelo **caminho JSON**: referência técnica × texto exibido. Um rename
  `volume` → `volume__sum` entrou em títulos de cartão e tooltips de cabeçalho. A varredura de
  fechamento cobre título, tooltip de cabeçalho, rótulo de campo, caixa de texto, nome de página e
  bookmark.
- **Tabela calculada** que referencia a medida antiga (`SUMMARIZE` com medida) quebra inteira: perde
  até a coluna de agrupamento, e o relacionamento com ela deixa de existir. Varrer tabelas e colunas
  calculadas junto com as medidas. A tabela calculada só materializa colunas depois de avaliada com
  dado; relacionamento para ela não se cria offline.

### 7.2 De-para pelo `lineageTag`

O `lineageTag` sobrevive ao rename. Ler o modelo antes e depois do disco e casar as medidas por ele
produz o mapa real (renomeadas, excluídas, criadas, mantidas), em vez de reconstituição de memória.
Preservar o `lineageTag`, nunca inventar.

### 7.3 Provar que "só o nome mudou"

Aplicar o mapa de rename à DAX **antiga**, só onde há referência de medida (nunca dentro de
`tabela[coluna]` nem de literal de texto), e comparar com a atual. O que sobrar de diferença é
mudança de lógica e se lista à parte. Ao remover DAX comentada, conferir o balanceamento de
parênteses em cada medida mexida.

### 7.4 Classificador automático de nome erra

**Sintoma.** Um script propôs `text` para medida com um `FORMAT` dentro e `pct` para medida com
`DIVIDE`.

**Causa.** Classificou pelo token presente na DAX, não pelo que a medida devolve.

**Correção.** Dividir o inventário em três baldes (aplicável sozinho, proposto pelo script,
ambíguo), aplicar só o primeiro e levar os outros dois à decisão humana, medida a medida. Nome errado
é pior que nome antigo: passa a mentir sobre o cálculo.

### 7.5 Verificações de integridade depois de rename ou exclusão

Tabela antes × depois, com:

- medida referenciada na DAX que não existe;
- medida ou coluna em projeção ativa de visual que não existe;
- referências penduradas em bookmark (comparar com a linha de base anterior ao branch: o relatório
  pode já ter pendências);
- toda medida em pasta de exibição.

Resíduos inertes a mapear (não quebram): seletor de formatação com `"metadata": "measure.<excluída>"`
e `queryRef` obsoleto.

### 7.6 Measure Killer: poda de medida sem uso

Ferramenta externa de terceiros (conferir licença e versão) que lista medidas, colunas e tabelas
sem uso a partir dos visuais. Uso:

1. Rodar antes do PR; depois comparar com o commit base para listar o que saiu.
2. **Bookmark conta como uso.** Medida ligada direto a visual ou a bookmark: trocar a referência nos
   dois antes de remover. As excluídas ficam penduradas em bookmark.
3. O Measure Killer só aponta medida **sem nenhum referenciador**. Duas medidas com o mesmo cálculo
   e usos próprios não aparecem. Ao consolidar "duplicatas", conferir se calculam **exatamente** a
   mesma coisa: nome parecido pode esconder regra de negócio diferente (denominadores diferentes),
   e a escolha de qual fica é do dono do relatório. Comparar fórmula e valor por DAX.
4. Varrer medidas auxiliares de eixo que herdam a fórmula errada.
5. Depois de religar visuais, a própria mudança cria órfãs: varrer de novo em todos os projetos
   afetados e confirmar "sem uso" em visual **e** como dependência de outra medida.
6. Limpar também páginas e visuais ocultos de teste e colunas de diagnóstico deixadas por outros.

**Trade-off de poda.** A prática de podar só no fim, com a ferramenta, e sem `Table.SelectColumns`
durante o desenvolvimento, é escolha de fluxo, não regra: a Microsoft recomenda carregar só as
colunas usadas o quanto antes. Cortar cedo reduz o modelo desde o início; podar no fim evita
refazer a consulta a cada coluna que o relatório passa a usar. Registrar qual dos dois o projeto
adota.
