# Habilidade: Imagem (image) no Power BI (PBIP)

## Objetivo
Adicionar um visual de imagem (`image`) a uma página já existente de um relatório PBIP — logo, ilustração ou ícone estático — com o arquivo registrado nos recursos do relatório.

## Registro do arquivo (obrigatório — 3 lugares)

A mesma mecânica do fundo de página (seção 6 do `pbip-conventions.md`):

1. **Arquivo** em `Report/StaticResources/RegisteredResources/` (SVG ou PNG).
2. **`report.json`** — item em `resourcePackages` → `RegisteredResources` → `items`
   com `name`/`path` = nome do arquivo e `type: "Image"`.
3. **`visual.json`** — o `ItemName` do `ResourcePackageItem` = o mesmo nome do arquivo.

⚠️ Arquivos copiados de fora devem ser **UTF-8 sem BOM** (SVG) — o Desktop rejeita
BOM em qualquer arquivo do projeto. Ao salvar, o Desktop pode re-registrar o arquivo
com sufixo numérico no nome — normal.

No visual `image` a propriedade é `objects.image[0].properties.sourceFile.image{name, url, scaling}`
(no `cardVisual` é `image.image`); `scaling` é `Normal|Fit|Fill`; `lockAspect.show: true`; padding 0;
header desligado.

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<IMAGE_ITEM_NAME>` | Nome do arquivo registrado em RegisteredResources | `logo.svg` |
| `<IMAGE_DISPLAY_NAME>` | Nome de exibição da imagem | `logo.svg` |
| `<IMAGE_SCALING>` | Ajuste: `Normal` (original), `Fit` (cabe inteira) ou `Fill` (preenche) | `Fit` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `47f7ff1c16f4c627509c` |
| `<VISUAL_X>` / `<VISUAL_Y>` | Posição na página | `16` / `174` |
| `<VISUAL_HEIGHT>` / `<VISUAL_WIDTH>` | Tamanho em pixels | `120` / `320` |

## Imagem como botão (opcional)

Para a imagem navegar ao clique, adicionar `visualLink` em `visualContainerObjects`
(`type: 'PageNavigation'` + `navigationSection` com o id da página de destino) — e
estados `hover`/`press` como entradas extras em `objects.image` com
`selector: {"id": "hover"}` / `{"id": "press"}`. Para botões de verdade, prefira o
reference [action-button.md](action-button.md).

## Informativo (i): imagem com tooltip

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Um ícone SVG (`image`) com `visualLink` cujo `tooltip` é texto serve de **informativo (i)**, opção
ao "?" nativo ([help-tooltip.md](help-tooltip.md)). O texto fica em
`visualContainerObjects.visualLink[0].properties.tooltip` como literal ou como medida de texto (DAX
com `UNICHAR(10)` para quebra de linha). Para saber a qual visual o (i) se refere, o pipeline de
documentação o associa ao visual cujo retângulo contém o centro da imagem (o menor, se vários), e
em último caso ao de menor distância centro-a-centro.

Registro: 2026-09 · observado, sem reprodução

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

## Validação

- Imagem renderiza com o scaling escolhido, sem padding e sem header
- `lockAspect` ligado — redimensionar mantém a proporção
- Sem item órfão: os 3 pontos de registro com o mesmo nome de arquivo

## Armadilhas conhecidas

- **Foto em URL que exige login não é exibível.** O visual de imagem precisa de URL acessível sem a
  sessão do aplicativo de origem (ex.: storage privado).

  Registro: 2026-11 · observado, sem reprodução
