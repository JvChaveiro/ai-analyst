# Convenções de modelagem (modelo semântico)

Referência das decisões de **modelagem** que se repetem em qualquer projeto Power BI: o que precisa
existir no modelo para que o relatório se comporte do jeito certo, independentemente de qual painel
é.

> **Por que separado.** O [`pbip-conventions.md`](pbip-conventions.md) trata do **relatório**
> (páginas, visuais, posição, interações) e o [`theme-conventions.md`](theme-conventions.md) trata do
> **tema**. As regras abaixo não são de nenhum dos dois: elas vivem no `.SemanticModel`, em TMDL, e
> o relatório só colhe o efeito.

Não cobre:
- Ordem de exibição de status quando a definição de negócio existir: aí é a origem que resolve.
- Estrutura de arquivos e visuais do relatório → `pbip-conventions.md`.
- Formatação → `theme-conventions.md`.
- Nomenclatura e escrita de medidas → [`dax-conventions.md`](dax-conventions.md).
- Consultas M e partições → [`power-query-conventions.md`](power-query-conventions.md).
- Como o Desktop aplica, regrava e guarda cache → `${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/desktop.md`.
- Como provar que uma mudança não alterou os números → `${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/validation-playbook.md`.

---

## 1. Ordem de exibição de dimensão: ordenar pelo dado

**`sortByColumn` é certo quando a ordem já existe**, e é comum:

- **Ordem cronológica do próprio dado:** período ordenado pelo ano ou pela data de início
  (`season_year`, `season_start`); mês e trimestre pelo número. É o que faz o slicer de período
  decrescente (`pbip-conventions.md` §18.A) mostrar os períodos mais recentes primeiro.
- **Ordem que vem pronta da origem:** coluna de ordem entregue pela fonte (ex.: `status_order`).
- **Chave ordenada pelo nome correspondente, um para um.**

Requisito da Microsoft: as duas colunas na mesma granularidade, e cada valor da coluna ordenada com
**um único** valor na coluna de ordem (senão: *"Cannot use this column for sorting"*). É o par do
slicer decrescente: o `sortByColumn` dá a chave, a `sortDefinition` do visual dá a direção.

Registro: 2026-10 · documentação Microsoft

### 1.A. Não inventar a ordem de exibição

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O que não se faz é **criar a ordem no BI**. A ordem correta de um status é **definição de negócio**,
e várias ainda não existem. Inventar uma coluna de ordem no Power Query para preencher a lacuna cria
padrão falso: o arquivo passa a afirmar uma ordem que ninguém validou, e ela se propaga para cada
cópia do painel. Enquanto a definição não existe: **deixar a ordem padrão** e registrar a lacuna.
Quando o negócio definir a sequência, o lugar dela é a **origem**, com o BI apenas consumindo (a
mesma régua de "regra de negócio na origem", §22).

Registro: 2026-08 · observado, sem reprodução

### 1.B. `isHidden` em coluna é recomendação, não proibição

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Ocultar a coluna de chave, a coluna de ordem e a coluna técnica é prática comum e **recomendada**:
mantém a lista de campos limpa e evita que alguém arraste uma chave para um visual. Não há motivo
técnico para proibir `isHidden` em coluna. O cuidado é outro: oculta, a coluna continua usada por
`sortByColumn`, relacionamento e medida, então ocultar não é apagar, e o `keepColumns` da consulta
precisa continuar trazendo a coluna.

Registro: 2026-11 · observado, sem reprodução

### 1.C. Colunas de apoio de field parameter são do Desktop

As duas colunas de apoio de um *field parameter* (`fields` e a de ordem) são geradas pelo próprio
Power BI Desktop quando o parâmetro é criado pela interface, e ele as reescreve a cada save. Não são
decisão de modelagem: ficam como o Desktop as deixa. Não editar à mão, nem para tirar, nem para pôr.
A forma TMDL completa está em §28.

Registro: 2026-08 · observado, sem reprodução

## 2. Categoria de dado nas colunas geográficas

Coluna que representa lugar recebe a **categoria de dado** correspondente. Sem ela o Power BI
geocodifica por adivinhação: o mesmo município vai para o país errado, ou o mapa simplesmente não
plota.

```tmdl
column customer_city
    dataType: string
    sourceColumn: customer_city
    dataCategory: City
```

| Conteúdo da coluna | `dataCategory` |
|---|---|
| Município | `City` |
| Estado / UF | `StateOrProvince` |
| País | `Country` |
| Latitude / Longitude | `Latitude` / `Longitude` |
| Endereço | `Address` |
| CEP | `PostalCode` |

Atenção à grafia: `County` é **condado**, não país. Coluna de país com `County` geocodifica errado.

- **Latitude/longitude também.** Sem a categoria, um par de coordenadas pode ser tratado como número
  a agregar.
- **Checável:** coluna cujo nome indica lugar (`city`, `state`, `uf`, `country`, `lat`, `lon`) sem
  `dataCategory` é desvio.

Registro: 2026-08 · observado, sem reprodução

## 3. RLS: ver `references/rls-embedded.md`

O contrato de RLS (nome da role, formato da identidade, expressão do filtro, como testar) pertence à
**aplicação que exibe o relatório**, não ao modelo em si. Ele está em
`${CLAUDE_PLUGIN_ROOT}/skills/semantic-model/references/rls-embedded.md`, com o nome da role como
parâmetro. O que vale para qualquer modelo com role:

- **Role e interruptor de RLS da aplicação andam juntos.** Modelo com role exige identidade no token;
  modelo sem role recusa identidade.
- **O arquivo da role acompanha o nome dela**, na mesma caixa (`roles/<nome>.tmdl`). Rename só de
  caixa no Windows não chega ao git; fazer em dois passos com `git mv`, passando por um nome
  temporário.
- **Checável:** `roles/*.tmdl` cujo nome difere (inclusive na caixa) do `role <nome>` da primeira
  linha é desvio.

Registro: 2026-10 · testado no Desktop

## 4. `summarizeBy: none` em chave e coluna de ordem

Coluna de chave e coluna de ordenação não se somam: `summarizeBy: none`. Com `sum`, o campo arrastado
para um visual vira total sem sentido. Modelos irmãos divergiram nisso em silêncio (um `none`, o outro
`sum` na mesma coluna): ao comparar ou clonar modelo, conferir. A anotação que faz a escolha "colar"
está em §18.

Registro: 2026-08 · observado, sem reprodução

## 5. Tabela só de medidas leva partição

Num projeto novo, a tabela que só hospeda medidas **tem partição**: é o padrão "Enter Data" do
Desktop, uma linha descartável e a coluna removida. Sem a partição (como em modelos antigos que não
têm), o projeto novo não abriu. O jeito seguro é criar a tabela e a primeira medida **pelo Desktop**
uma vez e copiar a partição que ele gravou:

```tmdl
partition measure = m
	mode: import
	source =
			let
			  Source = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [Column1 = _t]),
			    #"Removed Columns" = Table.RemoveColumns(Source,{"Column1"})
			in
			  #"Removed Columns"
```

A tabela também entra na `annotation PBI_QueryOrder`, como toda tabela com partição.

Registro: 2026-09 · observado, sem reprodução

## 6. `queryGroup` citado tem de estar declarado

Partição com `queryGroup: <nome>` exige o `queryGroup <nome>` declarado no `model.tmdl`. Sem ele o
Desktop não abre o projeto (*"QueryGroup ... refers to an object which cannot be found"*,
`DataModelLoadFailed`), e o `validate` não acusa. Ao copiar partição de outro modelo, conferir o
`queryGroup`, ou tirá-lo.

Registro: 2026-09 · observado, sem reprodução

## 7. Relacionamentos: um caminho ativo, e nada de bidirecional auto-detectado

- **Um caminho de filtro ativo entre duas tabelas.** Dimensão conformada tem no máximo um
  relacionamento ativo, no fato em que ela é o eixo natural. O segundo papel se resolve na medida
  com **`TREATAS`**, não com relacionamento inativo + `USERELATIONSHIP`, que só vale dentro de um
  cálculo e não filtra pelo slicer.
- **Caminho ambíguo, o Desktop desempata sozinho:** ele desativa um relacionamento sem avisar qual.
  Depois de cada refresh de modelo com relacionamento novo, `grep "isActive: false"` no
  `relationships.tmdl`: se aparecer sem ter sido decidido, é ele desempatando. As três formas em que
  o ambíguo aparece estão em §8, e o save que reativa o que foi desativado de propósito em §9.
- **Bidirecional que o Desktop auto-detectou** (nome `AutoDetected_*`) poda as opções do slicer da
  dimensão: com o filtro de categoria, a lista de marcas caiu de 73 para 16 opções, e numa categoria
  sem fato ficou vazia. Relacionamento é `single` salvo decisão registrada.
- **O bidirecional não muda os gráficos**, só a lista do slicer (o `SUMMARIZECOLUMNS` já omite linha
  com medida em branco). Se a poda for desejada com relacionamento `single`, a alternativa é o filtro
  de nível de visual no slicer (medida não vazia).
- **Para perguntar "e se fosse bidirecional?" sem mexer no modelo:**
  `CALCULATE(<medida>, CROSSFILTER(fato[col], dim[col], BOTH))`.

Registro: 2026-10 · documentação Microsoft (caminho ativo único, `USERELATIONSHIP` só em cálculo);
poda do slicer observada, sem reprodução

---

## 8. Caminho ambíguo de relacionamento: três formas e a correção de cada

**Sintoma:** ao abrir, o Desktop acusa "caminhos ambíguos entre A e B", uma dupla de cada vez
(corrigir um revela o próximo). O `validate` não detecta; só o Desktop.

| Forma | Causa | Correção |
|---|---|---|
| (a) | Duas fatos, cada uma **bidirecional** com sua própria versão de uma dimensão (antiga × nova): toda dimensão compartilhada vira caminho ambíguo | Pôr a fato nova → dimensão em direção única. Corrigir a causa raiz, não remendar cada dupla |
| (b) | Vários satélites bidirecionais com um hub, alcançando a mesma dimensão | hub → satélite em direção única (o filtro de 1 para N já é o padrão) |
| (c) | Dois caminhos **no mesmo sentido** via outra fato (direto + indireto por uma fato intermediária) | São ambíguos **mesmo todos em direção única**: desativar um e usar `USERELATIONSHIP` nas medidas que precisam dele |

Registro: 2026-09 · testado no Desktop

## 9. O save do Desktop reativa relacionamento desativado de propósito

**Sintoma:** depois de salvar pelo Desktop, uma coluna de chave ficou com **dois relacionamentos
ativos** para dimensões diferentes: um que tinha sido desativado de propósito voltou ativo.

**Correção:** após todo save do Desktop num modelo com relacionamentos sensíveis, revisar o diff do
`relationships.tmdl` nos **dois** sentidos: `isActive: false` que surgiu (o Desktop desempatando, §7)
**e** `isActive: false` que sumiu.

Registro: 2026-09 · testado no Desktop

## 10. Dimensão sem caminho até a fato: o filtro não tem efeito

**Sintomas, sem erro:**
- medida com `CALCULATE(..., dim[status] = "X")` devolve número plausível (todos os registros
  satisfazem o filtro por coincidência);
- o gráfico devolve o mesmo total para toda categoria;
- o filtro literal não restringe nada;
- rosca ou coluna "Tipo" sai toda "(Em branco)".

**Causa:** a coluna do eixo ou do filtro vem de tabela **sem relacionamento ativo até a fato que a
medida lê**: tabela calculada que nunca ganhou relacionamento, relacionamento desativado numa
migração, dimensão ligada a outra fato de grão diferente, ou fato que não tem a chave da dimensão.

**Teste do valor inexistente:** filtrar por um valor que **não existe**. Com relacionamento o
resultado é BLANK; sem ele, volta o mesmo total. Outra prova: tabela simples chave × medida para ver
se a medida varia.

**Correção:** criar o relacionamento ou trocar para a dimensão que a fato de fato tem. **Corolário:**
fato sem a chave da hierarquia ou da segurança não filtra pela hierarquia e não aceita RLS; pedir a
chave à origem.

**Variante, a fato sem a dimensão de período.** Fato cuja chave de período vem nula: **com**
relacionamento, selecionar qualquer período zera as medidas dela; **sem** relacionamento, ela fica
agnóstica e mostra o histórico inteiro em qualquer seleção. Num mesmo visual isso mistura leitura
filtrada e leitura total: escolher conscientemente e registrar. A correção real é a origem expor a
coluna (uma coluna no `keepColumns` e um relacionamento). Relacionamento M:N por chave natural deve
virar 1:N quando a chave passa a ser única.

Registro: 2026-09 · testado no Desktop

## 11. Dimensão solta que precisa obedecer a outro slicer: snowflake N:1

**Sintoma:** o slicer de uma dimensão (ex.: estádio) não reage ao slicer de outra (ex.: categoria),
porque ela não tem relacionamento nenhum: nenhuma fato tem a chave dela.

**Correção:** trazer para ela, no M, a chave da dimensão-pai (oculta), buscada na dimensão-pai pela
chave natural, e relacionar **N:1** com a dimensão-pai. O slicer passa a cascatear.

**Limite que continua:** ela não filtra visual nenhum (não há a chave nas fatos) e, sem pai
selecionado, lista tudo. Um defeito desses vindo do template se repete em todo clone.

Registro: 2026-11 · observado, sem reprodução

## 12. Estrela com tabela-cabeçalho (hub) para fatos-filhos

Quando vários fatos-filhos (avaliação, colheita, plantio, aplicação) repetem as chaves das
dimensões do registro-pai:

- ligar as dimensões **só** ao cabeçalho (grão = 1 registro);
- ligar os filhos ao cabeçalho pela chave natural (N:1);
- **descartar na carga** as chaves substitutas que os filhos repetem (`keepColumns` no fim da
  consulta para não trazê-las). Mantê-las cria caminhos ambíguos: a dimensão alcançaria o filho direto
  e via cabeçalho, e o Desktop desativa um sem avisar qual;
- **pré-requisito, verificado antes de tudo:** a chave é única no cabeçalho. Se não for, parar para
  decisão humana.

**Bidirecional só onde precisa, e justificado um a um.** Direção única por padrão. `BothDirections`
apenas no relacionamento fato-filho ↔ cabeçalho quando uma dimensão pendurada no filho (slicer de
item, eixo de produto) precisa filtrar o resto. Filho sem nada pendurado fica em direção única.
Registrar uma tabela "relacionamento / direção / por quê".

**Quando uma dimensão precisa filtrar duas fatos-filhas e o cabeçalho não tem a chave dela,** dois
relacionamentos seriam dois caminhos: um ativo + `TREATAS` na medida da outra. Evolução possível:
subir a chave para uma tabela-ponte no grão certo elimina o `TREATAS` (filtro por relacionamento,
medida simples). Alternativa pesada: chave sintética concatenada + tabelas-ponte + `TREATAS`; funciona,
mas custa duas tabelas, uma chave e DAX mais complexo.

**Ponte M:N super-inclui.** Classificação específica por entidade dentro de uma ponte M:N (município
× distrito), com relação bidirecional, filtra todas as entidades do grupo. Com dois caminhos até a
mesma dimensão, resolver com `TREATAS`/`CROSSFILTER` em medidas (tabelas auxiliares desconectadas), em
vez de relação física nova. Entidade mapeada em várias hierarquias pela ponte conta em cada uma: soma
das categorias > total, e `DISTINCTCOUNT` no fato deduplica só sem filtro de hierarquia.

Registro: 2026-09 · observado, sem reprodução

## 13. Comparação lado a lado: tabela de pares e dimensões role-playing

**Sintoma:** em painel "tratamento × testemunha", ao filtrar um produto o lado da testemunha quase
sumia (e o mesmo defeito afetava outro gráfico que ninguém tinha apontado).

**Causa:** o filtro de produto chegava à fato pelo caminho da aplicação (dimensão → fato de aplicação
→ bridge), recortando **tratamentos**, não **unidades experimentais**; a testemunha só aparecia se
tivesse aplicado o mesmo produto.

**Correção:** tabela "head" com uma linha por unidade × par de produtos, ligada ao hub, e duas
dimensões alias da mesma dimensão de produto (lado A e lado B), cada uma com seu slicer: o filtro
passa a selecionar unidades. O mesmo recurso de alias serve para papéis distintos da mesma dimensão
(ex.: gerente × assistente). Diagnosticar por DAX (contagem por lado, com e sem o filtro) antes de
mexer no visual.

Registro: 2026-10 · testado no Desktop

## 14. Dimensão versionada × chave não versionada (SCD2)

**Sintoma:** linhas somem do painel depois que a entidade ganha versão nova.

**Causa:** a dimensão versionada dá chave substituta nova a cada versão, mas a bridge de
classificação não migra; com as fatos entrando por `JoinKind.Inner` contra a bridge, a linha cai.

**Correção na origem:** fatos e bridges na chave **não versionada** (uma linha por entidade; conferir
`COUNT DISTINCT nk = COUNT DISTINCT sk`). Misturar fato com chave não versionada e dimensão versionada
dá número pouco confiável. O contorno ruim é criar views "válidas" que remapeiam ids.

Registro: 2026-08 · observado, sem reprodução

## 15. Chave suja ou nula: substituto único por linha

**Sintoma:** a contagem distinta de documentos é muito menor que a esperada, ou um relacionamento
quebra a unicidade do lado 1.

**Causa:** milhares de registros com documento inválido ("0000" e afins) colapsam em poucos valores,
ou a chave alternativa vem nula em parte da dimensão.

**Correção:** coluna saneada em que inválido ou nulo vira **substituto único por linha**
(`<ENTIDADE>#<chave>`, `sem_<chave>_<n>`), para cada registro contar como um e o lado 1 continuar
único. Conferir por DAX que a chave é única e quantos substitutos existem. Dado inválido que não se
corrige fica como veio (ver §23).

Registro: 2026-10 · observado, sem reprodução

## 16. Nomes repetidos numa dimensão (entidades diferentes, mesmo nome)

**Sintoma:** cartão agrupado pelo nome mostra `--` nos atributos (`SELECTEDVALUE` devolve branco)
porque duas entidades com o mesmo nome caem no mesmo grupo; o slicer pelo nome seleciona as duas.

**Correção adotada:** agrupar pela **chave substituta**, trazer o nome por medida
`SELECTEDVALUE(dim[nome])` como primeira linha e usar `sortByColumn` da chave pelo nome (válido
porque cada chave tem um nome) para manter a ordem alfabética. Em tabela exportável, coluna de id
oculta por largura (o Desktop impõe largura mínima) para desempatar na extração. Preferir a chave
substituta à natural na extração: não expõe o id do sistema de origem. Alternativas: nome
desambiguado no Power Query, `CONCATENATEX`/`MAX` (assume fusão) ou pedir saneamento na origem.

Registro: 2026-08 · observado, sem reprodução

## 17. `sortByColumn` quebra o refresh quando a dimensão tem linhas inativas

O requisito de §1 ("cada valor ordenado com um único valor de ordem") pode ser violado por **linhas
inativas** da dimensão com a mesma descrição e ano diferente. O refresh falha. Filtrar a dimensão só
nas linhas ativas resolve.

Registro: 2026-11 · observado, sem reprodução

## 18. `SummarizationSetBy`: o que cola e o que é procedência

Junto com `summarizeBy: none` (§4), a anotação `SummarizationSetBy = User` é o que faz a escolha
"colar": sem ela o Desktop pode redecidir. `SummarizationSetBy` divergente com o mesmo `summarizeBy`
é só procedência, sem efeito: não vale mexer.

**`Sum` automático em coluna numérica de código.** Tabela de exportação (uma linha por registro) com
`Sum` sobre código, sequência e flags numéricas: é o default do Power BI ao soltar coluna numérica
em tabela. Correção: remover a agregação do visual (listar), não convertê-la em contagem. Distinguir
de `queryRef` obsoleto que só *parece* agregação (o nó `field` já é `Column`). Prevenção:
`summarizeBy: none` em colunas de código no modelo.

Registro: 2026-10 · observado, sem reprodução

## 19. Tabela calculada que referencia medida apagada ou renomeada

Ao renomear ou apagar medidas, a varredura costuma cobrir só medidas. A tabela calculada
(`SUMMARIZE` com medida) que referenciava a medida antiga **quebra inteira**: perde até a coluna de
agrupamento, e o relacionamento com ela deixa de existir. Correção: varrer tabelas e colunas
calculadas junto.

**Agravante:** tabela calculada só materializa colunas depois de avaliada com dado; relacionamento
para ela não pode ser criado offline (sem refresh).

Registro: 2026-09 · observado, sem reprodução

## 20. Chave técnica × identificador de exibição: os regimes TROCA e DE/PARA

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Quando a origem expõe um código numérico (a chave) e um identificador textual 1:1 para o usuário
achar o registro no sistema: **medidas, relacionamentos e Power Query ficam sempre no código**; chave
de junção nunca vira texto. A exibição é decidida **por relatório**:

| Regime | Quando | O que muda |
|---|---|---|
| **TROCA** | O código só aparece em tabela | Sai o código, entra o identificador (contar distintos e ordenar funcionam igual) |
| **DE/PARA** | O código aparece em gráfico ou cartão | O gráfico fica (identificador textual não cabe em eixo de categoria) e o identificador entra nas tabelas do mesmo relatório, **imediatamente ao lado** do código |

- O rótulo descreve o que a coluna mostra: o código mantém o rótulo dele e a coluna nova é
  "Identificador".
- Relatório de demonstração com dado mascarado mantém o código (o identificador tornaria o registro
  rastreável).
- **Riscos:** confundir "inserir" com "trocar" apaga o código (conferir resíduo por tarefa); fonte
  sem a coluna em um ramo deixa linhas sem nenhum dos dois (voltar aquela tabela a DE/PARA e corrigir
  na origem).
- Prova: contagem distinta dos dois tem de bater (ver `validation-playbook.md` §8).

Registro: 2026-10 · observado, sem reprodução

## 21. Nome da tabela no modelo acompanha a tabela consumida

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Em relatório ainda não publicado, ao trocar a origem a tabela do modelo muda de nome junto, e colunas
que passam direto mantêm o nome da origem, para não maquiar a origem. Atualizar relacionamentos,
`model.tmdl`, schema linguístico (`cultures/*.tmdl`), `diagramLayout.json` e visuais; preservar o
`lineageTag`. Remover coluna toca três lugares: a definição, o `keepColumns` do M e o schema
linguístico. Em relatório **já publicado**, o rename tem custo (campos, bookmarks, documentação):
decidir caso a caso.

Registro: 2026-11 · observado, sem reprodução

## 22. Regra de negócio na origem

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**A regra mora na camada mais a montante que o cliente controla** (DW, view, dataflow, planilha
mestre). Mudança de **definição** de entidade (classificação de cliente, segmento) que vale para todos
os painéis se implementa lá; o modelo semântico só consome. Replicar a regra em N modelos faz o BI
divergir do sistema.

- **O BI prova rápido, e entrega uma especificação validada.** Fazer no BI é legítimo para provar com
  dado real: o resultado é uma tabela-verdade validada com o cliente + números esperados, nomeada como
  protótipo e fora de produção.
- **Sinais de que é regra de origem:** muda a definição, vale para todos os painéis, o cliente a
  descreve em termos de processo e não de tela.
- **Posição de implementação:** o BI não cria, deriva nem infere classificação; consome a lançada. O
  comportamento diferente por nível de filtro deve emergir do grão do dado, **sem DAX que muda a regra
  conforme o filtro aplicado**. Dado "errado" num recorte é problema de lançamento na origem.
- **Pacote de entrega** quando o BI prova uma regra que vai para o sistema: tabela-verdade, SQL de
  referência com o porquê de cada decisão (inclusive becos sem saída), números esperados, página de
  validação como roteiro.
- **Pendência para a origem:** quando a fato não sustenta o pedido (grão por ponto, chave para o
  cabeçalho), provar com números, listar o que falta item a item (tabela "lacuna × hoje × sugestão")
  e pausar. O painel mostra a aproximação possível, com a limitação dita.
- **Cliente sem camada de dados:** quando a regra ficar no BI, registrar em `clients/<nome>/NOTES.md`
  e entregar a especificação.

Registro: 2026-10 · observado, sem reprodução

## 23. Dado de origem com defeito: exibir como lançado e explicar

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Ao achar defeito na origem (lançamento duplicado por salvamento duplo, rotina regravando, valor
provisório + laudo como linha nova, unidade trocada), o BI **não conserta** com média ou
agrupamento. **Política padrão de entrega:** exibir o dado como lançado, explicar o comportamento num
help tooltip do visual e enviar ao dono do dado um levantamento com identificadores reproduzíveis. A
entrega não espera a correção na origem. É a mesma régua de §22. Combinar com o cliente o que o BI
corrige e o que só sinaliza.

Registro: 2026-10 · observado, sem reprodução

## 24. Auto date/time ligado é detectável no TMDL

Tabelas `LocalDateTable_*` e `DateTableTemplate_*` (e as anotações `__PBI_TemplateDateTable`,
`showAsVariationsOnly`, `isPrivate`) indicam que o **auto date/time** está ligado no modelo. A
recomendação comum é desligá-lo e usar uma dimensão de data própria, com o ano inicial como parâmetro
por cliente (§25). O auditor de modelo (`audit_model.py`) reporta isso como informativo.

Registro: 2026-11 · observado, sem reprodução

## 25. Modelo replicável: sem constante de cliente

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Quando o relatório é replicado para vários clientes (produto replicável, ver a skill
`pbip-lifecycle`), o modelo não carrega regra de um cliente:

- **O único filtro de cliente é o parâmetro** (`tenant_id`). Valor fixo no M ao portar de um protótipo
  vira o parâmetro. **Prova por grep:** listar as formas de `Table.SelectRows` do modelo
  (`grep -rhoE "Table.SelectRows\([^)]*\)" | sort | uniq -c`); só entram as formas permitidas. Uma
  terceira forma é regra de cliente vazada. Filtro de **higiene de dado** (`sequência > 0`) não é
  regra de cliente.
- **Cada tabela entra por navegação padrão + filtro por parâmetro**, sem `Value.NativeQuery`.
  Motivo: copiar um modelo com SQL nativo e regra do cliente cravada arrasta customização paga para
  dentro do produto.
- **Vocabulário do cliente nunca entra como constante em DAX.** Os valores de certas dimensões (o
  nome da empresa e dos concorrentes num "tipo de campo") são vocabulário de cada cliente. A dimensão
  entra só como eixo, série ou slicer; `CALCULATE(..., dim[col] = "<NomeDoCliente>")` crava o cliente
  no produto. **Checável** por grep de literais nas medidas. "Empresa × concorrente" se resolve com
  uma dimensão de tipo (eixo, série ou slicer) e uma medida no Y, não com pares de colunas.
- **A coluna de ordem só ordena.** Não se inventa que "ordem 1 = nós".
- **`dataPoint.scopeId` sobre valores do vocabulário do cliente** é constante de cliente (a cor vem de
  `dataColors`); sobre um enum da fonte é legítimo.
- **Calendário: o ano inicial é parâmetro por cliente.** Cada cliente tem histórico desde um ano;
  uniformizar esconderia histórico.
- **Régua de levantamento:** coluna ausente num `keepColumns` não é coluna ausente na origem.

Registro: 2026-09 · observado, sem reprodução

## 26. Tabela sem consumidor não entra no modelo

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Cruzar a família de tabelas da origem com os visuais pedidos. A tabela que nenhum visual consome
fica de fora, com o motivo registrado, e entra quando algum visual pedir. Modelo enxuto refresca
mais rápido e tem menos o que manter.

Registro: 2026-09 · observado, sem reprodução

## 27. Tipos de coluna: conferir o `dataType` materializado

- **Relacionamento exige o mesmo tipo nos dois lados.** A primeira saída (coluna calculada oculta com
  `VALUE(chave_texto)`) funciona; a melhor é converter o tipo **no M** da tabela nova.
- **Coluna presumida inteira que é `boolean` ou `double`** só a carga revela; o DAX que comparava
  `= 1` / `= 0` passa a `= TRUE` / `= FALSE`. Conferir o `dataType` gravado no TMDL depois da primeira
  carga, **antes** de escrever medidas.
- **Tabela nova sem lista de colunas:** ao escrever tabelas em TMDL copiando um modelo irmão sem o
  passo `keepColumns`, não declarar `column` à mão (seria adivinhar o schema da fonte). Escrever só a
  partição; o humano dá *Refresh* no Desktop e as colunas materializam (e o Desktop auto-detecta
  relacionamentos: revisar, §7). Antes de escrever medida, conferir o nome da coluna no TMDL
  materializado, não presumir do modelo irmão.
- **Chave comparada como texto no SQL** (`CAST(x AS CHAR) = ...`) deixa de casar se a origem passar a
  mandar número e chegar `123.0`.

Registro: 2026-09 · observado, sem reprodução

## 28. Forma TMDL: coluna nova, coluna calculada, field parameter

- **Coluna nova:** bloco indentado com TAB: `column <c>` / `dataType` / `lineageTag: <GUID novo>`
  (um por coluna, ex.: `python -c "import uuid; print(uuid.uuid4())"`) / `summarizeBy: none` /
  `sourceColumn` / `annotation SummarizationSetBy = Automatic`. A coluna tem de **entrar na consulta**
  (`keepColumns` ou o `SELECT` nativo, com escapes `#(lf)` / `#(tab)`). Tabela montada por
  `Table.Combine` de expressões compartilhadas precisa da coluna em **cada ponto** do caminho.
  **SQL nativo quebra em silêncio:** o `validate` não executa a query; só o refresh no Desktop pega.
  Se a coluna não chegar, conferir os pontos em ordem antes de suspeitar da fonte.
- **Coluna calculada não leva cerca de crase.** Sintoma: o `reload` retorna sucesso e a coluna nova
  não aparece. A forma certa é a expressão indentada logo após o `=`. Conferir a forma canônica
  exportando um objeto existente (leitura) antes de escrever à mão; aplicar pelo botão de mudanças
  externas ou reabrindo.
- **Field parameter:** tabela calculada com coluna visível (rótulo), coluna oculta com
  `extendedProperty ParameterMetadata = {"version":3,"kind":2}` e coluna de ordem oculta; a visível
  com `groupByColumn: <oculta>` e `sortByColumn: <ordem>`; partição `calculated` com tuplas
  `("Rótulo", NAMEOF('tabela'[coluna]), 0)`. Criar pela interface do Desktop e copiar a forma que ele
  gravou é mais seguro do que escrever à mão. Os mecanismos do lado do relatório (`fieldParameters`,
  toggle de medidas com `active`) estão em `pbip-conventions.md`.
- **Preservar o `lineageTag` existente;** nunca inventar `lineageTag` para objeto que já existe.
- **Varrer caractere de controle** no arquivo gerado por script (ver a skill `semantic-model`, passo
  4).

Registro: 2026-08 · observado, sem reprodução

## 29. Mudar uma coluna usada em muitos modelos: inventário por camada

Antes de renomear ou mudar a semântica de uma coluna usada em muitos modelos, varrer **todas** as
camadas:

| Camada | O que procurar |
|---|---|
| A. TMDL | coluna declarada (tipo, `summarizeBy`) |
| B. Power Query | filtros `Table.SelectRows`, `keepColumns`, nomes de passo |
| C. SQL nativo no M | a camada mais escondida: predicados com alias, nomes legados de tabela, booleano × inteiro |
| D. DAX | medidas, RLS, relacionamentos, colunas calculadas |
| E. `cultures/*.tmdl` | chaves `entidade.coluna`, muitas órfãs |
| F. PBIR | filtros de visual, inclusive ocultos ou travados |

Resultado: tabela de esforço por bloco (mecânico × exige ler cada SELECT).

**Riscos ao trocar uma flag de coluna (rename + mudança de tipo ou semântica):**
1. a decisão semântica é maior que o rename: se `active = 1` agrega dois estados na origem e o novo
   predicado aceita um só, os números mudam; decidir o predicado por uso (`IN (...)`), não
   globalmente;
2. int → texto exige mudar junto `dataType`, `summarizeBy` (coluna int com `sum` soma lixo) e
   `formatString`;
3. passo M com o mesmo nome da coluna: renomear o passo quebra os passos seguintes que o referenciam;
4. convenções coexistentes (`= 1`, `= true`, `= 'x'`) e assimetria entre tabelas que mudam e não
   mudam;
5. colisão de vocabulário com coluna de mesmo nome e outro significado;
6. cópias (homologação, demonstração): decidir se entram no lote.

Registro: 2026-10 · observado, sem reprodução

## 30. Status resolvido na origem entra como dimensão

Um status de resultado (vitória/derrota/empate/sem resultado) que a origem já entrega resolvido entra
como **chave numa tabela ligada a uma dimensão pequena** (carga inline, ordenada por `sortByColumn`
pela própria chave), não como um trio de medidas. Com a dimensão no eixo, clicar numa fatia filtra os
outros visuais; **medida não cross-filtra**. Trocar a tabela de origem da chave é operação normal; a
decisão (vem resolvido, entra como dimensão) continua.

Registro: 2026-08 · observado, sem reprodução

## 31. Cartão de "última atualização" a partir da metadata de carga

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Tabela de suporte lida da tabela de controle de carga do cliente, **sem relacionamento** e **sem
filtro de cliente** (é metadado de carga, não de cliente); uma medida devolve o texto já formatado a
partir da linha marcada como confirmada, com o sufixo do fuso do servidor. Exige que o cliente tenha
essa tabela de controle. O posicionamento do cartão no template está na skill `pbip-lifecycle`.

Registro: 2026-08 · observado, sem reprodução

## 32. Demolição por último

Remover tabela ou medida só depois das provas e com **zero consumidor conferido** (em `visual.json`,
em outras medidas e em filtros). Cada remoção de tabela toca `model.tmdl` (`ref table`,
`PBI_QueryOrder`), `relationships.tmdl`, `cultures/*.tmdl`, `diagramLayout.json` e o `.tmdl` da
própria tabela. Ligação linguística órfã em `cultures` é tolerada: o Desktop poda no save (não
editar à mão, `skills/semantic-model/references/desktop.md`). Enxugar colunas fica para quando o
modelo estabilizar. Quem lê o repositório descobre consumidores com `pbi-forge:table-usage`.

Registro: 2026-08 · observado, sem reprodução
