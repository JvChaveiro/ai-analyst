# Habilidade: Gráfico de Rosca no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de rosca (`donutChart`) a uma página já existente de um relatório PBIP, com rótulos de percentual e valor, legenda e overrides sobre o `default_theme`.

## Variantes disponíveis

| Variante | Template | Quando usar |
|---|---|---|
| Sem valor central | `visual.json` | Rosca comum — só anel, rótulos e legenda |
| Com valor central | `donut-with-center-value.json` | Rosca com número + palavra no miolo do anel (ex.: `12` / "Categorias") |

## Pré-requisitos
- Projeto PBIP com `default_theme` já aplicado
- Página de destino já existente em `Report/definition/pages/<PAGE_ID>/`
- Tabela e colunas já presentes no modelo semântico
- Um ID hexadecimal de 20 caracteres gerado para `<VISUAL_NAME>`

## O que o tema cobre

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O `default_theme` define automaticamente as propriedades abaixo. O template traz só conteúdo (campos, posição, ordenação); a formatação vem do tema, então um visual novo já nasce com as propriedades abaixo, sem ajuste manual.

| Área | Propriedades cobertas pelo tema |
|---|---|
| `padding` do container | 16px em todos os lados |
| `title` | `bold:true`, `fontSize:12`, `fontColor:#707070`, `alignment:left`, `titleWrap:false` |
| `subTitle` | `show:false` |
| `spacing` | `spaceBelowTitle:0`, `spaceBelowSubTitle:0`, `spaceBelowTitleArea:10` |
| `general` (container) | `keepLayerOrder:true` |
| `slices` | `startAngle:0`, `innerRadiusRatio:75` |
| `labels` | "Data value, percent of total"; valor com 1 casa, % sem casas; 10pt `#242424` |
| `dataPoint` | sem borda (`borderShow:false`, `borderColorMatchFill:true`) |
| `value` (valor central) | `fontSize:16`, `bold:true`, `showBlankAs:"--"`, `labelDisplayUnits:1` |
| `label` (rótulo do valor central) | `show:true`, `fontColor:#BDBDBD`, `fontSize:10`, `gap:2` |

> O donut chart **não possui** `categoryAxis` nem `valueAxis` — os eixos não se aplicam a esse tipo de visual.

## Valor central (miolo do anel)

O Power BI entrega o número no miolo da rosca **nativamente**, pelo objeto `centerValue`. Não use
`cardVisual` sobreposto para isso: a solução antiga precisava de um visual extra, um grupo composto
e um `z` invertido que quebrava a ordem de camadas das convenções; o recurso nativo a substitui
inteira.

**A formatação vem do tema.** No `visual.json` vai só **conteúdo**, três coisas:

| Objeto | Propriedade | O que é |
|---|---|---|
| `centerValue` | `show: true` | liga o miolo |
| `value` | `value` (medida) | o número exibido |
| `label` | `text` | a palavra abaixo do número |

Os dois objetos usam `selector.data[].dataViewWildcard.matchingOption: 0` — é assim que o Desktop
escreve, e é o que o template traz.

**Nunca escreva `value.fontSize`, `value.bold`, `value.labelDisplayUnits`, `value.showBlankAs`,
`label.show`, `label.fontColor`, `label.fontSize` ou `label.gap` na instância.** É o tema que
entrega, e a duplicata é o que faz a rosca parar de acompanhar o tema quando ele evolui.

> **Diagnóstico esperado do `powerbi-report-author validate`:** se um visual **ainda** escrever
> aqueles nomes em instância, a CLI acusa `PBIR_FORMATTING_PROP_UNKNOWN` em `value.fontSize`,
> `value.bold` e `value.labelDisplayUnits` (e `PBIR_THEME_VISUAL_PROP_UNKNOWN` se estiverem no
> tema). Não é bug do arquivo: a CLI valida contra `@microsoft/powerbi-core-visual-schema` (versão 0.1.1),
> que ainda tem os nomes antigos (`valueFontSize`, `valueBold`, `valueDisplayUnits`). O Desktop
> renomeou; o schema de tema publicado (2.156) também ainda tem os nomes antigos, e o do Desktop
> tem os novos. Fora desse objeto os dois schemas são idênticos, o que prova uma renomeação recente.
> O tema segue o Desktop.

**`$schema` do container:** o template desta variante usa `visualContainer/2.12.0` — é o que o
Desktop escreve hoje. A versão do container **não** governa quais objetos de formatação existem
(isso vem das *capabilities* do visual), então `centerValue` não é privilégio de versão nova.

### Ao limpar override de miolo numa rosca que já existe

O caminho é o **painel do Desktop** ("Redefinir para o padrão" no `value` e no `label`) — editar o
`visual.json` com o projeto aberto não funciona: o Desktop grava o estado que tem em memória por
cima e a alteração some sem avisar.

> **O "Redefinir para o padrão" limpa o card inteiro, e leva a medida ligada junto.** O objeto
> `value` desapareceu com a medida do miolo e o miolo passou a mostrar o padrão do `centerValue` — o
> total do papel `Y` — com a palavra certa embaixo. **Formatação certa, número errado, e nada
> acusa** (o `validate` fica limpo, porque `value.value` é conteúdo opcional). Depois de resetar,
> conferir que a medida do miolo continua ligada. Vale para qualquer card de formatação que contenha
> conteúdo.

Registro: 2026-08 · testado no Desktop

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Nome da tabela no modelo DAX | `fact_sales` |
| `<CATEGORY_PROPERTY>` | Coluna que define as fatias (categorias da legenda) | `country_name` |
| `<VALUE_PROPERTY>` | Coluna de valor numérico (tamanho de cada fatia) | `sales_amount` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `faf3a70ab12680454474` |
| `<VISUAL_X>` | Posição X na página | `258.02` |
| `<VISUAL_Y>` | Posição Y na página | `108.77` |
| `<VISUAL_HEIGHT>` | Altura em pixels | `275.73` |
| `<VISUAL_WIDTH>` | Largura em pixels | `432.57` |

### Tokens exclusivos de `donut-with-center-value.json`

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<CENTER_ENTITY>` | Entidade da medida do miolo | `measure` |
| `<CENTER_MEASURE_PROPERTY>` | Medida exibida no miolo | `category__countd` |
| `<CENTER_LABEL_TEXT>` | Texto abaixo do número — **com aspas simples internas** | `'Categorias'` |

> A medida do miolo costuma ser uma **contagem distinta da própria categoria do anel** (quantas
> fatias existem depois dos filtros), não a soma do valor das fatias — o total já está nos rótulos.

> **`filterConfig`:** O `visual.json` real inclui uma seção `filterConfig` gerenciada pelo Power BI Desktop — a skill não cria nem edita essa seção.

> **Diferença em relação ao `pieChart`:**
> Apenas dois pontos diferem: `visualType` é `donutChart` e `slices` inclui `innerRadiusRatio: 75` — define o raio do buraco central como 75% do raio total. Todo o restante (labels, legend, dataPoint, visualContainerObjects) é idêntico ao pie chart. (A pizza **não** leva `innerRadiusRatio`; ver [pie-chart.md](pie-chart.md).)

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Copiar o template da variante escolhida (`visual.json` ou `donut-with-center-value.json`) para esse
caminho **com o nome `visual.json`**, substituir todos os tokens e salvar. O Power BI Desktop
detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- O visual aparece com fatias em anel (buraco central visível)
- Rótulos visíveis em cada fatia (percentual + valor)
- Legenda visível na parte inferior com as categorias
- Sem borda nas fatias — padrão do tema
- Sem borda no container, sem fundo — padrão do tema
- Título definido pela UI do Power BI Desktop após criação

Com valor central, mais três:

- Número no miolo do anel, **`16px` e negrito**, com a palavra de `<CENTER_LABEL_TEXT>` abaixo dele
  em `#BDBDBD` / `10px` — tudo isso **sem nenhuma propriedade de formatação no `visual.json`**
- O relatório precisa estar num tema que cubra `value`/`label` do miolo (o `default_theme` cobre);
  sem isso o miolo renderiza no padrão do Power BI (menor, sem negrito)
- O anel sobe um pouco em relação ao centro do retângulo, porque título e legenda o empurram — é o
  esperado; se precisar de ajuste, é `visualContainerObjects.padding.bottom`, uma propriedade só

## Armadilhas conhecidas

- **Rosca com duas medidas no `Y` e sem `Category` não filtra a página.** Sintoma: clicar na fatia
  não cruza filtro com o resto da página. Causa: as fatias são duas medidas como séries (ex.: "com" e
  "sem"), sem coluna de categoria. Correção: criar a coluna categórica na consulta M
  (`if … then "A" else "B"`) e usar `Category` = coluna + 1 medida; as medidas filtradas ficam
  órfãs.

  Registro: 2026-08 · observado, sem reprodução
- **`validate`: "role obrigatória vazia" no `donutChart` sem `Category`.** O visual montado só com
  duas medidas no `Y` (cada medida vira uma fatia) renderiza, mas o `validate` acusa
  `PBIR_ROLE_REQUIRED_MISSING` ("Category") de forma permanente. É falso positivo do catálogo:
  entra no baseline do uso diferencial, ou se refaz o visual com categoria (e então a armadilha
  acima deixa de existir).

  Registro: 2026-08 · observado, sem reprodução
- **`labelPosition` não existe em `donutChart`** (existe em barras e colunas): não copiar o bloco de
  `labels` de um gráfico cartesiano.

  Registro: 2026-08 · observado, sem reprodução
