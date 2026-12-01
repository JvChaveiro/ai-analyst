# Habilidade: Tabela (Table Visual) no Power BI (PBIP)

## Objetivo
Adicionar uma tabela (`tableEx`) a uma página já existente de um relatório PBIP, com colunas de múltiplas entidades e — opcionalmente — formatação condicional de cor por status, seguindo o padrão de tabela do estilo da casa.

## Pré-requisitos
- Projeto PBIP com `default_theme` já aplicado
- Página de destino já existente em `Report/definition/pages/<PAGE_ID>/`
- Colunas/tabelas já presentes no modelo semântico
- Um ID hexadecimal de 20 caracteres gerado para `<VISUAL_NAME>`

## Variantes disponíveis

| Variante | Template | Quando usar |
|---|---|---|
| Simples | `table-simple.json` | Tabela com colunas de texto/valor sem formatação condicional |
| Com coloração por status | `table-with-status-color.json` | Tabela com coluna de status colorida por valor |

## Padrão visual da tabela

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

| Propriedade | Valor |
|---|---|
| Altura mínima recomendada | `300 px` |
| Largura recomendada | `largura da página − 32 px` (padding do tema) |
| Título do container | visível, herdado do tema |
| Padding do container | herdado do tema (16 px em todos os lados) |
| Grade | só horizontal, `#EBEBEB`, 1 px; contorno `#BDBDBD`, 2 px |
| Linhas | `rowPadding: 6`, texto 12, valores `#707070` sobre branco, **sem zebra** |
| Cabeçalho e total | negrito; cabeçalho alinhado à esquerda |
| Tooltip de hover | desligado |
| Coluna de status | alinhamento centralizado |

Tabela × matriz: matriz ([pivot-table.md](pivot-table.md)) quando há hierarquia de linhas e
subtotais; senão `tableEx`.

## Cores de status

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Pares fundo/fonte em **papéis semânticos** (erro, sucesso, alerta, info), não em nomes de status do
negócio. Quem usa o template mapeia os valores do seu domínio para o papel certo. Os pares seguem
uma escala de design system público e são hardcoded no template:

| Papel | Fundo | Fonte | Exemplo de status |
|---|---|---|---|
| Erro | `#FEF3F2` | `#F04438` | `Cancelado` |
| Sucesso | `#EBFEF4` | `#039855` | `Concluído` |
| Alerta | `#FFFAEB` | `#F79009` | `Em Andamento` |
| Info | `#EFF8FF` | `#1570EF` | `Planejado` |

### Formatação condicional por regra (`Conditional`/`Cases`)

A cor é uma expressão `Conditional` com uma lista de `Cases` (cada um com `Condition.Comparison` e
`Value`):

```json
{"solid":{"color":{"expr":{"Conditional":{"Cases":[
  {"Condition":{"Comparison":{"ComparisonKind":0,"Left":<expr>,"Right":{"Literal":{"Value":"'Concluído'"}}}},
   "Value":{"Literal":{"Value":"'#EBFEF4'"}}}
]}}}}}
```

- `Left` pode ser `Aggregation(Column, Function 3)` (que a interface chama de "Primeiro") ou uma
  `Measure`.
- Faixas numéricas: `ComparisonKind 2` (≥) com limites em ordem **decrescente** — avaliado de cima
  para baixo. `ComparisonKind 0` é igualdade.
- Em tabela, vai em `values.backColor`/`values.fontColor` com
  `selector{data:[wildcard 1], metadata:<coluna>}` mais `columnFormatting.alignment` da coluna.
- Outras receitas (gradiente por medida, barras de dados, cor vinda de medida DAX, título dinâmico)
  estão em "Receitas de formatação condicional" abaixo.

**Escopo da cor de status:** o template pinta **só a coluna de status** (o seletor `metadata`
aponta para ela), não a linha inteira.

Registro: 2026-12 · testado no Desktop (galeria de visuais, tabela "Atingimento da meta")

## Tokens — comuns às duas variantes

| Token | Descrição | Exemplo |
|---|---|---|
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `6fa7c200afb9767cbcfb` |
| `<POSITION_X>` | Posição X na página | `16` |
| `<POSITION_Y>` | Posição Y na página | `1700` |
| `<POSITION_Z>` | Ordem de camada (z-index) | `10000` |
| `<POSITION_WIDTH>` | Largura em pixels | `1368` |
| `<POSITION_HEIGHT>` | Altura em pixels | `356` |
| `<TAB_ORDER>` | Ordem de tabulação | `10` |
| `<TITLE_TEXT>` | Texto do título da tabela | `'Listagem de Pedidos'` |
| `<COLn_ENTITY>` | Nome da entidade da coluna N | `fact_sales` |
| `<COLn_PROPERTY>` | Nome da propriedade/coluna N | `order_id` |
| `<COLn_QUERY_REF>` | Referência completa (`Entidade.Propriedade`) | `fact_sales.order_id` |
| `<COLn_NATIVE_REF>` | Referência nativa (apenas o nome da propriedade) | `order_id` |

## Tokens — exclusivos de `table-with-status-color.json`

| Token | Descrição | Exemplo |
|---|---|---|
| `<STATUS_ENTITY>` | Entidade da coluna de status | `dim_status` |
| `<STATUS_PROPERTY>` | Nome da coluna de status | `status` |
| `<STATUS_QUERY_REF>` | Referência completa da coluna de status | `dim_status.status` |

## Adicionando colunas

O template inclui 3 colunas de exemplo (`COL1`, `COL2`, `COL3`). Para adicionar mais, replique o bloco de projeção dentro de `"projections"`:

```json
{
  "field": {
    "Column": {
      "Expression": { "SourceRef": { "Entity": "<COLn_ENTITY>" } },
      "Property": "<COLn_PROPERTY>"
    }
  },
  "queryRef": "<COLn_QUERY_REF>",
  "nativeQueryRef": "<COLn_NATIVE_REF>"
}
```

> **`nativeQueryRef` duplicado:** se duas colunas de entidades diferentes tiverem o mesmo nome de propriedade (ex.: `person_name` de `dim_seller` e de `dim_manager`), o Power BI Desktop acrescenta um sufixo numérico à segunda (`person_name1`, `person_name2`, etc.). Replique esse comportamento no `nativeQueryRef`.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir.

## Validação

- A tabela aparece na página com todas as colunas visíveis
- `table-simple.json`: sem formatação especial nas células
- `table-with-status-color.json`: células coloridas conforme o valor da coluna de status (pinta só a coluna de status); coluna de status centralizada
- Título visível acima da tabela
- Sem borda, sem fundo no container — padrão do tema

## Receitas de formatação condicional

1. **Gradiente pela medida** (`dataPoint.fill`): `FillRule{Input: Measure, FillRule: {linearGradient2:
   {min:{color}, max:{color}, nullColoringStrategy:{strategy: Literal 'asZero'}}}}` com seletor
   `dataViewWildcard 1`.
2. **Faixas por valor:** `Conditional`/`Cases`, descrito acima.
3. **Cor vinda de medida DAX** que devolve hex: `fill` = `{"expr":{"Measure":…}}`.
4. **Barras de dados em tabela:** objeto `dataBars` (`positiveColor`, `negativeColor`, `axisColor`,
   `hideText`) com `selector.metadata`.
5. **Gradiente de fundo em coluna de tabela:** `values.backColor` com `FillRule` + `metadata`.
6. **Título dinâmico:** `title.text` = expressão `Measure`.

## Armadilhas conhecidas

- **Coluna que não aparece na tabela: chave `active` nas projeções.** Em `tableEx` a projeção
  **não leva** `active` — a chave é de nível de drill (gráfico, slicer em hierarquia, linhas de
  `pivotTable`, onde é legítima e não se mexe). Vinda numa tabela (ex.: herdada do visual
  original), o Desktop passa a tratar as colunas como níveis e, ao mover ou reinserir uma coluna,
  grava `active: false`: a coluna aparece no painel de campos e não na tabela, e *Restaurar padrão*
  não resolve. Correção: **remover a chave `active` das projeções do `tableEx`**.
  `columnWidth` com uma entrada `0D` (seletor `metadata`) para ocultar coluna é o que o próprio
  Desktop grava — válido.

  Registro: 2026-12 · testado no Desktop (reproduzido na galeria: tabela mostrava só a coluna com `active`)
- **`BLANK()` deixa a célula vazia**, ignorando a seção "zero" do format string: o `FORMAT` só usa
  essa seção quando o valor é literalmente 0. Zero real mostra "0"; ausência de dado, vazio. Para
  sair `--` (como no `cardVisual`), só formatação dinâmica (`formatStringDefinition`) na própria
  medida.

  Registro: 2026-08 · observado, sem reprodução
- **Largura das colunas para caber o conteúdo:** `columnHeaders.columnAdjustment: 'growToFit'`
  (não existe `grid.autoSizeColumnWidth`). O tema usa `columnHeaders.autoSizeColumnWidth: true` no
  `tableEx` e `columnAdjustment: 'fitToContent'` + `autoSizeColumnWidth: false` na matriz.

  Registro: 2026-07 · observado, sem reprodução
- **`tableEx` agrupa linhas idênticas.** Sintoma: a tabela mostra menos linhas que a origem
  (lançamentos repetidos sumiram). Causa: o visual agrupa linhas com todos os valores iguais.
  Correção: incluir a **chave da linha de origem** como coluna com largura 0 (oculta pelo
  `columnWidth` `0D`, que é o que o Desktop grava) — cada lançamento vira uma linha. A matriz não
  tem essa saída: ali o agrupamento (média) é inevitável e deve ser explicado (help tooltip).

  Registro: 2026-10 · observado, sem reprodução
- **Medida que nunca fica em branco (`+ 0`) explode a tabela.** Sintoma: tabela com várias dimensões
  no eixo não termina de carregar, ou gera ~10× mais linhas que o esperado. Causa: as colunas usavam
  medidas que terminam em `+ 0` e por isso nunca retornam `BLANK`; o motor não descarta combinações
  sem dado e monta o produto das dimensões. Correção: a medida devolve `BLANK` fora do dado; o "0" do
  cartão vem da exibição (`showBlankAs`), não da medida. Em listagem no grão da fato, coluna física
  vence medida. Ver `${CLAUDE_PLUGIN_ROOT}/conventions/dax-conventions.md` §6.

  Registro: 2026-10 · testado no Desktop
- **Tabela larga de extração pode não renderizar.** Uma `tableEx` com ~18 colunas de atributo mais ~16
  colunas pivotadas não carregou no volume real (sem limite medido). Manter a extração em formato
  longo e oferecer exportação fora do painel (consulta/Fabric) como entrega separada.

  Registro: 2026-08 · observado, sem reprodução
- **Falha de render com `FillRule`: `strategy` é expressão, não texto.** `nullColoringStrategy.strategy`
  escrito como string crua derruba o render do Desktop (`visitFillRuleDefinition -> Cannot read
  properties of undefined`). Correto: `{"strategy":{"Literal":{"Value":"'asZero'"}}}`.

  Registro: 2026-10 · testado no Desktop
