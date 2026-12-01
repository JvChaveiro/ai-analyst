# Avisos de terceiros

Este repositório inclui material de terceiros sob as licenças abaixo.

## Tabler Icons

Os ícones SVG da galeria (`showcase/visual_gallery.Report/StaticResources/RegisteredResources/icon_*.svg`)
vêm do [Tabler Icons](https://tabler.io/icons), pacote npm `@tabler/icons`, versão fixa `3.34.1`
(estilo `outline`), obtidos por `https://cdn.jsdelivr.net/npm/@tabler/icons@<versão>/icons/outline/<nome>.svg`.

| Arquivo da galeria | Ícone Tabler |
|---|---|
| `icon_list.svg` | `list` |
| `icon_arrow.svg` | `arrow-right` |
| `icon_clock.svg` | `clock` |
| `icon_check.svg` | `check` |
| `icon_x.svg` | `x` |

Alteração feita: `stroke="currentColor"` trocado por `stroke="#424242"` (o Power BI não resolve
`currentColor`). O restante do arquivo é o original.

Licença (MIT), copiada do pacote:

```
MIT License

Copyright (c) 2020-2024 Paweł Kuna

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Schema de tema do Power BI (Microsoft)

O arquivo `plugins/pbi-forge/themes/reportThemeSchema-2.156.json` é uma cópia, sem alteração, do
schema público de tema de relatório do Power BI, publicado pela Microsoft no repositório
`microsoft/powerbi-desktop-samples` (pasta do schema de tema). Serve de referência de propriedades
por visual e não deve ser editado.

Licença (MIT), conforme o repositório de origem:

```
MIT License

Copyright (c) Microsoft Corporation.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
