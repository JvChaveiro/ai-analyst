# Aplicar o fundo e os visuais num relatório PBIP (PBIR)

Antes de editar: Desktop fechado, ou aberto com o projeto salvo. Ele regrava os arquivos com o que
tem em memória. Editar JSON por parse/serialize, nunca por regex.

## 1. Fundo: três lugares precisam combinar

Estrutura completa: `${CLAUDE_PLUGIN_ROOT}/conventions/pbip-conventions.md`, seção 6.

1. **Arquivo:** copiar `<id>.fundo.svg` para `<relatorio>.Report/StaticResources/RegisteredResources/`.
2. **`definition/report.json`:** em `resourcePackages` → pacote `RegisteredResources` → `items`, um
   item `{"name": "<arquivo>", "path": "<arquivo>", "type": "Image"}`.
3. **`definition/pages/<pagina>/page.json`:** `width` e `height` iguais aos do `blocos.json`, e o
   fundo em `objects.background`:

```json
"background": [{"properties": {"image": {"image": {
  "name": {"expr": {"Literal": {"Value": "'<rotulo>.svg'"}}},
  "url": {"expr": {"ResourcePackageItem": {
    "PackageName": "RegisteredResources", "PackageType": 1, "ItemName": "<arquivo>"}}},
  "scaling": {"expr": {"Literal": {"Value": "'Fit'"}}}
}}}}]
```

- **`scaling` é `'Fit'`**, que na tela do Desktop aparece como **Stretch** (o nome engana). Com
  `'Normal'` ou `'Fill'` o Desktop desenhou o fundo de 1,6 a 8 px acima dos visuais, mesmo com a
  `position` exata.
- `displayOption: "FitToWidth"` serve a página longa: ajusta à largura e rola na vertical.
- Ao salvar, o Desktop pode registrar o arquivo de novo com um código no nome. É normal.
- `ItemName` que aponta para arquivo inexistente faz o Desktop recusar o projeto com uma mensagem
  que não fala de imagem (*"Model validation failed. A composite model cannot be used..."*). Se ela
  aparecer logo depois de trocar o fundo, conferir o nome do arquivo antes de mexer no modelo.

Registro: 2026-12 · observado, sem reprodução

## 2. Visuais: a posição sai do `blocos.json`

- `position.x/y/width/height` de cada `visual.json` = a linha do bloco.
- Visual dentro de grupo (`parentGroupName`): a `position` é relativa ao grupo. Subtrair a origem
  do grupo. Ex.: bloco em (785, 1138) e grupo em (24, 202) → filho em (761, 936).
- `cabecalho` e `filtros` não são visuais únicos: o cabeçalho recebe a caixa de texto do título e o
  navegador de páginas; a faixa de filtros recebe um slicer por campo, dividindo a largura.
- `composto` recebe vários visuais dentro da mesma área.
- **Coordenada sai do SVG ou do `blocos.json`, nunca medida num PNG.** O PNG é para aparência.

## 3. Relatório que já existe

Trocar só o SVG não basta: os visuais continuam nas posições do fundo antigo. Reposicionar tudo e
remover ajustes manuais de poucos pixels feitos para compensar o `'Normal'`. Se o fundo antigo
trazia o título desenhado (exportação do Figma converte texto em `<path>`), ele some na troca:
criar uma caixa de texto no cabeçalho.

`${CLAUDE_PLUGIN_ROOT}/skills/report-mockup/scripts/extract_svg_blocks.py <fundo.svg>` lista os blocos de qualquer fundo, inclusive exportado do Figma,
e serve para converter um layout antigo em spec.
