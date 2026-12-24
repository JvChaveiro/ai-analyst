# Formato do `<pagina>.spec.json`

Um arquivo por página. A página é uma pilha de **linhas**: cada linha tem altura, uma divisão de
largura e um bloco por coluna. O gerador calcula toda coordenada; a spec não tem `x` nem `y` de bloco.

## Exemplo

```json
{
  "id": "vendas-01-acompanhamento",
  "titulo": "Painel de exemplo",
  "pagina": "Acompanhamento",
  "paginas": ["Acompanhamento", "Detalhe"],
  "filtros": {"campos": ["Ano", "Região", "Canal", "Categoria"]},
  "linhas": [
    {"h": 98, "iguais": 4, "blocos": [
      {"nome": "total", "visual": "cardVisual", "titulo": "Total", "valor": "1.240", "apoio": "pedidos"},
      {"nome": "abertos", "visual": "cardVisual", "titulo": "Abertos"},
      {"nome": "faturados", "visual": "cardVisual", "titulo": "Faturados"},
      {"nome": "cancelados", "visual": "cardVisual", "titulo": "Cancelados"}]},
    {"h": 276, "cols": [4, 8], "blocos": [
      {"nome": "por-canal", "visual": "donutChart", "titulo": "Pedidos por canal"},
      {"nome": "por-categoria", "visual": "barChart", "titulo": "Pedidos por categoria",
       "categorias": ["Bebidas", "Doces", "Salgados"], "series": ["Aberto", "Faturado"],
       "dados": [[40, 30, 12], [60, 35, 20]]}]},
    {"h": 356, "cols": [12], "blocos": [
      {"nome": "listagem", "visual": "tableEx", "titulo": "Listagem",
       "colunas": ["Pedido", "Cliente", "Situação"]}]}
  ]
}
```

## Página

| Chave | O que é |
|---|---|
| `id` | nome dos arquivos gerados (obrigatória) |
| `titulo`, `pagina`, `paginas` | texto do cabeçalho, página atual e abas do navegador; só no mockup |
| `filtros` | faixa de slicers logo abaixo do cabeçalho. `campos`: lista de nomes; `por_linha`: quantos por fileira (padrão: todos); `h`: só para sair do padrão de 76 por fileira |
| `lateral` | coluna ao lado das linhas (ver abaixo) |
| `linhas` | lista de linhas, de cima para baixo |
| `no_fundo` | exceção: texto ou linha que fica no fundo (ver abaixo) |

O cabeçalho é sempre criado, com o nome `cabecalho`; a faixa de filtros chama-se `filtros`.

## Linha

`h` é a altura em px. A largura vem de **exatamente um** destes:

| Chave | Uso |
|---|---|
| `"iguais": 5` | N blocos da mesma largura |
| `"cols": [8, 4]` | grade de 12 colunas; a soma precisa dar 12 |
| `"w": [432, 928]` | larguras em px; com os vãos de 8 precisa fechar a área (1368 sem lateral) |

Linha só de slicer dispensa `h` (assume 76). Para uma segunda faixa de filtros no meio da página:
`{"cols": [12], "blocos": [{"nome": "filtros-avaliacao", "visual": "slicer", "campos": ["Marca", "Categoria"]}]}`.

## Bloco

`visual` é obrigatório e usa o `visualType` do Power BI:

- cartão, tabela, filtro, mapa: `cardVisual`, `tableEx`, `pivotTable`, `slicer`, `azureMap`, `textbox`
- colunas: `clusteredColumnChart`, `columnChart` (empilhada), `hundredPercentStackedColumnChart`,
  `lineClusteredColumnComboChart`, `lineStackedColumnComboChart`
- barras: `clusteredBarChart`, `barChart` (empilhada), `hundredPercentStackedBarChart`
- demais: `lineChart`, `areaChart`, `stackedAreaChart`, `donutChart`, `pieChart`, `scatterChart`,
  `funnel`, `treemap`
- `composto`: vários visuais no mesmo fundo branco; `itens` lista o que entra

Opcionais, todos só para o mockup (sem eles, valores sintéticos):

| Chave | Onde vale |
|---|---|
| `nome` | todos; único na página. Sem ele, `l<linha>-c<coluna>` |
| `titulo` | todos |
| `valor`, `apoio` | `cardVisual` |
| `categorias`, `series`, `dados` | gráficos. `dados` é uma lista, ou uma lista por série |
| `referencia` | `lineChart`: linha horizontal de meta |
| `linha`, `linha_nome` | combinados: valores da linha (um por categoria, escala própria) e o nome na legenda |
| `colunas`, `registros` | tabelas. Sem `registros`, preenche as linhas que cabem |
| `campos`, `por_linha` | `slicer` |

## Coluna lateral

```json
"lateral": {"w": 300, "h": 866, "lado": "esquerda",
            "bloco": {"visual": "slicer", "campos": ["Ano", {"nome": "Estado", "lista": true, "h": 170}]}}
```

Começa abaixo do cabeçalho (ou da faixa de filtros). As linhas ocupam o que sobra (1060 px com
`w` 300). Sem `h`, vai até o fim da última linha. `lado` aceita `direita`. Slicer na lateral
empilha: dropdown de 76 px; com `"lista": true`, caixa de opções (padrão 160 px).

## Texto ou linha no fundo (exceção)

Só quando o solicitante pede. As coordenadas são da página:

```json
"no_fundo": [
  {"tipo": "texto", "x": 32, "y": 64, "texto": "Referência", "tamanho": 16, "peso": 600},
  {"tipo": "linha", "x1": 32, "y1": 300, "x2": 1368, "y2": 300, "cor": "#EBEBEB"}
]
```

O texto sai como `<text>` em Segoe UI: renderizou certo no Desktop do Windows; **no Serviço e no
Embedded não foi testado**, e em máquina sem a fonte ela será trocada. O `y` é a linha de base.

## O que a verificação reprova

Bloco do fundo diferente da spec; visual desconhecido ou nome repetido; slicer abaixo de 76 px;
algo nos 32 px do topo; conteúdo maior que o bloco (ex.: `registros` demais na tabela) ou bloco
pequeno demais para o visual; vão menor que 8; fundo com 20 KB ou mais, ou com texto que a spec não pediu.
Ela mede o **desenho do mockup**, não o visual real: o acabamento do Power BI ainda se confere no Desktop.
