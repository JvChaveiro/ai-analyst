# -*- coding: utf-8 -*-
"""Configuração central do relatório showcase/visual_gallery.

Registro de todas as páginas da galeria (ids, SVG de fundo, navegador,
altura e blocos brancos). Os geradores (make_svgs / make_pages /
build_visuals) leem daqui — página nova = entrada nova aqui.

Todos os arquivos gerados são UTF-8 SEM BOM (o Power BI Desktop rejeita
BOM em qualquer arquivo do projeto PBIP).
"""
from pathlib import Path

SHOWCASE = Path(__file__).resolve().parents[2]  # pasta showcase/
REPO = SHOWCASE.parent  # raiz do repositório
REPORT = SHOWCASE / "visual_gallery.Report"
SEMANTIC = SHOWCASE / "visual_gallery.SemanticModel"
PAGES_DIR = REPORT / "definition" / "pages"
RESOURCES = REPORT / "StaticResources" / "RegisteredResources"

PAGE_WIDTH = 1400

# ---------------------------------------------------------------------------
# Geometria dos blocos (x, y, w, h) — estilo da casa: margens 16, gaps 8, rx=8.
# Linhas base: r1 y=174, r2 y=482, r3 y=790 (altura 300/300/380 na fase 1).
# ---------------------------------------------------------------------------


def row(y, height, widths, gap=8, x0=16):
    """Divide a largura útil (1368) em blocos com os pesos dados."""
    total = 1368 - gap * (len(widths) - 1)
    soma = sum(widths)
    blocos, x = [], x0
    for w in widths:
        larg = round(total * w / soma, 2)
        blocos.append((round(x, 2), y, larg, height))
        x += larg + gap
    return blocos


# ---------------------------------------------------------------------------
# Registro das páginas, na ordem de navegação.
# blocks: lista de (x, y, w, h) dos blocos brancos do SVG (sem título/nav).
# visual_type "Tooltip" marca página de tooltip (oculta, sem SVG/nav).
# ---------------------------------------------------------------------------

R1_4 = row(174, 300, [1, 1, 1, 1])
R1_2 = row(174, 300, [1, 1])
R2_2 = row(482, 300, [1, 1])
R3_1 = row(790, 380, [1])

PAGES = [
    # --- fase 1 (entregue) --------------------------------------------------
    dict(id="aa4ead088fdfbf60b10e", name="Barras", svg="gallery_barras.svg",
         nav="90dddb50ef3c4f75f8a6", height=1210, blocks=R1_4 + R2_2 + R3_1),
    dict(id="b5a9c166986362acaaf8", name="Colunas", svg="gallery_colunas.svg",
         nav="ee0aed6b25ff8fab06c5", height=1210, blocks=R1_4 + R2_2 + R3_1),
    dict(id="431ea0e1c91ffd7c1249", name="Linhas", svg="gallery_linhas.svg",
         nav="d1f7698bae89afbd8cf5", height=1210, blocks=R1_2 + R2_2 + R3_1),
    dict(id="7ce62077613c88dfa60e", name="Área", svg="gallery_area.svg",
         nav="b7d77facda3035a2a7a2", height=1210, blocks=R1_2 + R2_2 + R3_1),
    dict(id="7e9510a66b05aa82154a", name="Combinado", svg="gallery_combinado.svg",
         nav="6490a38d1a26197fbb49", height=1210, blocks=R1_2 + R2_2 + R3_1),
    # --- fase 2 -------------------------------------------------------------
    dict(id="9de699b51ddcdf88b8c2", name="Parte-do-todo", svg="gallery_parte_do_todo.svg",
         nav="10457c064751564f7aef", height=1210,
         blocks=R1_2 + R2_2 + R3_1),
    dict(id="dbefc53acd63734c33d5", name="Dispersão", svg="gallery_dispersao.svg",
         nav="f6c57349bf72fa1f0743", height=1210,
         blocks=R1_2 + row(482, 688, [1])),
    dict(id="5a0b376d8854c4945237", name="Tabela & Matriz", svg="gallery_tabela_matriz.svg",
         nav="c09a24d755862d38662d", height=1210,
         blocks=R1_2 + R2_2 + R3_1),
    dict(id="3bb71242dd2de8a6915c", name="Mapas", svg="gallery_mapas.svg",
         nav="81498f2d5e89467014f2", height=1330,
         blocks=row(174, 560, [1]) + row(742, 560, [1])),
    dict(id="8dc31ba4ea0a1ab41a00", name="Cartões", svg="gallery_cartoes.svg",
         nav="b4364972e689fe234312", height=900,
         blocks=row(174, 98, [1, 1, 1, 1, 1]) + row(280, 98, [1, 1, 1, 1, 1])
         + row(386, 300, [1, 1]) + row(694, 174, [1])),
    dict(id="8dfe6bc80c17da1ccee7", name="Filtros", svg="gallery_filtros.svg",
         nav="971bd2ed42df228c5727", height=1210,
         blocks=row(174, 300, [1, 2]) + row(482, 300, [1, 2]) + row(790, 380, [1, 2])),
    dict(id="000aef7f603e966ea52e", name="Botões, Texto & Imagem", svg="gallery_botoes.svg",
         nav="9952b2122a0694b38bcc", height=1000,
         blocks=row(174, 300, [1, 1]) + row(482, 486, [1, 1])),
    dict(id="c8896e55d9f25f12c476", name="Formatação condicional", svg="gallery_form_condicional.svg",
         nav="ab94e086b04710667f91", height=1210,
         blocks=row(174, 300, [1, 1, 1]) + R2_2 + R3_1),
    dict(id="fd88f84ef3186a649b62", name="Tooltips", svg="gallery_tooltips.svg",
         nav="5010684dacdc4626cc1d", height=900,
         blocks=R1_2 + R2_2),
    dict(id="02cbd97ecfb65417108d", name="Análise e tendência", svg="gallery_analise.svg",
         nav="5663d14303f61ed109e1", height=1210,
         blocks=R1_2 + R2_2 + R3_1),
    dict(id="d89ae5f125fcb326ad9c", name="Alternância de visões", svg="gallery_alternancia.svg",
         nav="89b140683c6eb11ded00", height=1210,
         blocks=row(174, 380, [1]) + row(562, 380, [1]) + row(950, 228, [1])),
    # --- página de tooltip customizada (oculta, sem SVG/nav) -----------------
    dict(id="8955c3ee2e5d5e41007e", name="tltp_sales", svg=None, nav=None,
         height=320, width=480, page_type="Tooltip", hidden=True, blocks=[]),
]

PAGE_BY_NAME = {p["name"]: p for p in PAGES}


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}
