# Skill: Linhas de Análise (Analytics) em Visuais Cartesianos (PBIP)

## Objetivo

Adicionar linhas do painel **Analytics** — tendência, média, mínimo, máximo, mediana,
linha constante e previsão — a um visual cartesiano **existente**, editando os
`visual.objects` do `visual.json`. É uma skill de **ferramenta**: o visual é criado
antes pelo reference do tipo correspondente desta skill.

## Objetos disponíveis (ver `templates/analytics/analytics-blocks.json`)

| Objeto | Linha | Suporte |
|---|---|---|
| `trend` | Tendência (sem `selector`; `combineSeries`) | linhas, colunas/barras clusterizadas, dispersão (eixo de dados contínuo funciona melhor) |
| `averageLine` / `minLine` / `maxLine` / `medianLine` | Dinâmicas (calculadas da medida) | maioria dos cartesianos |
| `y1AxisReferenceLine` | Constante (valor fixo no eixo Y; `value` com sufixo `D`) | todos os cartesianos |
| `forecast` | Previsão (`forecastLength 6L`, `confidenceLevel 0.95D`, `ignoreLast 0L`) | **somente `lineChart`** com 1 série e eixo contínuo/temporal |

## Como aplicar

1. Abrir o `visual.json` alvo e localizar `visual.objects`.
2. Copiar o(s) bloco(s) do template para dentro de `objects` (a chave é o nome do
   objeto, ex.: `"averageLine": [...]`).
3. Linhas dinâmicas e constantes levam `selector: {"id": "<LINE_ID>"}` — gerar um id
   hex de 20 chars **por linha** (`python -c "import secrets;print(secrets.token_hex(10))"`).
   O objeto `trend` não leva selector.
4. Substituir os tokens restantes (`<REFERENCE_VALUE>` etc.).

## Estilo das linhas

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

As cores são **índices da paleta** (`ThemeDataColor`, `ColorId` = índice em `dataColors` + 2), não
hex fixo: assim a linha acompanha o tema do cliente. Os hex abaixo são os do `default_theme`.

| Linha | Cor | Estilo |
|---|---|---|
| Tendência | `ColorId 4` (`#E66C37`) | dashed |
| Média / Mediana | neutro `#707070` | dotted / dashed |
| Mín / Máx | neutro `#BDBDBD` | dotted |
| Constante (meta/limite) | `ColorId 5` (`#6B007B`) | dashed, rótulo `NameAndValue` à esquerda, acima, na frente |
| Previsão | `ColorId 3` (`#12239E`) | dashed, 6 períodos, 95% |

Só a constante tem rótulo. As dinâmicas ficam atrás (`position: 'back'`). Se a convenção do cliente
pede "vermelho para meta", trocar o índice pelo da cor correspondente na paleta dele.

Registro: 2026-08 · observado, sem reprodução

## Cuidados

- **Uma entrada por linha** no array do objeto — várias linhas do mesmo tipo = várias
  entradas, cada uma com seu `selector.id`.
- `value` da constante usa sufixo `D` (decimal); contagens usam `L`.
- ⚠️ **Validar no Power BI Desktop** após editar: o painel Analytics é a parte com mais
  variação de schema entre versões. Se o Desktop reescrever diferente, capturar o JSON
  salvo e atualizar esta skill (roundtrip).

## Validação

- As linhas aparecem no visual e listadas no painel Analytics do Desktop
- Cores/estilos conforme a tabela acima
- Rótulo apenas na linha constante (nome + valor)
