# Fundo SVG exportado do Figma — o que o arquivo esconde

Os fundos de página (SVG em `StaticResources/RegisteredResources/`, referenciados no
`background.image` do `page.json`) vêm do Figma com características que mudam como se edita. Este
arquivo reúne os fatos do SVG e as receitas de edição. O método de layout por blocos brancos (§5) é
uma **técnica opcional**: use quando o cliente entrega o design em Figma.

## 1. Texto é desenho, não string

Título, rótulo de filtro e cabeçalho de seção vêm convertidos em **`<path>` vetorial**, não em
`<text>`. Um `grep` pelo título do painel dá zero ocorrências, mesmo no arquivo que renderiza a
palavra certa.

- **Consequência:** copiar o fundo de outro relatório traz o título dele. Isso não se corrige com
  localizar e substituir, e nem o `validate` nem o DAX enxergam conteúdo de imagem. Só o screenshot
  no Desktop mostra.
- **Antes de reaproveitar** um fundo, conferir o título por screenshot.

Registro: 2026-08 · observado, sem reprodução

## 2. Todo o texto vive num `<path>` só, um sub-path por glifo

Mover um bloco por elemento desloca os retângulos e deixa os títulos para trás. Deslocamento de texto
é por **sub-path**.

Registro: 2026-08 · observado, sem reprodução

## 3. A ordem do arquivo não é a ordem visual

O Figma exporta por ordem de camada. Não dá para cortar o arquivo num ponto e deslocar "o resto": a
decisão de o que move é por **geometria** (coordenadas), não por posição no documento.

Registro: 2026-08 · observado, sem reprodução

## 4. Como trocar só o título

1. Comparar a estrutura dos dois SVGs (o de origem e o que se quer): os blocos (`<rect>`, grupos
   `<g filter=...>`) costumam ser idênticos; muda o trecho de texto.
2. Trocar **só aquele trecho**, mantendo o resto do arquivo.
3. Fazer a troca por **operação de arquivo** (ler o trecho de um arquivo e substituir por posição),
   nunca redigitando o `path` — são milhares de caracteres, e a transcrição erra.
4. Conferir com **screenshot no Desktop**.
5. Manter o **nome do arquivo registrado** ao trocar o conteúdo: `page.json` e `report.json` o
   referenciam pelo nome.

Na faixa de slicer, o SVG tem só o painel branco: rótulo e caixa de dropdown são desenhados pelo
próprio slicer, então não há risco de rótulo duplicado.

## 5. Posição dos visuais: sai do SVG, nunca do PNG

Técnica de layout com o fundo SVG:

- `viewBox="0 0 L A"` é o tamanho da página: `width = L`, `height = A` no `page.json`.
- Cada `<rect fill="white">` é um **bloco**: a `position` exata de um visual. "Painel" fica
  reservado para o relatório inteiro; o retângulo branco é "bloco". Uma fileira de cartões lado a
  lado (geralmente um `visualGroup`) é uma **faixa de cartões**; o bloco serve a **qualquer**
  visual, não só a cartão.
- O PNG do design **não compartilha a origem** com o SVG: sai recortado (diferença medida de 16 px no
  topo). Serve só para conferir aparência; **coordenada, só do SVG**.
- Os primeiros blocos costumam ser cabeçalho e faixa de filtros: em geral não se mexe neles além de
  ajuste vertical combinado.
- `extract_svg_blocks.py` lista os blocos (ver `SKILL.md`, seção C).

Registro: 2026-08 · observado, sem reprodução

## 6. Blocos de canto arredondado vêm como `<path>`

- **Sintoma:** o esqueleto montado a partir do SVG sai com buracos, sem aviso.
- **Causa:** o Figma exporta parte dos blocos brancos (os de canto arredondado: faixa de filtros,
  alguns gráficos, tabela) como `<path>`, não como `<rect>`.
- **Correção:** o `extract_svg_blocks.py` lê também `<path>` branco de comandos absolutos (caixa
  delimitadora dos pontos). `<path>` com comando relativo gera `AVISO` e é pulado: converta o
  caminho para coordenadas absolutas ou posicione à mão. Depois de extrair, conferir
  **nº de blocos = nº de visuais previstos**.

Registro: 2026-11 · observado, sem reprodução

## 7. Esticar o fundo na vertical sem reexportar

Escalar o SVG distorce o texto (que é `path`) e muda a largura. Como nada vive abaixo da última
figura além dos retângulos de fundo, editar só três números e preservar as folgas originais:

1. `width`, `height` e `viewBox` do `<svg>`;
2. a altura do retângulo de fundo de página inteira;
3. a altura do painel branco afetado.

Mesmo princípio para redistribuir slots: mover os `x` dos retângulos brancos junto com os visuais.
Conferir que o SVG segue XML válido e atualizar `width`/`height` da página.

Registro: 2026-08 · observado, sem reprodução

## 8. Transformar o SVG quando o controle real é maior que o desenho

Exemplo: o design desenha a faixa de slicer com 74 px e o controle precisa de 76.

1. Cada faixa cresce `+2`: o topo fica e a base desce (substituição do `path` da faixa, não
   deslocamento).
2. Tudo abaixo de cada faixa desce o acumulado (`+0` até o topo da 1ª faixa, `+2` entre a 1ª e a 2ª,
   `+4` depois).
3. `viewBox`/altura do SVG e altura da página crescem o total; os filtros de sombra acompanham.
4. Para achar o deslocamento global, comparar o SVG antigo com o novo ("tudo abaixo da barra de
   filtros desce N px") e aplicar só no grupo raiz.

O mínimo do slicer (76 px com cabeçalho) está em
`${CLAUDE_PLUGIN_ROOT}/skills/report-visuals/references/slicer.md`.

Registro: 2026-08 · observado, sem reprodução

## 9. Construir em ondas a partir do protótipo, com dado de espaço reservado

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**Técnica.** Quando o protótipo (o SVG do design) já define geometria e nomes, o layout nasce antes
do modelo:

1. **Onda 1, layout.** Páginas com nome e ordem, tamanho = largura fixa × altura do SVG,
   `FitToWidth` com alinhamento `Top`, SVG registrado como fundo e **um visual por bloco**, já no
   tipo final e com o título do protótipo.
2. **Onda 2, modelo real** e religação dos visuais.
3. **Onda 3, medidas**, aba a aba.
4. **Onda 4, comportamento:** interações, drill, bookmarks, navegação. Por fim, `validate`
   diferencial e entrega.

**Posicionar antes de existir dado.** Tabela `ph_placeholder` (poucas categorias × séries
"nosso"/"concorrente", valores fixos, latitude e longitude fictícias para mapas) e duas medidas:
`phValue__sum` (barras, linhas, cartões) e `phValue__share` (rosca, 100%). A tabela de apoio de um
slicer tem **uma** coluna (repetir a mesma coluna parece defeito). Quando o dado chega, as medidas
reais nascem do zero e o `ph_*` sai; **nenhum visual referencia `ph_` na entrega**.

**Checkpoint e diagnósticos.** Primeiro a menor página. O diferencial esperado do `validate` na
onda 1 é só `PBIR_QUERY_STATE_MISSING`, um por visual vazio. As lacunas da religação vão para uma
tabela "visual × o que o design pede × o que está ligado × o que falta"; gráficos equivalentes de
outros painéis servem de referência de medida.

Registro: 2026-10 · observado, sem reprodução

## 10. Ler o protótipo sem inventar requisito

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**Regra.** O design aprovado pelo cliente é a régua. Campo que o pedido cita e o design não mostra
sai; entre um documento de regra ambíguo e o design revisado pelo cliente, vale o design; decisão
tomada sem perguntar é **sinalizada** a quem responde pelo produto.

**Leituras que erram:**

- cinco barras no mock não são pedido de Top 5;
- um bloco branco = um visual;
- não inventar margem: a faixa tem a altura do controle e os slicers preenchem lado a lado;
- ícone ausente é melhor que ícone errado ("errado parece defeito, ausente parece pendência");
- cor: extrair o hex dos `<rect fill>` do SVG exportado, em vez de aproximar pelo tema (o tema
  decide o que o design não fixa). Posição vem do SVG, nunca do PNG (§5).

Registro: 2026-08 · observado, sem reprodução
