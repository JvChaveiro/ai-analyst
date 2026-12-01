# showcase — galeria de visuais

`visual_gallery.pbip` é um relatório Power BI (PBIP/PBIR) com **dados 100% sintéticos** (vendas/varejo
genérico, sem fonte externa nem credencial) e uma página por família de visual. Serve como:

- **banco de provas** do tema `default_theme` e dos templates da skill `report-visuals`: cada visual
  é gerado a partir de `plugins/pbi-forge/skills/report-visuals/templates/`, então mudança de tema ou
  de template se testa aqui antes de ir a um relatório real;
- **portfólio** do que o estilo da casa produz.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

A galeria sintética não carrega dado de cliente, por isso pode ser versionada; o que aparece nela é o
estilo da casa, e um cliente com convenção própria troca o tema e os estilos de componente.

## Conteúdo

17 páginas e 114 visuais (16 páginas visíveis, cada uma com navegador de páginas, e uma página de
tooltip oculta):

| Página | Mostra |
|---|---|
| Barras, Colunas, Linhas, Área, Combinado | gráficos básicos, empilhados, 100%, com e sem rótulos, small multiples |
| Parte-do-todo, Dispersão | pizza, rosca, mapa de árvore, funil, dispersão e bolhas |
| Tabela & Matriz | tabela simples, com status colorido, matriz |
| Mapas | Azure Map por geocodificação e por latitude/longitude |
| Cartões | cartão simples, com referência, cartão de múltiplas linhas |
| Filtros | segmentação suspensa, lista, avançada (field parameter) e entre datas |
| Botões, Texto & Imagem | botões de ação (limpar filtros, página, bookmark), caixa de texto, imagem |
| Formatação condicional | gradiente, regras por faixa, cor por medida, data bars |
| Tooltips | tooltip do tema, campos extras, tooltip de ajuda, tooltip de página |
| Análise e tendência | tendência, média, mín/máx, linha constante, previsão |
| Alternância de visões | field parameter, grupo de cálculo e bookmark navigator |
| tltp_sales (oculta) | página de tooltip 480 × 320 |

O modelo (`visual_gallery.SemanticModel`) tem `dim_date`, `dim_product`, `dim_region`,
`dim_location` e `fact_sales` (partições M `#table` com linhas literais), a tabela de medidas
`measure`, o grupo de cálculo `product_selector` e o field parameter `sup_dimension`.

## Abrir

Abra `visual_gallery.pbip` no Power BI Desktop. Os dados já estão no arquivo: não há atualização
nem credencial. O mapa precisa de acesso à internet (Azure Maps).

## Regerar

Os scripts ficam em [`scripts/`](scripts/). Ordem completa (a partir de `scripts/gallery_builder/`,
com `python`, não `python -I`: os scripts importam os módulos da própria pasta):

```bash
python ../generate_gallery_data/generate_gallery_data.py   # tabelas TMDL
python make_project.py   # .pbip, .platform, report.json, bookmarks, tema
python make_svgs.py      # fundos SVG e imagem de exemplo
python make_pages.py     # page.json + navegador + pages.json
python build_visuals.py  # visuais (todos os specs)
python apply_interactions.py
python audit.py          # exit 1 se houver problema
```

Os scripts não sobrescrevem o que já existe (o Desktop pode ter normalizado o arquivo); `--force`
regera. Depois de regenerar, reabra o projeto e atualize no Desktop.

## Ícones

`icon_*.svg` vêm do [Tabler Icons](https://tabler.io/icons) (MIT), versão fixa `3.34.1`; a licença
está em [`../THIRD_PARTY_NOTICES.md`](../THIRD_PARTY_NOTICES.md).

## Testes

```bash
python -m pytest showcase/tests
```
