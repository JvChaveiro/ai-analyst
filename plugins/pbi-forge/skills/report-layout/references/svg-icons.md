# Ícones em SVG no Power BI

Como preparar e usar ícones SVG (e fundos) em relatório. O Power BI consome SVG **como imagem**:
não há CSS de quem usa nem cor herdada.

## 1. `currentColor` vira preto

- **Regra:** escreva a cor no próprio arquivo, com o hex da paleta do tema.
- **Sintoma:** o ícone de uma biblioteca web aparece preto no relatório.
- **Causa:** `fill="currentColor"` / `stroke="currentColor"` herdam a cor do CSS; o Power BI trata o
  SVG como imagem e não resolve a herança.
- **Correção:** trocar `currentColor` pelo hex da paleta (`themes/default_theme.json`) antes de
  registrar o recurso. O mesmo vale para ícone de cartão e fundo.

Registro: 2026-11 · observado, sem reprodução

## 2. Canvas único por família

- **Regra:** todos os ícones de uma família usam a mesma moldura de exportação e a mesma margem
  interna.
- **Porquê:** o Power BI escala a imagem para a área do visual, então o número do `viewBox` não muda
  o tamanho na tela. O que importa é o peso visual quando escalados ao mesmo tamanho; molduras
  diferentes dão pesos diferentes.

Registro: 2026-11 · observado, sem reprodução

## 3. Tabler Icons (MIT) como acervo

- Acervo recomendado: [Tabler Icons](https://tabler.io/icons), licença MIT. Canvas 24×24,
  `stroke-width` 1.5, `stroke-linecap` e `stroke-linejoin` `round`.
- Baixe de uma **versão fixa** (CDN `jsdelivr`, pacote `@tabler/icons`) e registre a licença e a
  atribuição no `THIRD_PARTY_NOTICES.md` do repositório.
- Recolorir para o Power BI: trocar `currentColor` pelo hex da paleta (seção 1).
- Não copie ícone de origem desconhecida ou de biblioteca proprietária de outra equipe.

## 4. SVG estático × medida DAX (data URI)

Duas técnicas válidas, escolhidas caso a caso (ver também `pbip-conventions.md` §16):

| | SVG estático | Medida DAX com data URI |
|---|---|---|
| Onde mora | arquivo em `StaticResources/RegisteredResources/`, registrado no `resourcePackages` do `report.json` e referenciado por `ResourcePackageItem` | medida que devolve `data:image/svg+xml;utf8,<svg…>`; o objeto `image` do visual usa `imageType: 'imageData'` apontando para a medida |
| Quando | ícone fixo, reaproveitado em vários visuais | ícone que muda com o dado (semáforo, seta de tendência) ou quando não se quer registrar arquivo |
| Custo | exportar, salvar e registrar o arquivo | ágil: o SVG vai colado na medida |

Não há local oficial para guardar os SVGs; padronize uma pasta plana com nome em kebab-case, em que o
nome da biblioteca de origem fica dentro do nome registrado (um `grep` acha quem usa cada ícone).

Registro: 2026-08 · observado, sem reprodução

## 5. Esticar o fundo do Figma sem reexportar

Receita completa em `figma-svg-background.md` §7: editar só `width`/`height`/`viewBox` do `<svg>` e
as alturas dos retângulos afetados. Não escale o SVG (distorce o texto, que é `path`).

## 6. Transformar o SVG quando o controle real é maior que o desenho

Quando o controle do Power BI (por exemplo, o slicer) é maior que o bloco desenhado, cresça a faixa
no SVG e desça tudo que vem abaixo pelo acumulado. Receita em `figma-svg-background.md` §8.

## 7. Lint antes de um SVG entrar no acervo

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Confira, antes de registrar:

- nome em kebab-case, com sufixo de estilo quando houver (`-filled`, `-outline`);
- canvas da família (seção 2);
- cor da paleta, sem `currentColor` (seção 1);
- sem BOM e sem raster embutido;
- sem `<text>` (texto vira `path`, ou o ícone perde a fonte no Power BI).

Nome do asset carrega papel ou cor, não o hex: mudou o tema, regenere.

Registro: 2026-11 · observado, sem reprodução
