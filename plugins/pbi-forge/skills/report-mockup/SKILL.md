---
name: report-mockup
description: >
  Desenha uma página de relatório Power BI ANTES de ela existir: de uma especificação
  (`<pagina>.spec.json`) gera o FUNDO de página (SVG com a tela e os blocos brancos) e um MOCKUP
  esquemático (SVG/PNG com os visuais desenhados) para aprovar o layout. Use para pedidos como
  "criar o mockup do relatório", "desenhar a página", "gerar o fundo", "propor um layout",
  "fazer sem o Figma", "montar a grade da página", "spec.json da página", "conferir o fundo".
  Para aplicar um fundo pronto e mexer em posições, use pbi-forge:report-layout; mockup no
  próprio Figma é o agente ux-designer.
---

# Skill: mockup e fundo de página a partir de especificação

O agente escreve **a spec**; o script desenha. Nunca editar o SVG à mão: mudou o layout, muda a
spec e gera de novo. Nos comandos abaixo, `<skill>` é
`${CLAUDE_PLUGIN_ROOT}/skills/report-mockup`.

Precisa de Python 3 (só biblioteca padrão). O PNG usa o Edge ou o Chrome instalado; sem navegador,
o resto funciona.

| Arquivo | Para quê |
|---|---|
| `<id>.spec.json` | a fonte: linhas, blocos, tipo e título de cada visual |
| `<id>.fundo.svg` | vai para o Power BI: tela + blocos brancos, sem texto |
| `<id>.mockup.svg` / `.png` | o humano aprova por aqui; **não** vai para o Power BI |
| `<id>.blocos.json` | nome, tipo e `x/y/width/height` de cada bloco: a `position` de cada visual |

## Fluxo

1. **Entender a página:** o que ela responde, os filtros, os indicadores, os gráficos e a ordem de
   leitura. Os títulos dos blocos saem daqui.
2. **Escrever a spec** no formato de `<skill>/references/spec.md`, partindo do exemplo mais parecido
   em `<skill>/exemplos/`.
3. **Gerar**, na pasta do painel: `clients/<nome>/mockups/<painel>/` em trabalho de cliente
   (nunca dentro do plugin):
   `python "<skill>/scripts/generate_mockup.py" "<pasta>/<id>.spec.json" --png`
   A verificação roda junto e termina em `aprovada` ou lista cada `REPROVADO` (código de saída 1).
   Corrigir **a spec** e repetir. Não entregar fundo reprovado.
4. **Olhar o PNG.** A verificação garante geometria; se o layout faz sentido, só olhando.
5. **Aprovação humana do PNG.** Mudança pedida volta ao passo 2.
6. **Aplicar o fundo** no relatório (`<skill>/references/aplicar-no-power-bi.md`).
7. **Encaixar os visuais:** `position` = a linha do `<id>.blocos.json`. Se o fundo foi mexido depois,
   conferir: `python "<skill>/scripts/check_mockup.py" "<id>.spec.json" "<id>.fundo.svg"`.
8. **Conferir no Desktop**, com o relatório aberto a partir de uma cópia ou branch.

## Regras do padrão (o gerador aplica; os números vivem em `scripts/padrao.json`)

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

As cores saem do `themes/default_theme.json`. Cliente com tema ou medidas próprias: gravar em
`clients/<nome>/mockups/padrao.json` **só as chaves que mudam** (mesmo formato; cores do tema dele) e
passar `--padrao <arquivo>` ao `generate_mockup.py` e ao `check_mockup.py`.

- Largura de página fixa, altura livre: a página cresce conforme as linhas.
- Uma faixa livre no topo (`topo_livre`), depois cabeçalho, depois filtros, depois as linhas.
- Slicer dropdown: 76 px por fileira. Duas fileiras = 152.
- **Fundo sem título e sem texto.** Título de página e de gráfico são do Power BI. A exceção é o
  solicitante pedir um texto ou linha de referência no fundo: vai em `no_fundo`.
- **Um bloco, um visual.** Vários visuais no mesmo fundo branco (abas, comparação lado a lado):
  `"visual": "composto"`, com o que entra listado em `itens`.

Alturas usuais: cartão 98 (74 sem texto de apoio), gráfico 276 a 300, tabela 356, mapa 588 a 600.

## O que o mockup não decide

Campo, medida, filtro e interação são do modelo e do relatório. O desenho é **esquemático**: tipo,
título e proporção, com valores sintéticos. Na spec, nunca usar dado real de cliente.

Avisar quem aprova do que o desenho **não mostra**: tabela com muitas colunas ou texto longo ganha
rolagem horizontal no Power BI (o mockup divide a largura por igual e tudo parece caber), e o mapa
real pode trazer a legenda embaixo. Quebra por série só aparece se estiver em `series`.

## Entrega para quem monta o relatório

- Os arquivos da tabela acima, um conjunto por página, na pasta do painel.
- `id` = `<relatorio>-<nn>-<pagina>` em kebab-case; `pagina` igual ao `displayName` da página.
- `visual` de cada bloco com o `visualType` final; `nome` de bloco estável entre versões.
- Verificação aprovada, e registrado quem aprovou o PNG.
