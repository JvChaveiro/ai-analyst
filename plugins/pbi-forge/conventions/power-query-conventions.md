# Convenções de Power Query (consultas M)

Referência das decisões sobre a **origem e a transformação** dos dados de um projeto PBIP. No PBIP
a consulta de cada tabela vive na partição do `.tmdl` da tabela (`partition ... = m` → `source =`);
consultas e parâmetros compartilhados ficam em `definition/expressions.tmdl`.

Não cobre:
- Tabelas, colunas, relacionamentos e medidas → `modeling-conventions.md`.
- Regra de negócio do cliente — ver §5.C: a consulta serve para provar rápido, não para virar a
  implementação definitiva.

Diagnóstico de carga lenta ou travada: `skills/power-query/references/load-diagnosis.md`.

Nos exemplos: `tenant_id` é o parâmetro de cliente/ambiente; `dim_customer`, `fact_sales` e
`period_sk` são tabelas e colunas neutras.

---

## 1. Edição: nos arquivos, não pelo MCP

A consulta se muda **editando o `.tmdl`** (partição ou `expressions.tmdl`), com o Desktop fechado ou
salvo. O MCP de modelagem é só para leitura. O humano aplica a mudança pelo botão de mudanças
externas do Desktop e dá *Refresh now* nas tabelas afetadas; o Claude confere por DAX de leitura.
A indentação do `.tmdl` é por **tabulação**.

Registro: 2026-10 · observado, sem reprodução

## 2. Conexão com o banco: as opções que funcionam

### 2.A `MySQL.Database`: copiar a conexão de uma tabela que já carrega

A chamada usa `[ReturnSingleDatabase=true]`. **Tabela nova copia a string de conexão de uma tabela
que já funciona no mesmo modelo**, em vez de montar opções do zero.

Sobre `CreateNavigationProperties`: houve um relato de que
`[CreateNavigationProperties=false, ReturnSingleDatabase=true]` travou o Desktop ao abrir o projeto
(e o `validate` não acusou nada). **Não foi reproduzido** — modelos de produção com centenas de
chamadas com essa opção abrem normalmente. Tratar como "observado, sem reprodução — conferir": não é
proibição, mas, se o Desktop travar ao abrir depois de mexer na conexão, é um suspeito barato de
testar.

Registro: 2026-07 · observado, sem reprodução

### 2.B Conector MySQL do Desktop depende do MySQL Connector/NET

O conector "Banco de dados MySQL" do Desktop exige o **MySQL Connector/NET** instalado na máquina
(`.msi` do site oficial do MySQL). A versão 26.10.0 foi validada em máquina nova (2026-11); uma
versão antiga, fixada no passado por compatibilidade, deixou de ser obrigatória. Reiniciar o Desktop
depois de instalar.

Registro: 2026-11 · testado no Desktop

## 3. Joins em M

### 3.A Não juntar com outra consulta do modelo

Join em M entre consultas diferentes do mesmo modelo quebrou o refresh com `DataSource.Error`. O
campo de que a tabela precisa vem **pronto do SQL** da própria consulta, e o M junta só consigo
mesmo.

Registro: 2026-07 · observado, sem reprodução

### 3.B "Existe correspondência na outra tabela?" em volume: `Table.Join` plano

Para volume grande (centenas de milhares de linhas), usar `Table.Join` plano sobre uma chave
(concatenada, se preciso), com os dois lados em `Table.Buffer` e o lado direito em `Table.Distinct`,
para não multiplicar linhas. **Nunca** `Table.NestedJoin` + `Table.IsEmpty` por linha: cria uma
tabela aninhada por linha e não termina (47 min de CPU sem terminar, com 122 mil linhas).

Registro: 2026-07 · observado, sem reprodução

### 3.C Em M, `null` casa com `null`

`JoinKind.Inner` (e os demais) junta linha com chave nula com linha com chave nula do outro lado,
porque em M `null = null` é `true` — o contrário do SQL. "Linha com chave nula não entra no join" só
vale se o **outro lado** não tiver nulo: conferir antes de afirmar.

Registro: 2026-10 · documentação Microsoft (especificação da linguagem M, operadores: "o valor
`null` só é igual a ele mesmo")

## 4. Lista de valores que cresce vem de consulta, não do código

Valor que ganha itens com o tempo — período ou temporada é o caso típico — não se escreve como lista
fixa no M (`List.Contains({74, 341, 441}, [period_sk])`). Cada período novo exigiria editar o modelo
em todos os lugares em que a lista aparece, e o período não cadastrado some do painel sem erro. A
lista vem de uma **consulta** à dimensão na origem (com o filtro de cliente/ambiente),
referenciada pelas consultas de fato: `List.Contains(period_sk, [period_sk])`.

Registro: 2026-09 · observado, sem reprodução

## 5. Navegação × SQL nativo: critério

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### 5.A Critério

**M é o padrão quando o filtro cabe em M**: navegação (`Source{[Schema=…,Item=…]}[Data]`) +
`Table.SelectRows` / `Table.ReplaceValue`. Dois motivos:

- a consulta continua editável pela interface do Power Query, por quem não escreve SQL;
- o filtro **dobra** (*folding*) para o banco e não pede aprovação de consulta nativa (§10.A).

**SQL nativo** quando:
- o cliente tem DBA que mantém a consulta, ou o time dele lê SQL e prefere assim;
- a navegação falha para a tabela (§10.B);
- há ganho real de desempenho que o M não alcança (ex.: colunas auxiliares prontas para destravar o
  otimizador — §10.C).

O critério de fundo é **quem vai manter a consulta**. Registrar a escolha, e o motivo, nas notas do
cliente.

Ao converter SQL nativo em M, provar que a conversão é neutra:
1. o M entrega **as mesmas colunas** que o TMDL declara (a menos = coluna quebrada; a mais = ruído);
2. tabela de equivalência regra SQL → passo M;
3. `ROW(...)` em DAX com 4–5 métricas (linhas, linhas com documento, contagem de um rótulo, volume,
   clientes) antes e depois do refresh — **todas idênticas**, senão reverter (`git checkout`) e
   reportar qual divergiu;
4. amostra visual de valores formatados.

Registro: 2026-08 · observado, sem reprodução

### 5.B Modelo-pai (template): sem constante de cliente e sem SQL nativo

Em arquivo-pai que será clonado para vários clientes, cada tabela entra por navegação padrão +
`Table.SelectRows(…, each [tenant_id] = tenant_id)`, sem `Value.NativeQuery` nem `Query="SELECT…"`.
O único filtro é o parâmetro. Prova de ausência: `grep -rn 'Query="SELECT\|Value.NativeQuery'`
vazio. Motivo: o modelo de cliente mais completo costuma ser SQL nativo com regra do cliente cravada
(lista de territórios, período mínimo); copiar arrasta customização paga para dentro de um produto
vendido a terceiros. "Nunca SQL nativo" é escolha desse contexto, não regra geral (§5.A).

Registro: 2026-08 · observado, sem reprodução

### 5.C Regra de negócio: na camada mais a montante que o cliente controla

A regra mora na camada mais a montante que o cliente controla (DW, view, dataflow, planilha mestre).
A consulta M serve para provar a regra rápido; quando ela ficar no BI, registrar nas notas do
cliente e entregar a especificação validada.

Registro: 2026-10 · observado, sem reprodução

## 6. Partição e esquema de colunas

### 6.A Partição M padrão em TMDL

```
partition <tabela> = m
	mode: import
	queryGroup: Fact
	source =
		let
			Source = <conector>(...),
			nav = Source{[Schema="<schema>", Item="<tabela>"]}[Data],
			tenant = Table.SelectRows(nav, each [tenant_id] = tenant_id),
			keepColumns = Table.SelectColumns(tenant, {"..."})
		in
			keepColumns

	annotation PBI_NavigationStepName = Navigation
	annotation PBI_ResultType = Table
```

Declarar no TMDL só as colunas do `keepColumns`. Registrar o `ref table` e o nome da consulta no
`PBI_QueryOrder` do `model.tmdl`; consulta de suporte órfã sai também do `PBI_QueryOrder`.
`queryGroup` citado tem de estar declarado.

Registro: 2026-08 · observado, sem reprodução

### 6.B Coluna nova atravessa toda a cadeia

Sintoma: a coluna nova não aparece na tabela. Causa: ela precisa entrar em **todos** os pontos da
cadeia — SQL de origem → expressões compartilhadas → `keepColumns` / `Table.SelectColumns` da tabela
(numa tabela montada por `Table.Combine` de expressões compartilhadas, **cada** ramo). Correção:
conferir cada ponto, em ordem, antes de suspeitar do banco.

Declaração no TMDL (com TAB): `column <c>` / `dataType` / `lineageTag: <GUID novo>` (um por coluna)
/ `summarizeBy: none` / `sourceColumn` / `annotation SummarizationSetBy = Automatic`.

Antes de pôr a coluna na **chave** de um `Table.Group`, provar que ela é 1:1 com a chave original
(senão o grupo se divide). O próprio visual pode denunciar o `null` silencioso (coluna de origem
preenchida com identificador vazio).

Registro: 2026-10 · observado, sem reprodução

### 6.C `Table.Combine` com ramo sem a coluna produz nulos silenciosos

Sintoma: parte das linhas sem a coluna nova. Causa: a tabela é `Table.Combine` de dois ramos e um
deles lê uma origem que não tem a coluna; o Combine preenche com `null`, sem erro. Correção: conferir
cada ramo de um Combine antes de trocar ou remover coluna; manter o campo antigo ao lado até a origem
ser corrigida.

Registro: 2026-10 · observado, sem reprodução

### 6.D `keepColumns` não é o esquema da origem — nos dois sentidos

1. Coluna **inventada** (nome inferido de outro modelo ou de padrão de nomes) dentro de
   `Table.SelectColumns` falha a consulta inteira no refresh: a tabela vem vazia, medidas em cascata
   ficam em branco, ícones de formatação condicional somem, e a investigação vai para o DAX errado.
   Correção: conferir o nome contra o SQL real da origem (ou a consulta de outro modelo em produção
   que lê a mesma tabela) antes de escrever.
2. Inverso: coluna ausente no `keepColumns` **não** prova que ela não existe na origem. Concluir "o
   dado não existe" exige olhar a tabela bruta.

Registro: 2026-09 · observado, sem reprodução

### 6.E Tabela nova em TMDL sem lista de colunas: não adivinhar o schema

Ao escrever tabela em TMDL copiando um modelo irmão **sem** o passo `keepColumns` (todas as colunas
da fonte), não declarar `column` à mão: seria adivinhar o schema. Escrever só a partição; o humano dá
*Refresh* no Desktop e as colunas materializam (o Desktop também auto-detecta relacionamentos —
revisar depois). Antes de escrever medida, conferir o nome da coluna **no TMDL materializado**, não
presumir do modelo irmão.

Registro: 2026-09 · observado, sem reprodução

### 6.F Tabela renomeada na origem: "a chave não correspondia a nenhuma linha"

Sintoma: o refresh falha com *"The key didn't match any rows in the table"*. Causa: a tabela foi
renomeada no banco e a etapa de navegação (`Source{[Schema=…, Item="<nome antigo>"]}`) aponta para o
nome velho. Correção: trocar só o `Item` da navegação; manter o nome da tabela no modelo para não
quebrar medidas e visuais.

Registro: 2026-10 · observado, sem reprodução

### 6.G "Navegação" no editor é rótulo, não nome de etapa

O "Navegação" que o Editor do Power Query exibe nas etapas de navegação é rótulo de exibição guardado
na anotação `PBI_NavigationStepName`, não o nome da etapa. Uma versão nova do Desktop passou a
mostrar o nome real (`<schema>_<tabela>`). Não é motivo para renomear etapas em massa.

Registro: 2026-11 · observado, sem reprodução

## 7. Chaves e tipos

### 7.A Chave inteira vira `double` depois de `Table.Combine` com literal no SQL

Sintoma: a cada refresh, colunas de chave (`*_sk`) da fato passam a decimal; editar o `dataType` no
TMDL não adianta. Causa: a fato é `Table.Combine` de duas consultas, e a complementar traz a chave
como literal (`1 AS period_sk`), que chega com outro tipo numérico; o TMDL segue o tipo que a
consulta entrega. Correção: etapa explícita depois do Combine,
`Table.TransformColumnTypes(..., {{"period_sk", Int64.Type}, ...})`. Mudar o tipo direto no TMDL
deixa o `cache.abf` incompatível.

Registro: 2026-11 · observado, sem reprodução

### 7.B Conferir o `dataType` materializado antes de DAX e relacionamento

1. Relacionamento exige o mesmo tipo nos dois lados. A primeira saída foi coluna calculada oculta
   `VALUE(chave_texto)`; a melhor foi converter o tipo **no M** da tabela nova.
2. Colunas presumidas inteiras eram `boolean` (e outra `double`), o que só a carga revelou; o DAX
   comparava `= 1` / `= 0` e passou a `= TRUE` / `= FALSE`. Conferir o `dataType` gravado no TMDL
   depois da primeira carga, **antes** de escrever medidas.
3. Chave comparada como texto no SQL (`CAST(x AS CHAR) = TRIM(CAST(y AS CHAR))`) deixa de casar se a
   origem passar a mandar número e chegar `123.0`.

Registro: 2026-09 · observado, sem reprodução

### 7.C Filtro ou regra por literal que não casa com o valor real

Sintomas, todos sem erro: `<> "<placeholder>"` deixa de excluir depois de trocar a fonte (a dimensão
nova usa outro texto de placeholder); flag 0/1 ganha um terceiro valor e `= 1` vira denominador
errado; "sem descrição" contada como "inutilizável" por regra "≠ utilizável"; série com medida, cor e
visual prontos **sempre vazia** porque o passo M de agrupamento testa um código que nenhum registro
usa (outra grafia) — é regra morta, não falta de dado.

Correção: depois de troca de fonte ou mudança de domínio, listar os valores reais
(`EVALUATE SUMMARIZECOLUMNS(t[col])`) e revisar todo filtro por literal (grep em `measure.tmdl` e
`visual.json`). Prova de agrupamento: soma dos grupos = total, e "Outras" perde exatamente o que o
grupo ganhou. Categoria renomeada na origem: as medidas aceitam o nome novo e o antigo
(`IN { "novo", "antigo" }`) para funcionar antes e depois; remover o antigo só depois. Filtrar pelo
texto exato pode ser intencional (categoria nova, mesmo parecida, deve exigir migração na origem).

Registro: 2026-11 · observado, sem reprodução

### 7.D Máscara de documento em M

Receita para CPF/CNPJ: `Text.Select(_, {"0".."9"})`; 11 dígitos → `000.000.000-00`, 14 dígitos →
`00.000.000/0000-00`, senão o valor original. Partição multilinha em TMDL com indentação por TAB.

Registro: 2026-08 · observado, sem reprodução

## 8. Linhas que somem, multiplicam ou ficam em branco

### 8.A Fan-out em join ou merge infla a agregação

Sintoma: contagem distinta com condição `coluna >= 2` maior que a contagem manual na fonte. Causa:
subquery fazia `SUM(anexos)` agrupando por chave **depois** de um join que gerava várias linhas por
chave; a soma duplicava e registros passavam do limiar. `SUM(DISTINCT …)` é frágil (colapsa valores
iguais legítimos); o certo é **agregar no grão antes do join** ou deduplicar pela chave.

Mesmo mecanismo num merge de tradução (código → id): código que casa com dois ids duplica a linha (e
o valor). Decidir caso a caso (ambíguo → membro "sem correspondência"; ou aceitar, se o modelo
anterior já expandia igual — não é regressão). É diferente de "uma entidade em vários códigos", que
soma valores distintos e está certo. Medir linhas antes × depois do merge. Em Import, o histórico só
se corrige depois do refresh.

Registro: 2026-11 · observado, sem reprodução

### 8.B `Table.Distinct` no fim da consulta apaga linhas legítimas

Sintoma: a fato tem menos linhas que a tabela de origem. Causa: um `Table.Distinct` final (herdado)
roda só sobre as colunas mantidas; depois de remover a coluna que distinguia as linhas, duas linhas
legítimas com a mesma pessoa e o mesmo valor viram uma. Correção: tirar o `Distinct` ou aplicá-lo
sobre a chave completa; conferir a contagem de linhas origem × modelo sempre que colunas forem
removidas.

Registro: 2026-11 · observado, sem reprodução

### 8.C Linha "sumida" pode ser momento da carga, não perda

Sintoma: uma entidade existe na tabela antiga e não na nova, no mesmo modelo. Causa: a linha entrou
na tabela nova depois do refresh daquele dia (a outra tabela, carregada antes, já tinha).
Diagnóstico: conferir na pré-visualização do Power Query e na origem antes de chamar de perda;
comparar os horários de refresh.

Registro: 2026-11 · observado, sem reprodução

### 8.D Parâmetro errado + filtro "vazio sem erro" = painel vazio em silêncio

Sintoma: o clone publicado não mostra nada e a equipe supõe "a origem ainda não tem os dados desse
cliente". Causa: o id do cliente/ambiente estava errado (não existia na dimensão) e o filtro tinha
sido feito para devolver vazio em vez de falhar (para poder publicar antes da carga). O "vazio sem
erro" escondeu o erro por dias. Havia um segundo defeito latente: a premissa "a dimensão tem a coluna
X" era falsa, e com o id certo o refresh quebraria.

Correção: conferir que o id existe na dimensão (contagem de diagnóstico) antes de publicar; preferir
**falhar alto** (refresh com erro) quando o parâmetro não existe; se o vazio for aceito, registrar a
checagem "a dimensão veio vazia?" para a primeira carga; conferir colunas na origem em vez de supor.

Registro: 2026-11 · observado, sem reprodução

## 9. Padrões de composição

### 9.A Base compartilhada + merge com fallback sem fan-out

1. Quando duas fatos derivam da mesma consulta (principal e "complementares"), usar uma expressão
   compartilhada (ex.: `original-<fato>` em `expressions.tmdl`) e derivar cada tabela por INNER /
   LEFT ANTI JOIN contra a bridge, em vez de duplicar o SQL.
2. Trazer atributo de outra fonte com `LeftOuter` no conjunto de chaves + valor default quando não
   casa, sobre um lado direito já `Table.Distinct` nas chaves — a contagem de linhas não muda.
3. Conferir o volume total por DAX antes × depois para provar troca "puramente estrutural".

Registro: 2026-08 · observado, sem reprodução

### 9.B Layout largo por grupo → uma tabela por grupo + `Table.Combine`

Quando a fonte traz uma linha por entidade com blocos de colunas repetidos por grupo (ex.: território
e classificação de cada marca lado a lado), em vez de `Table.UnpivotOtherColumns` montar **uma tabela
por grupo** (selecionar e renomear o bloco, acrescentar a coluna do grupo) e empilhar com
`Table.Combine`. Mantém os pares de colunas alinhados, coisa que o unpivot simples desfaz.

Registro: 2026-09 · observado, sem reprodução

### 9.C Membro sentinela por consulta complementar

Para o painel mostrar também as entidades ativas que não têm linha na fato, a consulta original vira
uma expressão compartilhada e uma segunda expressão (ex.: `<fato>-complement`) traz, da
ponte/cadastro, as entidades sem par na fato (`NOT EXISTS`), com chaves sentinela (período "Sem
classificação", classificação padrão, flags "Não"). A tabela do modelo é o `Table.Combine` das duas +
tipagem das chaves (§7.A). Técnica, caso a caso — não regra: avaliar se a complementar precisa ir
também às outras fatos. Outro uso do sentinela: membro com ordem 9999 para abrir no topo de um
slicer em ordem decrescente.

Registro: 2026-11 · observado, sem reprodução

### 9.D Dado provisório fixo no M, marcado `TEMP`, até a carga existir

Quando o negócio entrega uma planilha que o DW ainda não carrega, a consulta da fato lê um `#table`
fixo no M, **já no formato final da tabela do DW**, num passo próprio entre comentários `TEMP`;
traduções provisórias ficam em consultas com prefixo `tmp__` num grupo `Temp`. Registrar exatamente o
que apagar quando a carga existir (passos `TEMP`, consultas `tmp__`, o grupo) e abrir um item de
acompanhamento. Antes de adotar a planilha devolvida pelo cliente como fonte, conferi-la contra a
tradução anterior e explicar cada diferença (a primeira versão pode vir com colunas deslocadas);
decidida "a planilha é a verdade", as diferenças intencionais ficam registradas.

Registro: 2026-11 · observado, sem reprodução

### 9.E Hierarquia com profundidade diferente por cliente: a coluna diz o nível lido

Sintoma: no clone, o slicer "Regional" mostra um único valor e "Distrito" mostra o que seria a
regional. Causa: o template supõe a hierarquia numa profundidade fixa, e a árvore desse cliente tem
dois níveis a mais acima. Correção: ler os níveis certos para o cliente e **renomear as colunas do
modelo para dizerem o nível lido** (`level_4_description`), atualizando todas as referências
(visuais, bookmarks, `cultures`). Em template, a profundidade da hierarquia é por cliente:
parametrizar ou documentar qual nível é lido.

Registro: 2026-11 · observado, sem reprodução

### 9.F Onde aplicar uma exclusão de escopo: mapa de propagação e SQL da partição

Antes de escolher a camada (SQL da partição, M, tabela calculada, medida, filtro de relatório, de
página ou de visual), mapear quem a dimensão alcança: fato sem a chave, fato alcançada só por
relacionamento bidirecional, **tabela calculada** (materializa no refresh — filtro de relatório não a
alcança) e consulta SQL própria. Se um filtro nativo não alcança todas, as páginas passam a divergir
entre si.

Escolha: predicado no SQL de cada partição (dobra, uma regra só, escopo visível num lugar).
Detalhes:
- filtrar pela chave surrogate, não pela descrição, com comentário nomeando o valor;
- para tabela sem a chave, `NOT EXISTS (… = X)` e não `EXISTS (… <> X)` (este derruba também linhas
  sem par);
- **não filtrar só a dimensão** (fatos órfãs somam na linha em branco);
- `NULL <> X` é `NULL` e descarta nulos junto.

Teste: contagem por página antes × depois do refresh — a mesma diferença em todas prova que nenhuma
camada ficou para trás. Se a mesma regra de escopo se repete em N consultas pela 4ª ou 5ª vez,
levar para uma **view na origem**.

Registro: 2026-08 · observado, sem reprodução

### 9.G Recorte por nó de hierarquia: o nó e todos os descendentes

**Técnica.** Para restringir um clone a uma subárvore da hierarquia (unidade de negócio, diretoria),
uma consulta-lista em `expressions.tmdl` (ex.: `scope_sk`) devolve toda chave da dimensão em que
**qualquer** coluna de nível (`level_1_nk` … `level_n_nk`, ou `last_level_nk`) seja o nó-alvo: o nó e
todos os descendentes. O passo `List.Contains(scope_sk, [key_sk])` entra na dimensão **e em cada
fato**: filtrar só a dimensão não basta, porque o visual sem o campo da hierarquia mostra a base
inteira.

**Cuidados.** A lista falha o refresh se faltar coluna de nível ou se o nó não existir na base de
origem (§8.D: painel vazio em silêncio). Conferir por DAX que nenhuma chave das fatos fica fora da lista e
que a contagem de cada fato é igual à da medida direta na origem. Relacionado: §9.F (onde aplicar uma
exclusão de escopo).

Registro: 2026-11 · observado, sem reprodução

## 10. SQL nativo: custos e armadilhas

### 10.A Consulta nativa pede aprovação e trava o primeiro refresh

Sintoma: a primeira atualização depois de acrescentar consultas com SQL nativo "travou" o Desktop.
Causa provável: o Desktop esperava a aprovação de consulta nativa de banco (*native database
query*). Correção imediata: fechar sem salvar, reabrir e atualizar pela interface, aprovando.
Prevenção: quando a consulta é só seleção e filtro, usar navegação + filtro em M (dobra para o banco
e não pede aprovação); reservar SQL nativo para o que o M não expressa. Folding: `Table.SelectRows`
em cima de consulta nativa **não dobra** (traz tudo e filtra depois).

Registro: 2026-10 · observado, sem reprodução

### 10.B Conector MySQL: navegação falha em algumas tabelas, SQL nativo funciona

Para uma família de tabelas do DW, a navegação do conector MySQL falhou; a mesma tabela por SQL
nativo funcionou. Custo do SQL nativo: aprovação da consulta nativa na primeira execução, e o acesso
exige a rede (VPN) da fonte. Lição vizinha: tabela "equivalente" pode estar vazia para um cliente —
conferir a contagem por cliente/ambiente antes de modelar e pedir ao responsável pela origem a tabela
correta.

Registro: 2026-10 · observado, sem reprodução

### 10.C SQL nativo no MySQL: otimizador, `INNER` × `LEFT`, `LIKE` × `Text.Contains`, consulta referenciada

1. `EXISTS` correlacionado e join com `REGEXP_REPLACE` no predicado (não-sargável) travaram o
   otimizador (mais de 30 min). **Normalizar o campo numa coluna auxiliar antes** (ex.: documento só
   com dígitos, `REGEXP_REPLACE(COALESCE(doc,''), '[^0-9]', '')`, MySQL 8+, porque a origem guarda com
   e sem máscara) e juntar por igualdade plana, resolvendo a lógica restante em M. O princípio
   "normalizar antes, juntar por igualdade" vale além do MySQL.
2. `INNER JOIN` em vez de `LEFT` quando toda linha tem par libera o otimizador a reordenar — provar
   que a contagem é igual.
3. `LIKE` do MySQL é case-insensitive; `Text.Contains` do M é case-sensitive.
4. `Table.Buffer` só vale dentro da partição: consulta referenciada por outra (por exemplo num
   `LeftAnti`) **roda duas vezes por refresh**.

Os itens 1 e 3 são específicos do motor MySQL.

Registro: 2026-08 · observado, sem reprodução

## 11. Memória e desempenho fora do M

### 11.A Coluna calculada linha a linha estoura memória

Sintoma: o recálculo estoura memória numa tabela de ~120 mil linhas. Causa: coluna calculada que, por
linha, faz `FILTER(CALCULATETABLE(...))` sobre a própria tabela. Correção: escrever a coluna sobre
colunas já materializadas — classificação em etapas: primeiro uma coluna de "caso", depois a derivada
sobre ela.

Registro: 2026-08 · observado, sem reprodução
