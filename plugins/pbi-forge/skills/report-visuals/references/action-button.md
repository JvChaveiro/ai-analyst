# Skill: Botão de Ação (actionButton) no Power BI (PBIP)

Cria um `actionButton` com ícone + texto, no estilo da casa: ícone customizado (SVG) à esquerda,
texto à direita, sem contorno nem cabeçalho.

## Quando usar

- Botão "Limpar filtros" (`ClearAllSlicers`).
- Botão de navegação entre páginas (`PageNavigation`).
- Botão que ativa um bookmark (`Bookmark`).

As três variantes só diferem em `visualContainerObjects.visualLink`: `type: 'ClearAllSlicers'`;
`'PageNavigation'` + `navigationSection: <id da página>`; `'Bookmark'` + `bookmark: <id>`; todas com
`show`, `showDefaultTooltip` e `tooltip`. `howCreated: 'InsertVisualButton'`. Ícone: `icon` com
`shapeType: 'custom'` + imagem registrada (`selector.id: 'default'`) + segunda entrada `show: true`;
texto: `text` com `show` + entrada `default` com texto e cor.

## Estilo do botão

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Ícone à esquerda e texto à direita, sem contorno/header/tooltip, padding 0; `icon.placement: 'custom'`,
`iconSize 15`, `leftMargin 14`; texto 9pt alinhado à direita; tamanho 28 × 99. "Limpar filtros" no
canto superior direito, com texto e ícone na cor de erro (`#F04438`).

Registro: 2026-08 · observado, sem reprodução

## Pré-requisitos

- Um ícone SVG registrado em `StaticResources/RegisteredResources/` (ver seção 6 de
  `pbip-conventions.md` para como registrar um recurso).
- Para `PageNavigation`: o id/nome da página de destino.
- Para `Bookmark`: o id do bookmark de destino (ver `pbip-conventions.md` §10.B).

## Tokens

| Token | Descrição |
|---|---|
| `<ICON_FILE_NAME>` | nome amigável do SVG (ex.: `'clear-filter-x-red.svg'`) |
| `<ICON_REGISTERED_ITEM_NAME>` | nome do arquivo já registrado em `RegisteredResources` |
| `<BUTTON_TEXT>` | texto do botão (ex.: `'Limpar filtros'`) |
| `<BUTTON_TEXT_COLOR>` | cor do texto (hex) |
| `<TARGET_PAGE_NAME>` | (só `page-navigation`) id da página de destino |
| `<TARGET_BOOKMARK_NAME>` | (só `bookmark`) id do bookmark de destino |
| `<TOOLTIP_TEXT>` | texto do tooltip do botão |

## Templates

- `../templates/action-button/action-button-clear-filters.json` — `visualLink.type: 'ClearAllSlicers'`.
- `../templates/action-button/action-button-page-navigation.json` — `visualLink.type: 'PageNavigation'`.
- `../templates/action-button/action-button-bookmark.json` — `visualLink.type: 'Bookmark'`.

## Ordem de criação

1. Escolher o template pelo tipo de ação.
2. Substituir os tokens (ícone, texto, destino, posição — ver `pbip-conventions.md` seção 4).
3. Registrar o ícone SVG em `RegisteredResources` (seção 6 de `pbip-conventions.md`) se ainda
   não existir.
4. Se o botão precisa ficar oculto/visível conforme interações de outros visuais, adicionar
   `visualInteractions`/`NoFilter` (seção 12 de `pbip-conventions.md`) — **obrigatório** para
   `ClearAllSlicers` e para botões ligados a field parameter, senão o relatório quebra ao
   renderizar.
5. Testar numa cópia do template `${CLAUDE_PLUGIN_ROOT}/templates/blank-report/`, abrir no Power BI Desktop, conferir clique.

## Relacionado

- `pbip-conventions.md` §10.B (bookmark navigator) e `pbip-conventions.md` §12 (interações/`NoFilter`).
- `pbi-forge:report-layout` para posicionar o botão.

## Armadilhas conhecidas

- **Tema Fluent 2: o estado selecionado do botão aumenta o texto.** Sintoma: num alternador de
  visões por bookmark, o rótulo do botão selecionado passa a não caber ou pula. Causa: com base theme
  Fluent 2 o estado selecionado aumenta o tamanho do texto. Correção: fixar no visual o tamanho e as
  margens do texto em **todos** os estados e dar largura suficiente ao botão. Vale também para o
  `advancedSlicerVisual` ([advanced-slicer.md](advanced-slicer.md)).

  Registro: 2026-10 · observado, sem reprodução
