# Habilidade: Gráfico de Dispersão no Power BI (PBIP)

## Objetivo
Adicionar um gráfico de dispersão (`scatterChart`) a uma página já existente de um relatório PBIP — pontos X×Y por categoria (detalhe), com bolha opcional (`Size`) e série opcional para colorir, sobre o `default_theme`.

## Pré-requisitos
- Projeto PBIP com `default_theme` já aplicado
- Página de destino já existente em `Report/definition/pages/<PAGE_ID>/`
- Medidas para X/Y (e Size, se bolha) já presentes no modelo semântico
- Um ID hexadecimal de 20 caracteres gerado para `<VISUAL_NAME>`

## O que o tema cobre

O `default_theme` tem bloco `scatterChart` próprio. Diferenças em relação aos demais gráficos cartesianos:

| Área | Propriedades cobertas pelo tema |
|---|---|
| `categoryAxis` (eixo X) | **`showAxisTitle: true`** (dispersão precisa do nome da medida no eixo), `titleFontSize: 11`, gridlines `#EBEBEB` |
| `valueAxis` (eixo Y) | **`showAxisTitle: true`**, `titleFontSize: 10`, gridlines `#EBEBEB` |
| `bubbles` | `bubbleSize: 10` |
| demais (padding, título, subTitle, spacing...) | herdados do wildcard global, iguais aos outros gráficos |

O template também liga `fillPoint` (pontos preenchidos), seguindo o padrão do tema base da Microsoft.

## Wells

| Well | Uso | Obrigatório |
|---|---|---|
| `Category` | detalhe — uma linha/ponto por valor (ex.: produto, cidade) | sim |
| `X` | medida do eixo X | sim |
| `Y` | medida do eixo Y | sim |
| `Size` | medida do tamanho da bolha — **remover o well** se for dispersão simples | não |
| `Series` | coluna de legenda (cor dos pontos) — adicionar o well se usar | não |

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<ENTITY_NAME>` | Tabela da coluna de detalhe | `dim_product` |
| `<DETAILS_PROPERTY>` | Coluna de detalhe (`Category`) | `product_name` |
| `<MEASURE_ENTITY>` | Tabela das medidas | `measure` |
| `<X_MEASURE>` | Medida do eixo X | `Volume` |
| `<Y_MEASURE>` | Medida do eixo Y | `Faturamento` |
| `<SIZE_MEASURE>` | Medida do tamanho da bolha | `Lucro` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `dbbd11fdba64d711baa0` |
| `<VISUAL_X>` / `<VISUAL_Y>` | Posição na página | `16` / `174` |
| `<VISUAL_HEIGHT>` / `<VISUAL_WIDTH>` | Tamanho em pixels | `300` / `680` |

> Dispersão **não** usa `sortDefinition` (os eixos são numéricos).
> O *play axis* (eixo de reprodução por data) fica fora do escopo desta skill.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

Substituir todos os tokens e salvar. O Power BI Desktop detecta a mudança automaticamente ao reabrir o arquivo.

## Validação

- Pontos plotados com os nomes das medidas nos títulos dos eixos X e Y
- Com `Size`: bolhas proporcionais; sem `Size`: pontos de tamanho fixo preenchidos
- Com `Series`: legenda na parte inferior com as cores do tema
- Sem borda, sem fundo — padrão do tema
