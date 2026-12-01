# -*- coding: utf-8 -*-
"""Especificações e construção dos visuais das páginas da galeria.

Cada spec aponta para a pasta do visual em
`plugins/pbi-forge/skills/report-visuals/templates/<visual>/` (ex.: `bar-chart`).

Idempotente: visuais já existentes no disco são mantidos (use --force
para regenerar tudo). Specs novos = entradas novas em SPECS.
"""
import sys

from builder import build_group, build_tokens, build_wells, col, meas, sort_by
from gallery_config import PAGE_BY_NAME, lit

# --- campos do modelo ---------------------------------------------------------
CATEGORY = lambda active=True: col("dim_product", "category", "Categoria", active)
REGIAO = lambda active=True: col("dim_region", "region", "Região", active)
ANO = lambda: col("dim_date", "year", "Ano")
MES = lambda active=True: col("dim_date", "month_name", "Mês", active)
TRI = lambda active=True: col("dim_date", "quarter", "Trimestre", active)
DATA = lambda active=True: col("dim_date", "date", "Data", active)

SORT_MES = sort_by(MES(), "Ascending")
SORT_TRI = sort_by(TRI(), "Ascending")
SORT_DATA = sort_by(DATA(), "Ascending")
SORT_VOL = sort_by(meas("Quantidade"), "Descending")
SORT_FAT = sort_by(meas("Receita"), "Descending")

SPECS = []


def objs(doc):
    """`visual.objects` do documento (cria se o template não trouxer)."""
    return doc["visual"].setdefault("objects", {})


def blocks(page_name):
    return PAGE_BY_NAME[page_name]["blocks"]


def add(page_name, skill, pos, title=None, subtitle=None, wells=None, sort=None,
        mode="wells", **kw):
    SPECS.append(dict(page=PAGE_BY_NAME[page_name]["id"], skill=skill, pos=pos,
                      title=title, subtitle=subtitle, wells=wells, sort=sort,
                      mode=mode, **kw))


# ==============================================================================
# BLOCO 1 — barras, colunas, linhas, área e combinado
# ==============================================================================

B = blocks("Barras")
add("Barras", "bar-chart", B[0], "Quantidade", "por Categoria",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="06f0a58ad83083e75921", z=1000, tab=1)
add("Barras", "stacked-bar-chart", B[1], "Quantidade", "por Categoria e Ano",
    {"Category": [CATEGORY()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="48d96ad47af706d1d333", z=1001, tab=2)
add("Barras", "bar-chart", B[2], "Quantidade", "por Categoria e Ano — clusterizado",
    {"Category": [CATEGORY()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_VOL,
    labels_off=True, id="5ede6865e61202c6d10c", z=1002, tab=3)
add("Barras", "100-stacked-bar-chart", B[3], "Quantidade", "por Categoria e Ano — 100%",
    {"Category": [CATEGORY()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="e22d8ea4909234609637", z=1003, tab=4)
add("Barras", "stacked-bar-chart", B[4], "Receita", "por Região e Categoria",
    {"Category": [REGIAO()], "Series": [CATEGORY(False)], "Y": [meas("Receita")]},
    SORT_FAT, id="84694fa0be29f3081b2f", z=1004, tab=5)
add("Barras", "bar-chart", B[5], "Receita", "por Região — sem rótulos de dados",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True, id="f5f98aa3b100db6cbbb6", z=1005, tab=6)
add("Barras", "stacked-bar-chart", B[6], "Quantidade", "por Categoria e Região",
    {"Category": [CATEGORY()], "Series": [REGIAO(False)], "Y": [meas("Quantidade")]},
    SORT_VOL, id="5c64167bf877942fc5d9", z=1006, tab=7)

C = blocks("Colunas")
add("Colunas", "column-chart", C[0], "Quantidade", "por Categoria",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="d9b6eefff0d9c93bd0bb", z=1000, tab=1)
add("Colunas", "stacked-column-chart", C[1], "Quantidade", "por Categoria e Ano",
    {"Category": [CATEGORY()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="b9b0fcccdd8896b1abb9", z=1001, tab=2)
add("Colunas", "100-stacked-column-chart", C[2], "Quantidade", "por Categoria e Ano — 100%",
    {"Category": [CATEGORY()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="13cbf7120e382a7ae17e", z=1002, tab=3)
add("Colunas", "column-chart", C[3], "Receita", "por Trimestre e Ano",
    {"Category": [TRI()], "Series": [ANO()], "Y": [meas("Receita")]}, SORT_TRI,
    labels_off=True, id="bd9571907cae4cf66baa", z=1003, tab=4)
add("Colunas", "stacked-column-chart", C[4], "Receita", "por Região e Categoria",
    {"Category": [REGIAO()], "Series": [CATEGORY(False)], "Y": [meas("Receita")]},
    SORT_FAT, id="19a33508ffff69e7b70b", z=1004, tab=5)
add("Colunas", "column-chart", C[5], "Quantidade", "por Categoria — sem rótulos de dados",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    labels_off=True, id="dff0647b5f98946ebefb", z=1005, tab=6)
add("Colunas", "column-chart", C[6], "Quantidade", "por Mês e Ano",
    {"Category": [MES()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_MES,
    labels_off=True, id="130085168f9c3911146c", z=1006, tab=7)

L = blocks("Linhas")
add("Linhas", "line-chart", L[0], "Quantidade", "por Mês",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES,
    id="2bf8cf8f045baed1717a", z=1000, tab=1)
add("Linhas", "line-chart", L[1], "Quantidade", "por Mês e Ano",
    {"Category": [MES()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_MES,
    id="cd466e2b1beaed2df859", z=1001, tab=2)
add("Linhas", "line-chart", L[2], "Receita e Custo", "por Mês",
    {"Category": [MES()], "Y": [meas("Receita"), meas("Custo")]}, SORT_MES,
    id="8791055f74e6633fcf4e", z=1002, tab=3)
add("Linhas", "line-chart", L[3], "Receita", "por Mês e Região",
    {"Category": [MES()], "Series": [REGIAO(False)], "Y": [meas("Receita")]},
    SORT_MES, labels_off=True, id="82c5b9ecbeefaeb2ba67", z=1003, tab=4)
add("Linhas", "line-chart", L[4], "Quantidade", "por Mês e Categoria",
    {"Category": [MES()], "Series": [CATEGORY(False)], "Y": [meas("Quantidade")]},
    SORT_MES, labels_off=True, id="017308b3fdb73ef41f08", z=1004, tab=5)

A = blocks("Área")
add("Área", "area-chart", A[0], "Quantidade", "por Mês",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES,
    id="0d75c58e1d04458e33b0", z=1000, tab=1)
add("Área", "area-chart", A[1], "Quantidade", "por Mês e Ano",
    {"Category": [MES()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_MES,
    labels_off=True, id="78d7d4f54e83779fe442", z=1001, tab=2)
add("Área", "stacked-area-chart", A[2], "Receita e Custo", "por Mês — empilhado",
    {"Category": [MES()], "Y": [meas("Receita"), meas("Custo")]}, SORT_MES,
    id="ebbc917d8fdeb3db8248", z=1002, tab=3)
add("Área", "100-stacked-area-chart", A[3], "Receita e Custo", "por Mês — 100%",
    {"Category": [MES()], "Y": [meas("Receita"), meas("Custo")]}, SORT_MES,
    id="dfdca9cd647d7c9dba3f", z=1003, tab=4)
add("Área", "stacked-area-chart", A[4], "Quantidade", "por Mês e Categoria — empilhado",
    {"Category": [MES()], "Series": [CATEGORY(False)], "Y": [meas("Quantidade")]},
    SORT_MES, labels_off=True, id="0ccd61c09132c74bc356", z=1004, tab=5)

K = blocks("Combinado")
add("Combinado", "line-and-stacked-column-chart", K[0],
    "Receita e Lucro", "por Mês",
    {"Category": [MES()], "Y": [meas("Receita")], "Y2": [meas("Lucro")]},
    SORT_MES, y2="Lucro", id="24992f73d65a550b08f4", z=1000, tab=1)
add("Combinado", "line-and-clustered-column-chart", K[1],
    "Receita e Meta", "por Mês",
    {"Category": [MES()], "Y": [meas("Receita")], "Y2": [meas("Meta")]},
    SORT_MES, y2="Meta", id="1b5edb06a97ae9423ef0", z=1001, tab=2)
add("Combinado", "line-and-stacked-column-chart", K[2],
    "Receita, Custo e Lucro", "por Mês",
    {"Category": [MES()], "Y": [meas("Receita"), meas("Custo")], "Y2": [meas("Lucro")]},
    SORT_MES, y2="Lucro", labels_off=True, id="e930c7a765d4b7f79bf0", z=1002, tab=3)
add("Combinado", "line-and-clustered-column-chart", K[3],
    "Quantidade e % Atingimento", "por Mês",
    {"Category": [MES()], "Y": [meas("Quantidade")], "Y2": [meas("% Atingimento")]},
    SORT_MES, y2="% Atingimento", labels_off=True, id="5c74e5e91583195e1f80", z=1003, tab=4)
add("Combinado", "line-and-stacked-column-chart", K[4],
    "Receita e Meta", "por Data",
    {"Category": [DATA()], "Y": [meas("Receita")], "Y2": [meas("Meta")]},
    SORT_DATA, y2="Meta", labels_off=True, id="939a635f14b785b78571", z=1004, tab=5)


# ==============================================================================
# BLOCO 2 — demais páginas
# ==============================================================================

CITY = lambda active=True: col("dim_location", "city", "Cidade", active)
UF = lambda: col("dim_location", "state", "Estado")
SORT_CITY = sort_by(CITY(), "Ascending")
SORT_CAT = sort_by(CATEGORY(), "Ascending")

STATUS_FONT = [("Acima da meta", "#039855"), ("Na meta", "#F79009"),
               ("Abaixo da meta", "#F04438")]
STATUS_BACK = [("Acima da meta", "#EBFEF4"), ("Na meta", "#FFFAEB"),
               ("Abaixo da meta", "#FEF3F2")]


def conditional_status(mapa):
    """Conditional (cor por valor da medida [Status Meta])."""
    def case(status, cor):
        return {
            "Condition": {
                "Comparison": {
                    "ComparisonKind": 0,
                    "Left": {"Measure": {
                        "Expression": {"SourceRef": {"Entity": "measure"}},
                        "Property": "Status Meta"}},
                    "Right": {"Literal": {"Value": f"'{status}'"}},
                }
            },
            "Value": {"Literal": {"Value": f"'{cor}'"}},
        }
    return {"solid": {"color": {"expr": {"Conditional": {
        "Cases": [case(s, c) for s, c in mapa]}}}}}


def post_status_table(doc):
    """Adapta o template table-with-status-color para status vindo de medida."""
    vals = doc["visual"]["objects"]["values"][0]
    vals["properties"]["backColor"] = conditional_status(STATUS_BACK)
    vals["properties"]["fontColor"] = conditional_status(STATUS_FONT)
    vals["selector"]["metadata"] = "measure.Status Meta"
    doc["visual"]["objects"]["columnFormatting"][0]["selector"]["metadata"] = \
        "measure.Status Meta"
    return doc


# Limites dos exemplos de formatação condicional e linha de referência; dependem
# da escala dos dados de generate_gallery_data.py (receita por região e por mês).
FAIXA_ALTA = 6000000000
FAIXA_MEDIA = 4000000000
LINHA_REFERENCIA = 2500000000

# --- Página 6: Parte-do-todo --------------------------------------------------
P = blocks("Parte-do-todo")
add("Parte-do-todo", "pie-chart", P[0], "Quantidade", "por Categoria — pizza",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="dbbd11fdba64d711baa0", z=1000, tab=1)
add("Parte-do-todo", "donut-chart", P[1], "Quantidade", "por Categoria — rosca",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="90bb1ff407805c3a2ee4", z=1001, tab=2)
add("Parte-do-todo", "treemap-chart", P[2], "Receita", "por Categoria — mapa de árvore",
    {"Values": [CATEGORY(), meas("Receita")]}, None,
    id="106ab70487060e1a039f", z=1002, tab=3)
add("Parte-do-todo", "donut-chart", P[3], "Receita", "por Região — rosca",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT,
    id="390e43aaff733acf8525", z=1003, tab=4)
add("Parte-do-todo", "funnel-chart", P[4], "Quantidade", "por Categoria — funil",
    {"Category": [CATEGORY()], "Values": [meas("Quantidade")]}, SORT_VOL,
    template="funnel-chart.json", id="49a0bc5c8e1384d09a16", z=1004, tab=5)

# --- Página 7: Dispersão -------------------------------------------------------
D = blocks("Dispersão")
add("Dispersão", "scatter-chart", D[0], "Quantidade × Receita", "por Categoria",
    {"Category": [CATEGORY()], "X": [meas("Quantidade")], "Y": [meas("Receita")]},
    None, id="26d7581d54f11ee44a25", z=1000, tab=1)
add("Dispersão", "scatter-chart", D[1], "Quantidade × Receita", "por Categoria — bolhas por Lucro",
    {"Category": [CATEGORY()], "X": [meas("Quantidade")], "Y": [meas("Receita")],
     "Size": [meas("Lucro")]},
    None, id="40bdd2e1d89190807c05", z=1001, tab=2)
add("Dispersão", "scatter-chart", D[2], "Quantidade × Receita", "por Cidade, colorido por Região",
    {"Category": [CITY()], "Series": [REGIAO(False)], "X": [meas("Quantidade")],
     "Y": [meas("Receita")], "Size": [meas("Lucro")]},
    None, id="4ec881d5d052b219eb81", z=1002, tab=3)

# --- Página 8: Tabela & Matriz --------------------------------------------------
T = blocks("Tabela & Matriz")
add("Tabela & Matriz", "table-visual", T[0], "Vendas", "por Categoria — tabela simples",
    {"Values": [CATEGORY(), meas("Quantidade"), meas("Receita"), meas("Lucro")]},
    SORT_CAT, template="table-simple.json",
    id="45181f4aba28e03457d6", z=1000, tab=1)
add("Tabela & Matriz", "table-visual", T[1], "Atingimento da meta", "por Categoria — status colorido",
    {"Values": [CATEGORY(), meas("Receita"), meas("Meta"),
                meas("% Atingimento"), meas("Status Meta")]},
    SORT_CAT, template="table-with-status-color.json", post=post_status_table,
    id="8b026db5a4273f91c3f3", z=1001, tab=2)
add("Tabela & Matriz", "pivot-table", T[2], "Vendas", "por Região e Categoria — matriz",
    {"Rows": [REGIAO(), CATEGORY(False)],
     "Values": [meas("Quantidade"), meas("Receita")]},
    None, template="pivot-table.json",
    id="235588396358ee45b698", z=1002, tab=3)
add("Tabela & Matriz", "pivot-table", T[3], "Quantidade", "por Categoria e Ano — matriz com colunas",
    {"Rows": [CATEGORY()], "Columns": [ANO()], "Values": [meas("Quantidade")]},
    None, template="pivot-table.json",
    id="97822e7991e85fdce226", z=1003, tab=4)
add("Tabela & Matriz", "table-visual", T[4], "Vendas", "por Cidade — tabela larga",
    {"Values": [CITY(), UF(), REGIAO(False), meas("Quantidade"),
                meas("Receita"), meas("Meta"), meas("% Atingimento")]},
    SORT_CITY, template="table-simple.json",
    id="2fbc609ce3ad2ae3400b", z=1004, tab=5)

# --- Página 9: Mapas ------------------------------------------------------------
M_ = blocks("Mapas")
MAP_TOKENS = {"MAP_ZOOM": "3", "MAP_CENTER_LATITUDE": "39.0",
              "MAP_CENTER_LONGITUDE": "-98.0", "MAP_GEOCODING_CULTURE": "en-US"}
add("Mapas", "azure-map", M_[0], "Quantidade", "por Cidade — geocoding",
    {"Category": [CITY()], "Series": [REGIAO(False)], "Size": [meas("Quantidade")]},
    SORT_CITY, tokens=MAP_TOKENS, id="1da8a0dcbf4b67b27256", z=1000, tab=1)
add("Mapas", "azure-map", M_[1], "Cidades monitoradas", "por latitude/longitude",
    {"X": [col("dim_location", "longitude", "Longitude")],
     "Y": [col("dim_location", "latitude", "Latitude")],
     "Latitude": [], "Longitude": [],
     "Series": [REGIAO(False)]},
    None, template="visual-latlong.json",
    tokens=dict(MAP_TOKENS, SERIES_VALUE_1="Centro-Oeste", SERIES_COLOR_ID_1="0"),
    id="df72070198477b530922", z=1001, tab=2)

# --- Página 10: Cartões ----------------------------------------------------------
CARDS = blocks("Cartões")
_card_meta = [
    ("Quantidade", "icon_list.svg"),
    ("Receita", "icon_arrow.svg"),
    ("Custo", "icon_clock.svg"),
    ("Lucro", "icon_check.svg"),
    ("Meta", "icon_x.svg"),
]
_card_ids_simple = ["dd02d6c8594b26e01793", "e1a109f8cc50f1cd45c7",
                    "3906ba649fa6f6a16f63", "9ee87c977e88804ac08a",
                    "6728ff717f06d980b008"]
for i, ((medida, icone), vid) in enumerate(zip(_card_meta, _card_ids_simple)):
    x, y, w, h = CARDS[i]
    add("Cartões", "card-visual", (x, y, w, h), mode="tokens",
        template="card-simple.json", id=vid, tokens={
            "VISUAL_NAME": vid,
            "POSITION_X": x, "POSITION_Y": y, "POSITION_Z": 1000 + i,
            "POSITION_WIDTH": w, "POSITION_HEIGHT": h, "TAB_ORDER": i + 1,
            "TITLE_TEXT": f"'{medida}'",
            "MEASURE_ENTITY": "measure", "MEASURE_PROPERTY": medida,
            "MEASURE_QUERY_REF": f"measure.{medida}",
            "ICON_ITEM_NAME": icone, "ICON_DISPLAY_NAME": f"'{icone}'",
        })

_card_refs = [
    ("Quantidade", "Quantidade YoY %", "icon_list.svg"),
    ("Receita", "% Atingimento", "icon_arrow.svg"),
    ("Receita", "Receita MoM %", "icon_clock.svg"),
    ("Lucro", "% Atingimento", "icon_check.svg"),
    ("Meta", "% Atingimento", "icon_x.svg"),
]
_card_ids_ref = ["b4573d194f92f939df73", "bdb649ac3f47769e19e8",
                 "81be05627d55b2eb23af", "06ee6df4a9e6f7e7b718",
                 "cafb5631496588728557"]
_ref_uuids = ["field-4d375119-4e51-f67f-c662-b221fcd41101",
              "field-4d375119-4e51-f67f-c662-b221fcd41102",
              "field-4d375119-4e51-f67f-c662-b221fcd41103",
              "field-4d375119-4e51-f67f-c662-b221fcd41104",
              "field-4d375119-4e51-f67f-c662-b221fcd41105"]
for i, ((medida, ref, icone), vid) in enumerate(zip(_card_refs, _card_ids_ref)):
    x, y, w, h = CARDS[5 + i]
    add("Cartões", "card-visual", (x, y, w, h), mode="tokens",
        template="card-with-reference.json", id=vid, tokens={
            "VISUAL_NAME": vid,
            "POSITION_X": x, "POSITION_Y": y, "POSITION_Z": 1010 + i,
            "POSITION_WIDTH": w, "POSITION_HEIGHT": h, "TAB_ORDER": 6 + i,
            "TITLE_TEXT": f"'{medida}'",
            "MEASURE_ENTITY": "measure", "MEASURE_PROPERTY": medida,
            "MEASURE_QUERY_REF": f"measure.{medida}",
            "REF_ENTITY": "measure", "REF_PROPERTY": ref,
            "REF_FIELD_ID": _ref_uuids[i], "BLANK_AS_TEXT": "'—'",
            "ICON_ITEM_NAME": icone, "ICON_DISPLAY_NAME": f"'{icone}'",
        })

add("Cartões", "multi-row-card", CARDS[10], "Vendas", "por Categoria — cartão de múltiplas linhas",
    {"Values": [CATEGORY(), meas("Quantidade"), meas("Receita")]}, None,
    template="multi-row-card.json", id="87fb42c7838988415d43", z=1020, tab=11)
add("Cartões", "multi-row-card", CARDS[11], "Vendas", "por Região — cartão de múltiplas linhas",
    {"Values": [REGIAO(), meas("Quantidade"), meas("% Atingimento")]}, None,
    template="multi-row-card.json", id="766655a850c20c9001f2", z=1021, tab=12)
add("Cartões", "multi-row-card", CARDS[12], "Resumo geral", "sem categoria — campos lado a lado",
    {"Values": [meas("Quantidade"), meas("Receita"), meas("Lucro"),
                meas("% Atingimento")]}, None,
    template="multi-row-card.json", id="892b2b35a7ee70b7fa4a", z=1022, tab=13)


# --- Página 11: Filtros ----------------------------------------------------------
F = blocks("Filtros")


def inset(bloco, dy, altura, margem=8):
    x, y, w, _h = bloco
    return (x + margem, y + dy, w - 2 * margem, altura)


def slicer_tokens(vid, pos, entity, prop, header, z, tab):
    x, y, w, h = pos
    return dict(VISUAL_NAME=vid, VISUAL_X=x, VISUAL_Y=y,
                VISUAL_WIDTH=w, VISUAL_HEIGHT=h,
                ENTITY_NAME=entity, FIELD_PROPERTY=prop, HEADER_TEXT=header), \
        dict(z=z, tab=tab)


tok, extra = slicer_tokens("222c44857d961259d253", inset(F[0], 8, 78),
                           "dim_product", "category", "Categoria", 1000, 1)
add("Filtros", "slicer", inset(F[0], 8, 78), mode="tokens",
    template="slicer-dropdown.json", id="222c44857d961259d253", tokens=tok, **extra)
tok, extra = slicer_tokens("f2d89b9ffc34e9ef5926", inset(F[0], 94, 198),
                           "dim_region", "region", "Região — lista", 1001, 2)
add("Filtros", "slicer", inset(F[0], 94, 198), mode="tokens",
    template="slicer-list.json", id="f2d89b9ffc34e9ef5926", tokens=tok, **extra)
add("Filtros", "column-chart", F[1], "Quantidade", "por Mês — filtrado pelos slicers ao lado",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES, labels_off=True,
    id="c1b8ce6c02f47f7b6079", z=1002, tab=3)

_adv_pos = inset(F[2], 8, 150)
add("Filtros", "advanced-slicer", _adv_pos, mode="tokens",
    template="advanced-slicer-field-parameter.json", id="19b6cc811cd6ab297a9c",
    tokens={"VISUAL_ID": "19b6cc811cd6ab297a9c",
            "X": _adv_pos[0], "Y": _adv_pos[1], "Z": 1003,
            "WIDTH": _adv_pos[2], "HEIGHT": _adv_pos[3], "TAB_ORDER": 4,
            "PARAMETER_TABLE": "dim_product", "PARAMETER_COLUMN": "category",
            "ROW_COUNT": 2, "COLUMN_COUNT": 3}, z=1003, tab=4)
add("Filtros", "bar-chart", F[3], "Receita", "por Região — filtrado pelos botões ao lado",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT, labels_off=True,
    id="ac83412588a96ea0d20b", z=1004, tab=5)

_dt_pos = inset(F[4], 8, 100)
add("Filtros", "slicer", _dt_pos, mode="tokens",
    template="slicer-between-dates.json", id="22f4d6c688be8bdf30be",
    tokens={"VISUAL_NAME": "22f4d6c688be8bdf30be",
            "VISUAL_X": _dt_pos[0], "VISUAL_Y": _dt_pos[1],
            "VISUAL_WIDTH": _dt_pos[2], "VISUAL_HEIGHT": _dt_pos[3],
            "ENTITY_NAME": "dim_date", "DATE_PROPERTY": "date",
            "HEADER_TEXT": "Período"}, z=1005, tab=6)
add("Filtros", "line-chart", F[5], "Quantidade", "por Mês e Ano — filtrado pelo período ao lado",
    {"Category": [MES()], "Series": [ANO()], "Y": [meas("Quantidade")]}, SORT_MES,
    labels_off=True, id="b21cc14bae2dbe191bc8", z=1006, tab=7)

# --- Página 12: Botões, Texto & Imagem --------------------------------------------
BT = blocks("Botões, Texto & Imagem")
BARRAS_ID = PAGE_BY_NAME["Barras"]["id"]
_btns = [
    ("97d1bee1de0e29ac17aa", "action-button-clear-filters.json", "Limpar filtros",
     "icon_x.svg", {}),
    ("91fb1e546762e3c4ed3b", "action-button-page-navigation.json", "Ir para Barras",
     "icon_arrow.svg", {"TARGET_PAGE_NAME": BARRAS_ID}),
    ("77ac1bad794576f44b8f", "action-button-bookmark.json", "Visão por Região",
     "icon_check.svg", {"TARGET_BOOKMARK_NAME": "f1e9e334d2c40e073319"}),
]
for i, (vid, tpl, texto, icone, extra_tok) in enumerate(_btns):
    bx, by, bw, bh = BT[0]
    pos = (bx + 16, by + 24 + i * 92, 280, 60)
    add("Botões, Texto & Imagem", "action-button", pos, mode="tokens",
        template=tpl, id=vid, tokens=dict({
            "VISUAL_ID": vid, "X": pos[0], "Y": pos[1], "Z": 1000 + i,
            "TAB_ORDER": i + 1, "BUTTON_TEXT": texto,
            "BUTTON_TEXT_COLOR": "#242424", "TOOLTIP_TEXT": texto,
            "ICON_FILE_NAME": icone, "ICON_REGISTERED_ITEM_NAME": icone,
        }, **extra_tok), z=1000 + i, tab=i + 1)

add("Botões, Texto & Imagem", "text-box", inset(BT[1], 16, 268, 16),
    mode="tokens", template="visual.json", id="a6a0670f904726a5f12c",
    tokens={"VISUAL_NAME": "a6a0670f904726a5f12c",
            "VISUAL_X": inset(BT[1], 16, 268, 16)[0],
            "VISUAL_Y": inset(BT[1], 16, 268, 16)[1],
            "VISUAL_WIDTH": inset(BT[1], 16, 268, 16)[2],
            "VISUAL_HEIGHT": 268,
            "TITLE_TEXT": "Botões de ação",
            "BODY_TEXT": "Os botões ao lado demonstram as três ações do estilo da casa: limpar os filtros da página, navegar para outra página e aplicar um bookmark. O estilo (fundo, borda, estados) vem do tema."},
    z=1003, tab=4)

_img_pos = inset(BT[2], 40, 400, 120)
add("Botões, Texto & Imagem", "image", _img_pos, mode="tokens",
    template="visual.json", id="fbc5e525bcd86579e22f",
    tokens={"VISUAL_NAME": "fbc5e525bcd86579e22f",
            "VISUAL_X": _img_pos[0], "VISUAL_Y": _img_pos[1],
            "VISUAL_WIDTH": _img_pos[2], "VISUAL_HEIGHT": _img_pos[3],
            "IMAGE_ITEM_NAME": "gallery_placeholder_image.svg",
            "IMAGE_DISPLAY_NAME": "gallery_placeholder_image.svg",
            "IMAGE_SCALING": "Fit"}, z=1004, tab=5)

add("Botões, Texto & Imagem", "text-box", inset(BT[3], 16, 454, 16),
    mode="tokens", template="visual.json", id="a8248bfe3b4da20f11d3",
    tokens={"VISUAL_NAME": "a8248bfe3b4da20f11d3",
            "VISUAL_X": inset(BT[3], 16, 454, 16)[0],
            "VISUAL_Y": inset(BT[3], 16, 454, 16)[1],
            "VISUAL_WIDTH": inset(BT[3], 16, 454, 16)[2],
            "VISUAL_HEIGHT": 454,
            "TITLE_TEXT": "Caixa de texto",
            "BODY_TEXT": "A caixa de texto aceita texto rico: parágrafos, negrito, tamanhos e cores por trecho, e links. Use-a para instruções e contexto — nunca para títulos de visuais (estes ficam no title do próprio visual)."},
    z=1005, tab=6)

# --- Página 13: Formatação condicional ---------------------------------------------
FC = blocks("Formatação condicional")


def fill_rule_gradient(measure_name, cor_min, cor_max):
    def post(doc):
        objs(doc)["dataPoint"] = [{
            "properties": {"fill": {"solid": {"color": {"expr": {"FillRule": {
                "Input": {"Measure": {
                    "Expression": {"SourceRef": {"Entity": "measure"}},
                    "Property": measure_name}},
                "FillRule": {"linearGradient2": {
                    "min": {"color": {"Literal": {"Value": f"'{cor_min}'"}}},
                    "max": {"color": {"Literal": {"Value": f"'{cor_max}'"}}},
                    "nullColoringStrategy": {
                        "strategy": {"Literal": {"Value": "'asZero'"}}},
                }},
            }}}}}},
            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]},
        }]
        return doc
    return post


def fill_rules(measure_name, faixas):
    """faixas: lista (limite_inferior, cor) avaliada de cima para baixo."""
    cases = [{
        "Condition": {"Comparison": {
            "ComparisonKind": 2,
            "Left": {"Measure": {
                "Expression": {"SourceRef": {"Entity": "measure"}},
                "Property": measure_name}},
            "Right": {"Literal": {"Value": f"{limite}D"}}}},
        "Value": {"Literal": {"Value": f"'{cor}'"}},
    } for limite, cor in faixas]
    def post(doc):
        objs(doc)["dataPoint"] = [{
            "properties": {"fill": {"solid": {"color": {"expr": {
                "Conditional": {"Cases": cases}}}}}},
            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]},
        }]
        return doc
    return post


def fill_by_measure(measure_name):
    def post(doc):
        objs(doc)["dataPoint"] = [{
            "properties": {"fill": {"solid": {"color": {"expr": {"Measure": {
                "Expression": {"SourceRef": {"Entity": "measure"}},
                "Property": measure_name}}}}}},
            "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]},
        }]
        return doc
    return post


def post_table_extras(doc):
    """Data bars no Quantidade, gradiente de fundo no Receita."""
    objs(doc)
    objs(doc)["dataBars"] = [{
        "properties": {
            "positiveColor": {"solid": {"color": lit("'#118DFF'")}},
            "negativeColor": {"solid": {"color": lit("'#D64550'")}},
            "axisColor": {"solid": {"color": lit("'#BDBDBD'")}},
            "hideText": lit("false"),
        },
        "selector": {"metadata": "measure.Quantidade"},
    }]
    objs(doc)["values"] = [{
        "properties": {"backColor": {"solid": {"color": {"expr": {"FillRule": {
            "Input": {"Measure": {
                "Expression": {"SourceRef": {"Entity": "measure"}},
                "Property": "Receita"}},
            "FillRule": {"linearGradient2": {
                "min": {"color": {"Literal": {"Value": "'#FFFFFF'"}}},
                "max": {"color": {"Literal": {"Value": "'#F5F5F5'"}}},
                "nullColoringStrategy": {
                    "strategy": {"Literal": {"Value": "'asZero'"}}},
            }},
        }}}}}},
        "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}],
                     "metadata": "measure.Receita"},
    }]
    return doc


def post_dynamic_title(doc):
    doc["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"] = {
        "expr": {"Measure": {"Expression": {"SourceRef": {"Entity": "measure"}},
                             "Property": "Título Dinâmico"}}}
    return doc


add("Formatação condicional", "bar-chart", FC[0], "Receita",
    "por Categoria — gradiente pela própria medida",
    {"Category": [CATEGORY()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True, post=fill_rule_gradient("Receita", "#F5F5F5", "#118DFF"),
    id="ea48b78c727827e24112", z=1000, tab=1)
add("Formatação condicional", "column-chart", FC[1], "Receita",
    "por Região — regras por faixa de valor",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True,
    post=fill_rules("Receita", [(FAIXA_ALTA, "#039855"),
                                (FAIXA_MEDIA, "#F79009"),
                                (0, "#F04438")]),
    id="24acad8b7133315818c4", z=1001, tab=2)
add("Formatação condicional", "bar-chart", FC[2], "Receita",
    "por Categoria — cor por medida DAX (Status Meta Cor)",
    {"Category": [CATEGORY()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True, post=fill_by_measure("Status Meta Cor"),
    id="3fb8b29aee07393cf485", z=1002, tab=3)
add("Formatação condicional", "table-visual", FC[3], "Vendas",
    "por Cidade — data bars e gradiente de fundo",
    {"Values": [CITY(), meas("Quantidade"), meas("Receita")]},
    SORT_CITY, template="table-simple.json", post=post_table_extras,
    id="e6a73cd6d4df7863e38d", z=1003, tab=4)
add("Formatação condicional", "table-visual", FC[4], "Atingimento da meta",
    "por Região — status colorido",
    {"Values": [REGIAO(), meas("Receita"), meas("Meta"),
                meas("% Atingimento"), meas("Status Meta")]},
    sort_by(REGIAO(), "Ascending"), template="table-with-status-color.json",
    post=post_status_table, id="71a8567778f7cd02e220", z=1004, tab=5)
add("Formatação condicional", "column-chart", FC[5], "Receita",
    "por Mês — título dinâmico por medida e cor por status",
    {"Category": [MES()], "Y": [meas("Receita")]}, SORT_MES,
    labels_off=True,
    post=lambda doc: post_dynamic_title(fill_by_measure("Status Meta Cor")(doc)),
    id="1c233c81720c739b84a2", z=1005, tab=6)

# --- Página 14: Tooltips -----------------------------------------------------------
TP = blocks("Tooltips")
TLTP_PAGE = "8955c3ee2e5d5e41007e"


def post_help_tooltip(texto):
    def post(doc):
        vco = doc["visual"]["visualContainerObjects"]
        vco.setdefault("visualHeaderTooltip", [{"properties": {}}])
        vco["visualHeaderTooltip"][0]["properties"]["text"] = lit(f"'{texto}'")
        return doc
    return post


def post_page_tooltip(doc):
    vco = doc["visual"]["visualContainerObjects"]
    vco.setdefault("visualTooltip", [{"properties": {}}])
    vco["visualTooltip"][0]["properties"]["type"] = lit("'ReportPage'")
    vco["visualTooltip"][0]["properties"]["section"] = lit(f"'{TLTP_PAGE}'")
    return doc


add("Tooltips", "bar-chart", TP[0], "Quantidade", "por Categoria — tooltip padrão do tema",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL,
    id="dfbf3c12d7bc79d2ac4d", z=1000, tab=1)
add("Tooltips", "bar-chart", TP[1], "Quantidade", "por Categoria — campos extras no tooltip",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")],
     "Tooltips": [meas("Lucro"), meas("% Atingimento")]}, SORT_VOL,
    id="4daa7af2ea8b866968f1", z=1001, tab=2)
add("Tooltips", "column-chart", TP[2], "Receita", "por Região — com tooltip de ajuda (?)",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT,
    post=post_help_tooltip(
        "Receita total por região, considerando os filtros da página. "
        "Passe o mouse nas barras para ver os valores."),
    id="408b1137e89ae23f129e", z=1002, tab=3)
add("Tooltips", "line-chart", TP[3], "Quantidade", "por Mês — tooltip de página customizada",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES, labels_off=True,
    post=post_page_tooltip, id="a91f33a172d7e40cdbda", z=1003, tab=4)

# conteúdo da página de tooltip (tltp_sales, 480x320)
add("tltp_sales", "card-visual", (16, 16, 448, 98), mode="tokens",
    template="card-simple.json", id="c99b8f4ad38e33b36608", tokens={
        "VISUAL_NAME": "c99b8f4ad38e33b36608",
        "POSITION_X": 16, "POSITION_Y": 16, "POSITION_Z": 1000,
        "POSITION_WIDTH": 448, "POSITION_HEIGHT": 98, "TAB_ORDER": 1,
        "TITLE_TEXT": "'Quantidade'",
        "MEASURE_ENTITY": "measure", "MEASURE_PROPERTY": "Quantidade",
        "MEASURE_QUERY_REF": "measure.Quantidade",
        "ICON_ITEM_NAME": "icon_list.svg", "ICON_DISPLAY_NAME": "'icon_list.svg'",
    })
add("tltp_sales", "line-chart", (16, 122, 448, 182),
    "Receita", "por Mês",
    {"Category": [MES()], "Y": [meas("Receita")]}, SORT_MES, labels_off=True,
    id="27190c77d9c561929815", z=1001, tab=2)

# --- Página 15: Análise e tendência --------------------------------------------------
AN = blocks("Análise e tendência")


def post_analytics(**objetos):
    def post(doc):
        doc["visual"].setdefault("objects", {}).update(objetos)
        return doc
    return post


def linha_dinamica(nome, display, cor, estilo, line_id):
    return [{
        "properties": {
            "show": lit("true"),
            "displayName": lit(f"'{display}'"),
            "lineColor": {"solid": {"color": lit(f"'{cor}'")}},
            "transparency": lit("0D"),
            "style": lit(f"'{estilo}'"),
            "position": lit("'back'"),
            "dataLabelShow": lit("false"),
        },
        "selector": {"id": line_id},
    }]


add("Análise e tendência", "line-chart", AN[0], "Quantidade",
    "por Mês — linha de tendência",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES, labels_off=True,
    post=post_analytics(trend=[{"properties": {
        "show": lit("true"),
        "lineColor": {"solid": {"color": lit("'#E66C37'")}},
        "transparency": lit("0D"),
        "style": lit("'dashed'"),
        "combineSeries": lit("true"),
    }}]),
    id="9c40d7ca0eb8ca32be84", z=1000, tab=1)
add("Análise e tendência", "column-chart", AN[1], "Receita",
    "por Mês — linha de média",
    {"Category": [MES()], "Y": [meas("Receita")]}, SORT_MES, labels_off=True,
    post=post_analytics(
        averageLine=linha_dinamica("averageLine", "Média", "#707070", "dotted",
                                   "e228cb67e2196c94a7a1")),
    id="8bd55038fcbd1627fce7", z=1001, tab=2)
add("Análise e tendência", "line-chart", AN[2], "Quantidade",
    "por Mês — linhas de mínimo e máximo",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES, labels_off=True,
    post=post_analytics(
        minLine=linha_dinamica("minLine", "Mínimo", "#BDBDBD", "dotted",
                               "2707b8b238a5e8387798"),
        maxLine=linha_dinamica("maxLine", "Máximo", "#BDBDBD", "dotted",
                               "47f7ff1c16f4c627509c")),
    id="ef447ae7443e869e6523", z=1002, tab=3)
add("Análise e tendência", "column-chart", AN[3], "Receita",
    "por Mês — linha constante de referência",
    {"Category": [MES()], "Y": [meas("Receita")]}, SORT_MES, labels_off=True,
    post=post_analytics(y1AxisReferenceLine=[{
        "properties": {
            "show": lit("true"),
            "displayName": lit("'Referência'"),
            "value": lit(f"{LINHA_REFERENCIA}D"),
            "lineColor": {"solid": {"color": lit("'#D64550'")}},
            "transparency": lit("0D"),
            "style": lit("'dashed'"),
            "position": lit("'front'"),
            "dataLabelShow": lit("true"),
            "dataLabelColor": {"solid": {"color": lit("'#D64550'")}},
            "dataLabelText": lit("'NameAndValue'"),
        },
        "selector": {"id": "65d6c8c75f7fcf0a9f2b"},
    }]),
    id="5d077a3656b98b651957", z=1003, tab=4)
add("Análise e tendência", "line-chart", AN[4], "Receita",
    "por Data — tendência e previsão de 6 meses",
    {"Category": [DATA()], "Y": [meas("Receita")]}, SORT_DATA, labels_off=True,
    post=post_analytics(
        trend=[{"properties": {
            "show": lit("true"),
            "lineColor": {"solid": {"color": lit("'#E66C37'")}},
            "transparency": lit("0D"),
            "style": lit("'dashed'"),
            "combineSeries": lit("true"),
        }}],
        forecast=[{
            "properties": {
                "show": lit("true"),
                "displayName": lit("'Previsão'"),
                "lineColor": {"solid": {"color": lit("'#12239E'")}},
                "transparency": lit("0D"),
                "style": lit("'dashed'"),
                "forecastLength": lit("6L"),
                "confidenceLevel": lit("0.95D"),
                "ignoreLast": lit("0L"),
            },
            "selector": {"id": "04ef06b2d1967630dc11"},
        }]),
    id="cd251bec66f7cf29834e", z=1004, tab=5)

# --- Página 16: Alternância de visões -------------------------------------------------
AL = blocks("Alternância de visões")
ALT_PAGE = "d89ae5f125fcb326ad9c"
BM_A, BM_B = "f1e9e334d2c40e073319", "bf7de2ddd99553ec9031"
G_FP, G_CG = "488f70241995a466100f", "41a1b859b66582666022"
G_A, G_B = "2b6b8e086d377824245d", "c2ca3ba1ed4e32c62851"


def post_field_param(doc):
    doc["visual"]["query"]["queryState"]["Category"]["fieldParameters"] = [{
        "parameterExpr": {"Column": {
            "Expression": {"SourceRef": {"Entity": "sup_dimension"}},
            "Property": "parameter"}},
        "index": 0, "length": 1}]
    return doc


# grupo 1 — field parameter
add("Alternância de visões", None, AL[0], mode="group", id=G_FP, z=1000, tab=1,
    title="grupo - field parameter")
add("Alternância de visões", "advanced-slicer", (8, 16, 420, 96),
    mode="tokens", template="advanced-slicer-field-parameter.json",
    id="c653ea7112ff3f69467e", parent=G_FP,
    tokens={"VISUAL_ID": "c653ea7112ff3f69467e", "X": 8, "Y": 16, "Z": 1001,
            "WIDTH": 420, "HEIGHT": 96, "TAB_ORDER": 2,
            "PARAMETER_TABLE": "sup_dimension", "PARAMETER_COLUMN": "parameter",
            "ROW_COUNT": 3, "COLUMN_COUNT": 1,
            "PARENT_GROUP_NAME": G_FP}, z=1001, tab=2)
add("Alternância de visões", "column-chart", (436, 8, 924, 364),
    "Quantidade", "dimensão trocada pelo field parameter",
    {"Category": [CATEGORY()], "Y": [meas("Quantidade")]}, SORT_VOL, labels_off=True,
    parent=G_FP, post=post_field_param,
    id="63f74c49ac797724cb6a", z=1002, tab=3)

# grupo 2 — grupo de cálculo
add("Alternância de visões", None, AL[1], mode="group", id=G_CG, z=1010, tab=4,
    title="grupo - grupo de calculo")
add("Alternância de visões", "advanced-slicer", (8, 16, 420, 96),
    mode="tokens", template="advanced-slicer-calc-group.json",
    id="ca192d250bee296bc67d", parent=G_CG,
    tokens={"VISUAL_ID": "ca192d250bee296bc67d", "X": 8, "Y": 16, "Z": 1011,
            "WIDTH": 420, "HEIGHT": 96, "TAB_ORDER": 5,
            "PARAMETER_TABLE": "product_selector",
            "PARAMETER_COLUMN": "product_selected",
            "ROW_COUNT": 2, "COLUMN_COUNT": 2,
            "PARENT_GROUP_NAME": G_CG}, z=1011, tab=5)
add("Alternância de visões", "line-chart", (436, 8, 924, 364),
    "Quantidade", "recortado pelo grupo de cálculo",
    {"Category": [MES()], "Y": [meas("Quantidade")]}, SORT_MES, labels_off=True,
    parent=G_CG, id="b57d120eb0a65d9576e1", z=1012, tab=6)

# bookmark navigator + grupos alternáveis
add("Alternância de visões", None, (16, 1006, 1368, 172), mode="group", id=G_A,
    z=1020, tab=7, title="grupo - visão por região")
add("Alternância de visões", "bar-chart", (8, 4, 1352, 164),
    "Receita", "por Região — visão A do bookmark",
    {"Category": [REGIAO()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True, parent=G_A, id="517e1ef4fa13faa9ce22", z=1021, tab=8)
add("Alternância de visões", None, (16, 1006, 1368, 172), mode="group", id=G_B,
    z=1022, tab=9, title="grupo - visão por categoria", hidden=True)
add("Alternância de visões", "bar-chart", (8, 4, 1352, 164),
    "Receita", "por Categoria — visão B do bookmark",
    {"Category": [CATEGORY()], "Y": [meas("Receita")]}, SORT_FAT,
    labels_off=True, parent=G_B, id="24d269cf0a1228941a8f", z=1023, tab=10)


BM_GROUP = "d7e9767005f949a11103"


def build_bookmark_navigator(spec, force=False):
    from builder import VISUAL_SCHEMA, _write
    x, y, w, h = spec["pos"]
    doc = {
        "$schema": VISUAL_SCHEMA,
        "name": spec["id"],
        "position": {"x": x, "y": y, "z": spec.get("z", 6000),
                     "height": h, "width": w, "tabOrder": spec.get("tab", 0)},
        "visual": {
            "visualType": "bookmarkNavigator",
            "objects": {
                "bookmarks": [{"properties": {
                    "bookmarkGroup": lit(f"'{BM_GROUP}'"),
                    "selectedBookmark": lit(f"'{BM_A}'"),
                }}],
            },
            "drillFilterOtherVisuals": True,
        },
        "howCreated": "InsertVisualButton",
    }
    return _write(spec["page"], spec["id"], doc, force)


SPECS.append(dict(page=ALT_PAGE, skill=None, pos=(24, 958, 500, 40),
                  title=None, subtitle=None, wells=None, sort=None,
                  mode="bookmark_nav", id="a9febd91fcd072d1b738", z=6000, tab=11))


# --- Small multiples nos gráficos largos de Colunas e Linhas (fase 1) --------------
def post_small_multiples(entity, prop, display, linhas, colunas):
    def post(doc):
        doc["visual"]["query"]["queryState"]["SmallMultiples"] = {
            "projections": [col(entity, prop, display)]}
        objs(doc)["smallMultiplesLayout"] = [{
            "properties": {
                "rowCount": lit(f"{linhas}L"),
                "columnCount": lit(f"{colunas}L"),
                "gridLineType": lit("'inner'"),
                "gridLineColor": {"solid": {"color": lit("'#EBEBEB'")}},
                "backgroundTransparency": lit("0D"),
            }}]
        objs(doc)["subheader"] = [{
            "properties": {
                "fontSize": lit("10D"),
                "fontColor": {"solid": {"color": lit("'#707070'")}},
                "bold": lit("true"),
                "position": lit("'Top'"),
                "alignment": lit("'Center'"),
            }}]
        return doc
    return post


for _sm_id in ("130085168f9c3911146c", "017308b3fdb73ef41f08"):
    _spec = next(s for s in SPECS if s["id"] == _sm_id)
    _spec["post"] = post_small_multiples("dim_region", "region", "Região", 1, 5)
    _spec["subtitle"] += " — small multiples por Região"
    _spec["force"] = True


def main():
    force = "--force" in sys.argv
    ids = [s["id"] for s in SPECS]
    assert len(ids) == len(set(ids)), "id de visual duplicado em SPECS"
    builders = {"tokens": build_tokens, "wells": build_wells,
                "group": build_group, "bookmark_nav": build_bookmark_navigator}
    gerados = 0
    for spec in SPECS:
        if builders[spec["mode"]](spec, force or spec.get("force", False)):
            gerados += 1
    print(f"\n{gerados} gerado(s), {len(SPECS) - gerados} mantido(s), total {len(SPECS)} specs")


if __name__ == "__main__":
    main()
