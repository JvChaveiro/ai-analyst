
# Habilidade: Help Tooltip em Visuais Power BI (PBIP)

## Objetivo

Configurar o texto do tooltip de ajuda que aparece ao usuário ao clicar no ícone "?" no cabeçalho de um visual PBIP.

O `default_theme` define as cores e fontes do `visualHeaderTooltip` globalmente. **O que ele não faz é habilitar o botão:** o tema tem `showTooltipButton: false` no `visualHeader` global (o padrão do wildcard falha para o lado silencioso: ligado em tudo, o "?" apareceria em todo visual decorativo) — quem liga são os visuais de dado, um por um. Nos gráficos, portanto, o `text` basta. **Em `slicer`, não basta** — ver [Slicer](#slicer-o-text-não-basta) abaixo.

## Pré-requisitos

- Projeto PBIP com a estrutura `Report/definition/pages/<PAGE_ID>/visuals/<VISUAL_NAME>/visual.json`
- Título do visual alvo já conhecido (ou a ser buscado)

## Localizar o visual correto

Quando o usuário informar o nome/título do visual:

1. Use `Grep` para buscar o título exato dentro dos arquivos `visual.json` da página:
   ```
   Grep pattern: "<título do visual>"
   path: <caminho da página>/visuals
   output_mode: files_with_matches
   ```
2. Se houver mais de um resultado, verifique o `visualType` de cada arquivo para distinguir o tipo correto.

## Verificar e atualizar o `$schema`

A versão do container **não** governa quais objetos de formatação existem (isso vem das *capabilities* do visual), mas o validador do schema do container recusa propriedade posterior à versão declarada. Os templates de gráfico (container 2.7.0) já trazem o bloco `visualHeaderTooltip`.

> ⚠ **conferir no Desktop — versão mínima.** Uma fonte diz que `visualHeaderTooltip` exige container **2.9.0** ou superior; os templates em 2.7.0 já trazem o bloco. Nenhuma tem prova de render. Regra prática até conferir: ao inserir o bloco, se o `validate` acusar propriedade desconhecida, subir o `$schema` do visual para o do Desktop (≥ 2.9.0):
> ```
> de: ".../visualContainer/2.X.0/schema.json"
> para: ".../visualContainer/2.9.0/schema.json"
> ```
> Se não acusar, não altere o `$schema`.

## Caso 1 — `visualHeaderTooltip` ainda não existe em `visualContainerObjects`

Localize o fechamento do último bloco existente em `visualContainerObjects` e insira o bloco `visualHeaderTooltip` após ele, antes do `}` que fecha `visualContainerObjects`.

Use `Grep` para localizar a linha exata do último bloco (normalmente `"general"`) dentro do arquivo, depois leia o trecho para confirmar onde termina e onde começa o fechamento de `visualContainerObjects`.

**Bloco a inserir:**

```json
"visualHeaderTooltip": [
  {
    "properties": {
      "text": {
        "expr": {
          "Literal": {
            "Value": "'<TEXTO_DO_TOOLTIP>'"
          }
        }
      }
    }
  }
]
```

> Substitua `<TEXTO_DO_TOOLTIP>` pelo texto fornecido pelo usuário. O texto deve estar entre aspas simples dentro da string JSON: `"'Texto aqui.'"`.

**Padrão de edição — adicionar após o último bloco existente:**

```
old_string:
      "general": [
        {
          "properties": {
            "keepLayerOrder": {
              ...
            }
          }
        }
      ]
    },

new_string:
      "general": [
        {
          "properties": {
            "keepLayerOrder": {
              ...
            }
          }
        }
      ],
      "visualHeaderTooltip": [
        {
          "properties": {
            "text": {
              "expr": {
                "Literal": {
                  "Value": "'<TEXTO_DO_TOOLTIP>'"
                }
              }
            }
          }
        }
      ]
    },
```

## Caso 2 — `visualHeaderTooltip` já existe (atualizar o texto)

Localize a propriedade `"text"` dentro de `"visualHeaderTooltip"` e substitua apenas o valor:

```
old_string:
            "text": {
              "expr": {
                "Literal": {
                  "Value": "'<texto anterior>'"
                }
              }
            }

new_string:
            "text": {
              "expr": {
                "Literal": {
                  "Value": "'<TEXTO_DO_TOOLTIP>'"
                }
              }
            }
```

## Slicer: o `text` não basta

O tema desliga o cabeçalho de visual nos slicers (`slicer.*.visualHeader.show: false`), e o ícone "?" **não aparece** sem ele. A Microsoft documenta o pré-requisito: *"The **Help tooltip** icon appears only when **Header icons** are turned on and the visual header is visible"* ([Learn — Add Help tooltips to visuals](https://learn.microsoft.com/en-us/power-bi/visuals/power-bi-visualization-help-tooltips)).

Ligar o cabeçalho, porém, traz os outros ícones junto. O bloco abaixo é o **mínimo verificado no Serviço** — cinco propriedades que deixam só o "?":

```json
"visualHeader": [
  {
    "properties": {
      "show":                        { "expr": { "Literal": { "Value": "true"  } } },
      "showTooltipButton":           { "expr": { "Literal": { "Value": "true"  } } },
      "showFilterRestatementButton": { "expr": { "Literal": { "Value": "false" } } },
      "showFocusModeButton":         { "expr": { "Literal": { "Value": "false" } } },
      "showOptionsMenu":             { "expr": { "Literal": { "Value": "false" } } }
    }
  }
]
```

- **Só esses três `false`.** O Desktop, ao desligar os ícones pela UI, grava **16** propriedades; treze delas não têm ícone em slicer e são lixo de formatação. Medido por diferença: com os 16, sobram "?" e a borracha; com os 3, o resultado é idêntico.
- **Regra por instância, não de tema.** Vale só para o slicer que ganhou explicação — a maioria não tem. Não subir isso para o `default_theme`.
- **A borracha (*clear selections*) não tem como sair.** É do *slicer header* (`objects.header.show`, que é o que usamos como rótulo) e o schema de tema `2.156` não expõe propriedade nenhuma para ela — a única coisa com esse nome é `clearAllSlicers`, e como `shapeType` de botão.
- **Só no hover, e só em leitura.** O "?" aparece ao passar o mouse; e o Learn avisa que *"Toggle visibility for header icons doesn't change the editing experience"* — no Desktop os ícones continuam todos visíveis. **Conferir sempre no Serviço, em modo de leitura**, nunca em edição: o conjunto de ícones difere entre editar e consumir. Se aparecerem copiar ou comentário, acrescentar `showCopyVisualImageButton` e `showCommentButton` — e só eles.

Registro: 2026-09 · testado no Desktop (conferido no Serviço, em modo de leitura).

## Tokens

| Token | Descrição | Exemplo |
|---|---|---|
| `<TÍTULO_DO_VISUAL>` | Título exato do visual como aparece no relatório | `Vendas por Período` |
| `<TEXTO_DO_TOOLTIP>` | Texto explicativo fornecido pelo usuário | `Soma das vendas do período selecionado...` |
| `<PAGE_ID>` | ID hexadecimal da página no relatório | `da84bd600020d0321378` |

## O que NÃO fazer

- Não hardcodar cores no bloco `visualHeaderTooltip` — o `default_theme` já define `titleFontColor`, `fontFamily` e `italic` globalmente; sobrescrever cria inconsistência.
- Em gráfico, não mexer no `visualHeader` — o template do visual já grava `showTooltipButton: true`. Só o `text` é necessário. **Em slicer é o oposto:** sem o bloco de cinco propriedades da seção [Slicer](#slicer-o-text-não-basta), o `text` não produz ícone nenhum.
- Não desligar os 16 ícones que o Desktop grava — em slicer, três bastam (§ Slicer). Em gráfico, decidir caso a caso pelo que aparece **em leitura no Serviço**.
- Não alterar nenhuma outra propriedade do visual além do `$schema` (quando necessário) e a adição/atualização do bloco de tooltip.
- Não adicionar os blocos dentro de `visual.objects` — eles pertencem exclusivamente a `visualContainerObjects`.
- Não modificar o `visualType` nem as queries do visual.

## Texto do tooltip é conteúdo

O tema não carrega texto. Uma frase por visual escrita à mão cria uma segunda fonte da mesma
informação que a documentação do painel já produz, e diverge no primeiro ajuste: se o texto entrar,
derivá-lo da documentação. Ligar o "?" sem texto entrega um balão vazio.

## Informativo (i) como opção

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Além do "?" nativo, o padrão da casa aceita o **informativo (i)**: um visual `image` (ícone SVG) com
`visualLink` cujo `tooltip` é texto (literal ou medida). Os dois são opções; o pipeline de
documentação lê os dois. Ver [image.md](image.md).

Registro: 2026-09 · observado, sem reprodução
