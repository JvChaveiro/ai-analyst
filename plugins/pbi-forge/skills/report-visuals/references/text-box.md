# Habilidade: Caixa de Texto (textbox) no Power BI (PBIP)

## Objetivo
Adicionar uma caixa de texto (`textbox`) a uma página já existente de um relatório PBIP, com texto rico (parágrafos, negrito, tamanhos e cores) no padrão tipográfico do estilo da casa.

## Estrutura do texto

O conteúdo fica em `visual.objects.general[0].properties.paragraphs` — uma lista de
parágrafos; cada parágrafo tem `textRuns` (trechos com estilo próprio) e alinhamento:

```json
"paragraphs": [
  {
    "textRuns": [
      { "value": "Trecho normal " },
      { "value": "trecho em negrito", "textStyle": { "fontWeight": "bold" } },
      { "value": " e um link", "url": "https://..." }
    ],
    "horizontalTextAlignment": "left"
  }
]
```

Propriedades de `textStyle`: `fontWeight` (`bold`), `fontStyle` (`italic`),
`textDecoration` (`underline`), `fontSize` (`"11pt"` — string com `pt`), `color`
(hex), `fontFamily`.

**`url` fica no próprio `textRun`, ao lado de `value`** — não dentro de `textStyle`. Vale para
qualquer trecho clicável, inclusive `mailto:`. Escrito dentro de `textStyle`, o link não funciona.

Registro: 2026-11 · testado no Desktop

## Padrão tipográfico

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

| Uso | Estilo |
|---|---|
| Título do bloco de texto | `bold`, `14pt`, `#242424` |
| Corpo | `11pt`, `#707070` |
| Destaques no corpo | `bold`, mesma cor do corpo |

O template traz um parágrafo de título + um de corpo. Adicionar/remover parágrafos
conforme o conteúdo. Um parágrafo vazio (`textRuns: [{"value": ""}]`) vira uma linha
em branco.

## Tokens

| Token | Descrição | Exemplo |
|-------|-----------|---------|
| `<TITLE_TEXT>` | Texto do primeiro parágrafo (título) | `Sobre esta página` |
| `<BODY_TEXT>` | Texto do parágrafo de corpo | `Os visuais abaixo demonstram...` |
| `<VISUAL_NAME>` | ID hex de 20 chars — nome da pasta em `visuals/` | `2707b8b238a5e8387798` |
| `<VISUAL_X>` / `<VISUAL_Y>` | Posição na página | `16` / `174` |
| `<VISUAL_HEIGHT>` / `<VISUAL_WIDTH>` | Tamanho em pixels | `300` / `680` |

> A caixa de texto **não tem query** — não filtra nem é filtrada. `visualHeader`
> oculto no template (caixa de texto não precisa de header icons).
> ⚠️ Texto com apóstrofo: escapar como nos demais literais JSON do PBIR.

## Arquivo a criar

```
<PROJECT>.Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json
```

## Validação

- Texto renderiza com os estilos (negrito/tamanho/cor) de cada `textRun`
- Sem fundo e sem header — só o texto sobre o bloco branco do SVG
- Conferir o alinhamento fino também no destino final (Serviço/*Embedded*): a fonte renderiza com
  métrica diferente fora do Desktop (ver `SKILL.md`, "Armadilhas transversais")
