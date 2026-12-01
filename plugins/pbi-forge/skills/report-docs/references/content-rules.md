# Regras de conteúdo

Como documentar filtros, indicadores, gráficos, tabelas e informativos. Exemplos usam o modelo
neutro (`dim_customer`, `dim_product`, `fact_sales`, `sales__sum`).

---

## 1. Filtros

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### Formato da tabela

```markdown
| Filtro | Campo (`tabela[coluna]`) | Sincronizado entre páginas |
|---|---|---|
| **Cliente** | `dim_customer[customer_name]` | ✅ Sim |
| **Produto** | `dim_product[product_name]` | ❌ Não |
| **Período** | `dim_date[year]` | ❌ Não — filtro adicional: `dim_date[year]` = 2025 |
| **Região** | `dim_customer[region]` | ⚠️ Não se aplica |
```

### Preenchimento

- **Nome:** como exibido no relatório (título do slicer; sem título, o rótulo do campo).
- **Campo:** `tabela[coluna]` em backticks.
- **Sincronizado:** ✅ quando o slicer compartilha `groupName` de sincronização com **outras
  páginas**; ❌ caso contrário (slicer sozinho no próprio grupo tem `syncGroup` preenchido mas não
  sincroniza com ninguém); ⚠️ Não se aplica quando o relatório tem uma única página.
- Slicer não sincronizado com filtro adicional aplicado no visual: documentar o filtro depois do
  ❌.

### Slicers de escopo visual (fora da tabela)

Slicer posicionado sobre um visual específico (camada acima, sobreposto) filtra **só aquele
visual**: não é filtro de página e **não entra** na tabela de filtros. Descrever na seção 4.2: qual
visual ele controla e o comportamento esperado.

Como identificar: filtros de página ficam agrupados (geralmente em um grupo `slicers`) no início do
canvas; slicer de escopo visual aparece fora desse grupo, sobreposto a um visual.

> **Limitação.** A detecção é uma heurística de agrupamento ("slicer dentro de grupo misto, com
> visual no mesmo retângulo"). Ela pressupõe que o relatório agrupa as camadas dessa forma. Em
> relatório com outra organização, conferir `visualInteractions` do `page.json`.

---

## 2. Indicadores

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Indicadores são `cardVisual`, `card`, `multiRowCard` e `kpiVisual`. O `donutChart` também é
indicador quando mostra uma única proporção sem eixo de categoria (por exemplo, % atingido ×
restante).

### 2.1 Identificação dos grupos

Grupo de indicadores é identificado por `textbox` com `parentGroupName`:

1. Concatenar os `value` de todos os `textRuns` de todos os `paragraphs`.
2. Usar o texto como título do grupo.
3. Os indicadores com o mesmo `parentGroupName` pertencem ao grupo.

**Grupo sem textbox:** inferir o título pelo conteúdo e marcar `*(título inferido)*`. Com mais de
um grupo inferido na mesma página, acrescentar a nota fixa:

```markdown
> ℹ️ O grupo abaixo foi inferido a partir do conteúdo dos indicadores — o relatório não possui caixas de texto como título de grupo.
```

**Sem `parentGroupName` algum:** listar os indicadores direto, sem bloco de título.

### 2.2 Formato

```markdown
- **Título do grupo** *(extraído da caixa de texto)*

  - **Total de vendas**: soma do valor de vendas no período selecionado.
    - Medida: `sales__sum`
    - `Regra`: nenhuma
    - `Informativo (i)`: texto do tooltip.
    - `Ajuda (?)`: texto do cabeçalho.
```

- Várias medidas: `Medidas:` no plural.
- Indicador composto por vários visuais: anotar `*(tipo1 + tipo2)*` ao lado do nome.

### 2.3 Regras

- **Descrição** responde "o que este número conta?", em linguagem de negócio, começando por
  **verbo em minúscula, sem sujeito**: `contagem distinta de clientes com ao menos um pedido`,
  `soma do valor de vendas`, `percentual do valor sobre o total`. Nunca "O indicador mostra…".
- **Referência cruzada:** quando a descrição cita outro indicador da mesma página, o nome vai
  entre **aspas duplas**: `sobre o "Total de vendas"`.
- **`Regra`:** ver §10.
- **Informativo (i)** e **Ajuda (?)** só se existirem (§6, §6.A).

---

## 3. Gráficos

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### 3.1 Formato

```markdown
- **Vendas por produto** *(gráfico de colunas clusterizadas)*
  - Apresenta o valor de vendas por produto.
  - Eixo X: Produto (`dim_product[product_name]`)
  - Eixo Y: Total de vendas (`sales__sum`)
  - Legenda: Região (`dim_customer[region]`)
  - Tooltip: Quantidade (`orders__count`)
  - Filtros do visual: `dim_date[year]` = 2025
  - `Regra`: nenhuma
  - `Informativo (i)`: texto do tooltip.
  - `Ajuda (?)`: texto do cabeçalho.
```

Sem título no visual: `(sem título)`.

### 3.2 Regras

- **Descrição** começa **sempre** com "Apresenta" (terceira pessoa, sem sujeito). Nunca "Este
  gráfico apresenta…", "Mostra…", "Exibe…", "Compara…".
- **Eixos:** só os que existem. Várias medidas no mesmo eixo, separadas por vírgula. O nome legível
  é o `displayName` da projeção (o texto da tela), nunca derivado da coluna ou da medida.
- **Eixo de valores = `Measure`; categoria e legenda = `Column`.** Nunca trocar.
- **Tooltip:** só quando o visual tem medidas extras no tooltip que não estão nos eixos; cada uma
  com nome legível e nome técnico entre parênteses.
- **Filtros do visual:** só com condição real (`Where` não vazio). Campo disponível sem condição
  não se documenta. É diferente dos slicers da seção de filtros.

### 3.3 Título dinâmico

Visual cujo título é controlado por medida DAX do tipo texto:

```markdown
- **Vendas por [nível de região]** *(gráfico de colunas clusterizadas — título dinâmico)*
  - Apresenta o valor de vendas para o nível de região selecionado.
  - Título controlado por: `sales__title` — varia conforme `dim_customer[region_level]`.
```

---

## 4. Tabelas

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

```markdown
- **Pedidos por cliente** *(tabela)*
  - Apresenta o detalhamento de pedidos por cliente. ← quando precisa de contexto
  - Colunas: Cliente (`dim_customer[customer_name]`), Total de vendas (`sales__sum`), Quantidade
  - Filtros do visual: ← só com condição real
  - `Regra`: nenhuma
```

- Colunas da esquerda para a direita, separadas por vírgula; campo técnico entre parênteses quando
  o nome não é autoexplicativo ou quando é medida.
- Descrição (quando existe) começa com "Apresenta". Nunca "Lista…", "Exibe…", "Mostra…".
- **Exceção, tooltip:** visual em página de tooltip (`multiRowCard`, `card`) começa com "Exibe",
  porque descreve o que aparece ao passar o mouse: `Exibe informações detalhadas do cliente ao
  passar o mouse sobre visuais do relatório.`

---

## 5. Agrupamento visual de gráficos e tabelas

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Textboxes que funcionam como título de seção visual dividem a área de gráficos em blocos
temáticos; a documentação reflete esses blocos.

```markdown
### 5.3 Gráficos e Tabelas

- **Título do grupo** *(extraído da caixa de texto)*

  - **Gráfico A** *(tipo)*
    - Apresenta…

- **Outro grupo**

  - **Tabela C** *(tabela)*
    - Apresenta…
```

- O título do grupo é o texto do textbox. **Nunca inventar** grupo que não existe no relatório.
- Ordem dos grupos: posição no canvas, de cima para baixo e da esquerda para a direita.
- Textbox sem `parentGroupName`: os visuais pertencentes são os que ficam entre ele e o próximo
  separador, por proximidade espacial.
- Sem textbox de separação: listar os visuais direto, sem grupo.
- Visuais homônimos em seções diferentes se distinguem pelo qualificador da seção:
  `*(gráfico de barras — seção Volume)*`.
- Subgrupo (`visualGroup` dentro de grupo): aparece como item indentado dentro do grupo pai, com o
  nome vindo de `visualGroup.displayName`.

---

## 6. Informativo (i)

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O "i" é uma imagem (ícone SVG) com tooltip ligado a uma medida DAX de texto. Documentá-lo é uma
convenção; o parser lê o mecanismo em qualquer relatório.

**Como identificar.** Em `visual.json` de visual `image`:

```
visual.visualContainerObjects.visualLink[0].properties.tooltip.expr.Measure.Property
```

Se existe, é um "i" e o valor é o nome da medida de tooltip. Se não existe, é imagem decorativa:
ignorar.

**A qual visual pertence.** O "i" e o visual explicado estão no mesmo grupo (`parentGroupName`).
Dentro do grupo, ignorar `image`, `textbox` e `slicer`; o visual mais próximo (distância
euclidiana entre x e y) é o explicado.

**Texto.** Procurar `measure <nome>` no TMDL (ou no MCP do modelo) e copiar o literal, sem aspas
externas e trocando `UNICHAR(10)` por espaço ou ` | `.

**Onde documentar.** Indicador: `Informativo (i)` como último sub-item. Gráfico: último item,
depois de `Regra`. Grupo com vários visuais: o visual principal (maior área ou medida mais
complexa).

---

## 6.A Ajuda (?): o help tooltip do cabeçalho

Mecanismo **diferente** do (i), e os dois coexistem: o (i) é uma imagem separada ao lado do
visual; a ajuda (?) é o ícone nativo do Power BI no cabeçalho do próprio visual, e aparece no
hover. Um visual pode ter os dois. Um nunca substitui o outro, e **nunca** se documenta um no
campo do outro.

**Como identificar.** Em `visual.json` de **qualquer** visual (inclusive `slicer`):

```
visual.visualContainerObjects.visualHeaderTooltip[0].properties.text.expr.Literal.Value
```

Costuma ser literal; quando é medida, o caminho termina em `.expr.Measure.Property` e o texto sai
do DAX, como no (i). O inventário traz a ajuda como sub-linha `→ ajuda (?): "…"`.

**Pré-requisito de renderização.** O ícone só aparece com o cabeçalho do visual visível e os
*header icons* ligados. Em slicer, um tema que desliga o `visualHeader` faz o texto existir no
arquivo sem produzir ícone. **Consequência:** quando o campo `Ajuda (?)` existe mas o cabeçalho
está desligado, sinalizar em vez de documentar como se o usuário o visse.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**Onde documentar.** Indicador ou gráfico: `Ajuda (?)` como último item, depois de `Regra` e de
`Informativo (i)`. **Filtro:** a tabela de filtros não tem coluna para texto, então o texto vai
para a seção 4.2, nomeando o filtro; é o único caso em que o texto sai da seção do visual.
Quebra de parágrafo (`\n\n` no literal) vira ` | `.

---

## 7. Nomenclatura de medidas no documento

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- Documentar o nome da medida **exatamente como está** no modelo. Nunca traduzir nem renomear para
  o estilo da casa.
- Ler o DAX para entender o cálculo e usar isso na descrição em português.
- Relatório fora do estilo da casa de nomenclatura leva o aviso da seção 4.2 (uma vez;
  `document-format.md §2`), se o aviso estiver ligado.
- Para interpretar o nome de uma medida do estilo da casa, ver `conventions/dax-conventions.md`
  do plugin.

---

## 8. Fraseologia e pontuação

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

| Onde | Começa com |
|---|---|
| gráfico e tabela | "Apresenta" |
| indicador | verbo em minúscula, sem sujeito |
| visual em página de tooltip | "Exibe" |

- Referência a outro indicador da mesma página: aspas duplas.
- **Sem ponto final:** `Regra`, nome de medida e campo técnico.
- **Com ponto final permitido:** `Informativo (i)` e `Ajuda (?)` (texto de interface exibido ao
  usuário).
- **Com ponto final:** a descrição narrativa do visual.
- Em outro idioma, traduzir a fraseologia mantendo a regra (verbo de abertura fixo por tipo de
  visual); registrar a tradução na ficha do trabalho.

---

## 9. Título de visual nunca muda

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O título é o que o relatório mostra; a documentação descreve a tela como ela é.

- Título que pareça incoerente com o conteúdo: manter o título e ajustar só a descrição para
  refletir o que realmente aparece.
- Título duplicado entre visuais distintos não é erro: pode ser intencional.

---

## 10. Campo `Regra` lido do DAX

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

`Regra` descreve a restrição que a medida embute, lida do DAX da medida (contexto do modelo ou
MCP).

- Sem `CALCULATE`, `KEEPFILTERS`, `FILTER` nem `ALL`/`ALLEXCEPT` com restrição: escrever
  **`nenhuma`**. É valor válido, não pendência.
- Com restrição: descrever em português o que filtra, com o trecho DAX entre parênteses quando
  ajuda. Exemplo: `restringe a clientes ativos (KEEPFILTERS dim_customer[status] = "Ativo")`.
- Em gráfico ou tabela: se a medida não restringe mas o visual tem `Filtros do visual`, dizer que o
  filtro está no visual, não na medida. Sem restrição na medida nem filtro no visual: `nenhuma`.
- Sem o DAX disponível: `[TODO — DAX não disponível]` e lista das medidas sem cobertura no fim
  da entrega.
- Sem ponto final.
- A Etapa 2 deixa `[TODO]`; a Etapa 3 preenche. Nunca deixar `Regra` em branco no documento
  final.
