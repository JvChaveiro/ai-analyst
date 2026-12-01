# Template replicável: um arquivo-pai, vários clones

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Modelo de trabalho em que o mesmo relatório é vendido a vários clientes: um **arquivo-pai**
parametrizado, sem nenhuma regra de cliente, e uma **família de clones**, um por cliente. Só serve
quando cada cliente tem fonte com a mesma estrutura; personalização vira trabalho à parte.

Nomes de pai e de clone: `rename-and-clone.md` §9. Receita de clone: `rename-and-clone.md` §10.

## 1. O produto replicável

- O pai fica ligado aos dados por **um parâmetro de cliente** (`tenant_id`, no exemplo). Cada venda =
  clonar trocando o parâmetro (+ `logicalId` novo).
- Construir apontando para o cliente que tem mais dado e, no fim, **trocar para um tenant neutro de
  validação**: o pai não fica preso ao dado de cliente.
- A documentação do produto nasce do **pai**, não do clone.
- **Descobrir o id do tenant:** tabela de diagnóstico temporária numa cópia descartável + DAX.
- No Serviço: um workspace por linha de produto, com subpasta por cliente.

Registro: 2026-08 · observado, sem reprodução

## 2. Um parâmetro, zero constante de cliente

O único filtro de cliente do template é o **parâmetro**, em `expressions.tmdl`:

```
tenant_id = "<valor>" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]
```

Referenciado por todas as consultas:

- a consulta de fato filtra o tenant (`[tenant_id] = tenant_id`);
- a de dimensão pode aceitar também linhas "compartilhadas" de id reservado.

**Prova por grep:** listar todas as formas de `Table.SelectRows` do modelo e conferir que só
existem as formas permitidas; uma terceira forma é regra de cliente vazada.

```bash
grep -rhoE 'Table.SelectRows\([^)]*\)' <projeto>.SemanticModel | sed 's/[[:space:]]\+/ /g' | sort | uniq -c
```

Regras que acompanham:

- Valor fixo no M ao portar de protótipo vira o parâmetro. Uma partição com o id cravado quebrou a
  troca em silêncio: varrer **literais em todas as partições**.
- Filtro de **higiene de dado** (ex.: descartar linha de sequência inválida) não é regra de cliente
  e vale para qualquer tenant.
- **Navegação do Power Query em vez de SQL nativo com regra de cliente.** O SQL nativo inevitável
  fica legível numa etapa própria (`querySQL`), com um marcador `@param` trocado por
  `Text.Replace` noutra etapa, nunca o valor no meio do SQL. Com parâmetro de texto livre, atenção a
  injeção; preferir `Value.NativeQuery` com parâmetros quando o conector suportar.
- **Vocabulário do cliente nunca como constante em DAX** (`= "<NomeDoCliente>"` é customização). O
  rótulo de uma dimensão é vocabulário do cliente. "Empresa × concorrente" se resolve por uma
  dimensão de tipo (eixo, série ou slicer) com uma medida no Y, não por pares de colunas por papel
  nem por dimensão carregada duas vezes. A **coluna de ordem só ordena**: não se inventa que
  "ordem 1 = nós".
- `dataPoint.scopeId` sobre valores do **vocabulário do cliente** é constante de cliente (a cor vem
  de `dataColors`); sobre **enum da origem** é legítimo.
- Coluna ausente num `keepColumns` não é coluna ausente na origem: conferir na origem antes de
  concluir.

Registro: 2026-08 · observado, sem reprodução

## 3. Calendário: o ano inicial é parâmetro por cliente

Cada cliente tem histórico desde um ano diferente. Uniformizar o ano inicial esconderia histórico.
O ano inicial do calendário é um **parâmetro por cliente** (junto do `tenant_id`) e conta como
invariante do clone (seção 5).

Registro: 2026-08 · observado, sem reprodução

## 4. Cartão de "última atualização"

Mostra ao usuário quando os dados foram carregados pela última vez.

- **Tabela de suporte** lida da tabela de **controle de carga** da origem (ordenada por data
  decrescente), **sem relacionamento** e **sem filtro de tenant**: é metadado de carga, não de
  cliente. Exige que o cliente tenha essa tabela.
- **Medida** de texto, já formatada, a partir da linha marcada como confirmada, com o sufixo do
  fuso do servidor da origem (ex.: `" (UTC)"`).
- **Visual:** cartão pequeno (~250×32) no canto superior direito, acima do navegador de páginas,
  em todas as páginas, fora dos grupos e com `z` acima do fundo. Criar com `cardVisual`
  (skill `report-visuals`), nunca com o `card` legado.

Registro: 2026-08 · observado, sem reprodução

## 5. Família de clones: invariantes e reconvergência

Um relatório "padrão" vendido por clone **deriva** com o tempo. Para reconvergir:

1. **Eleger a fonte da verdade** (pode ser um clone corrigido, com exceções onde o pai está à
   frente).
2. **Listar os invariantes por cliente**, que nunca se sobrescrevem:
   - `.platform` (`logicalId` e `displayName`);
   - `.pbip` e `definition.pbir`;
   - o parâmetro do cliente em `expressions.tmdl`;
   - o ano inicial do calendário.
3. **Não normalizar ruído** (versões de `$schema`, `tabOrder`, cartões de filtro vazios): tocar só
   no que a mudança exige.
4. **Conferir os invariantes por script de leitura:** ids distintos e iguais aos de antes;
   `git diff --stat` sem os arquivos intocáveis.
5. **Clone muito defasado se re-clona, não se remenda.**
6. **Clone por cópia de pasta herda o `logicalId`**: gerar id novo na origem
   (`item-identity.md` §4).

Mais:

- A contagem de páginas não diverge entre clones; se diverge, deixou de ser padrão.
- Correção no padrão = reconvergir a família auditando os clones e **separando bug de customização
  paga**. Propagar o **padrão mínimo seguro**, não a variante de um cliente.
- Customização legítima fica documentada como **exceção aceita**.
- Nova versão do pai vai para os clones como **tarefa separada**, depois de validada.
- O id do arquivo-pai é imutável; quando colide, rotaciona-se o clone (`item-identity.md` §8).
- Clonar do conteúdo versionado na branch principal, com diff restrito a parâmetro, nome e ids.

Registro: 2026-08 · observado, sem reprodução
