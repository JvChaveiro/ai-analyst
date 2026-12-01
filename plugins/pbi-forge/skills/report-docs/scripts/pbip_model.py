"""pbip_model.py -- leitura de PBIR e TMDL, o unico parser do pipeline de documentacao.

O inventario (build_report_inventory.py) e o validador (validate_doc.py) importam este modulo;
nenhum dos dois le PBIR por conta propria. Biblioteca padrao apenas.

Interface principal:
    load_report(report_dir)        -> Report (paginas, visuais, grupos, filtros, pagina ativa)
    load_measures(model_dir)       -> {nome: Measure}
    resolve_model(pbir_path)       -> pasta .SemanticModel consumida pelo relatorio, ou None
    absolute_position(visual, groups)  -> (x, y) somando a cadeia de grupos
    reading_order(visuals, band=50)    -> visuais em ordem de leitura (faixas de y, depois x)
    describe_filter(where)         -> texto legivel de um filtro, "" se nao deve ser documentado

Fatos de PBIR que este modulo assume (todos verificaveis nos arquivos):
    - pagina de tooltip: page.json com "type": "Tooltip" (a chave antiga "pageType" e fallback);
    - pagina oculta: "visibility": "HiddenInViewMode" ou a grafia legada "hiddenInViewMode": true;
    - container de grupo: visual.json com a chave "visualGroup" e sem a chave "visual";
    - posicao de visual dentro de grupo e relativa ao grupo, e grupos aninham;
    - rotulo visivel: projections[].displayName, nunca queryRef/nativeQueryRef;
    - tabOrder reflete camadas, nao posicao: nunca serve para ordenar leitura.
"""
from __future__ import annotations

import json
import math
import re
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

BAND = 50
MAX_GROUP_DEPTH = 20


# ---------------------------------------------------------------------------
# Utilitarios
# ---------------------------------------------------------------------------

def read_json(path: Path):
    """Le JSON aceitando BOM (o Desktop antigo gravava com BOM)."""
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def deep_get(obj, *keys, default=None):
    """Navega dicts e listas aninhados; devolve `default` se algum passo faltar."""
    for key in keys:
        if obj is None:
            return default
        if isinstance(obj, dict):
            obj = obj.get(key)
        elif isinstance(obj, list) and isinstance(key, int):
            try:
                obj = obj[key]
            except IndexError:
                return default
        else:
            return default
    return obj if obj is not None else default


def unquote_literal(value) -> str:
    """Valor de `Literal.Value` do PBIR sem as aspas externas ('' interno vira ')."""
    s = str(value).strip()
    if len(s) >= 2 and s[0] == "'" and s[-1] == "'":
        return s[1:-1].replace("''", "'")
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        return s[1:-1]
    return s


# ---------------------------------------------------------------------------
# Modelo de dados
# ---------------------------------------------------------------------------

@dataclass
class Visual:
    name: str
    page: str                     # pasta da pagina
    visual_type: str
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0
    parent_group: str | None = None
    raw: dict = field(default_factory=dict, repr=False)
    abs_x: float = 0.0
    abs_y: float = 0.0

    @property
    def inner(self) -> dict:
        return self.raw.get("visual") or {}


@dataclass
class Group:
    name: str
    page: str
    display_name: str = ""
    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0
    parent_group: str | None = None
    raw: dict = field(default_factory=dict, repr=False)
    abs_x: float = 0.0
    abs_y: float = 0.0


@dataclass
class Page:
    folder: str
    display_name: str
    hidden: bool = False
    is_tooltip: bool = False
    width: float = 0.0
    height: float = 0.0
    filters: list[str] = field(default_factory=list)


@dataclass
class Report:
    path: Path
    name: str
    pages: list[Page] = field(default_factory=list)
    visuals: list[Visual] = field(default_factory=list)
    groups: dict[str, dict[str, Group]] = field(default_factory=dict)  # pasta da pagina -> {nome: Group}
    filters: list[str] = field(default_factory=list)
    active_page: str | None = None   # pasta da pagina ativa ao abrir
    warnings: list[str] = field(default_factory=list)

    def visuals_of(self, page_folder: str) -> list[Visual]:
        return [v for v in self.visuals if v.page == page_folder]

    def groups_of(self, page_folder: str) -> dict[str, Group]:
        return self.groups.get(page_folder, {})


@dataclass
class Measure:
    name: str
    table: str
    expression: str
    display_folder: str = ""


# ---------------------------------------------------------------------------
# Posicao e ordem de leitura
# ---------------------------------------------------------------------------

def absolute_position(visual, groups) -> tuple[float, float]:
    """Posicao absoluta de um visual: soma a cadeia inteira de `parent_group`.

    `groups` e um dict {nome: Group} (ou um iteravel de Group). Somar so o pai imediato deixa o
    visual na posicao do sub-grupo; por isso a cadeia sobe ate a raiz (teto de 20 niveis, com
    protecao contra ciclo).
    """
    lookup = groups if isinstance(groups, dict) else {g.name: g for g in groups}
    x, y = float(visual.x), float(visual.y)
    seen: set[str] = set()
    parent = visual.parent_group
    for _ in range(MAX_GROUP_DEPTH):
        if not parent or parent in seen:
            break
        seen.add(parent)
        group = lookup.get(parent)
        if group is None:
            break
        x += float(group.x)
        y += float(group.y)
        parent = group.parent_group
    return x, y


def _band(y: float, band: int) -> int:
    return int(math.floor(y / band + 0.5)) * band


def reading_order(visuals, band: int = BAND) -> list:
    """Ordem de leitura: faixa de `band` px em y (arredondada), depois x. Nunca usa tabOrder."""
    return sorted(
        visuals,
        key=lambda v: (_band(getattr(v, "abs_y", v.y), band), getattr(v, "abs_x", v.x)),
    )


# ---------------------------------------------------------------------------
# Filtros (filterConfig)
# ---------------------------------------------------------------------------

_COMPARISON = {0: "=", 1: ">", 2: ">=", 3: "<", 4: "<=", 5: "≠"}
_AGGREGATION = {0: "Sum", 1: "Avg", 2: "Count", 3: "Min", 4: "Max"}


def _from_map(inner_filter: dict) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in inner_filter.get("From") or []:
        if isinstance(item, dict) and item.get("Name"):
            result[item["Name"]] = item.get("Entity", item["Name"])
    return result


def _describe_expr(expr, from_map: dict) -> str:
    if not isinstance(expr, dict):
        return "?"
    if "Column" in expr:
        src = deep_get(expr, "Column", "Expression", "SourceRef", "Source") or ""
        entity = from_map.get(src) or deep_get(expr, "Column", "Expression", "SourceRef", "Entity") or src
        return f"`{entity}[{deep_get(expr, 'Column', 'Property') or '?'}]`"
    if "Measure" in expr:
        return f"`{deep_get(expr, 'Measure', 'Property') or '?'}`"
    if "Literal" in expr:
        raw = str(deep_get(expr, "Literal", "Value", default="?")).strip()
        if re.fullmatch(r"-?\d+(\.\d+)?[LlDdMm]", raw):   # numero PBIR: 2024L, 1.5D, 10M
            return raw[:-1]
        return unquote_literal(raw)
    if "Aggregation" in expr:
        fn = _AGGREGATION.get(deep_get(expr, "Aggregation", "Function", default=0), "Agg")
        return f"{fn}({_describe_expr(deep_get(expr, 'Aggregation', 'Expression', default={}), from_map)})"
    return "?"


def _describe_condition(cond, from_map: dict) -> str:
    if not isinstance(cond, dict):
        return "?"
    if "Comparison" in cond:
        c = cond["Comparison"]
        op = _COMPARISON.get(c.get("ComparisonKind", 0), "=")
        return f"{_describe_expr(c.get('Left', {}), from_map)} {op} {_describe_expr(c.get('Right', {}), from_map)}"
    if "In" in cond:
        ic = cond["In"]
        exprs = [_describe_expr(e, from_map) for e in ic.get("Expressions", [])]
        vals: list[str] = []
        for vt in ic.get("Values", []):
            for v in (vt if isinstance(vt, list) else [vt]):
                vals.append(_describe_expr(v, from_map))
        shown = ", ".join(vals[:6])
        if len(vals) > 6:
            shown += f", …(+{len(vals) - 6})"
        return f"{', '.join(exprs)} IN ({shown})"
    if "Not" in cond:
        return f"NOT ({_describe_condition(cond['Not'].get('Expression', {}), from_map)})"
    if "And" in cond:
        return f"{_describe_condition(cond['And'].get('Left', {}), from_map)} AND {_describe_condition(cond['And'].get('Right', {}), from_map)}"
    if "Or" in cond:
        return f"{_describe_condition(cond['Or'].get('Left', {}), from_map)} OR {_describe_condition(cond['Or'].get('Right', {}), from_map)}"
    if "Contains" in cond:
        cc = cond["Contains"]
        return f"{_describe_expr(cc.get('Left', {}), from_map)} CONTAINS {_describe_expr(cc.get('Right', {}), from_map)}"
    return str(list(cond.keys())[:1])


def describe_filter(where: dict) -> str:
    """Texto legivel de uma entrada de `filterConfig.filters[]`; "" quando nao deve ser documentada.

    Ignora (devolve ""):
      - entrada com `howCreated` diferente de "User" (binding automatico do Power BI);
      - entrada sem condicao `Where` (campo disponivel, sem restricao).
    Aceita tambem o dict interno `{"From": [...], "Where": [...]}`; nesse caso nao ha
    `howCreated` para checar.
    """
    if not isinstance(where, dict):
        return ""
    if "filter" in where or "howCreated" in where:
        if where.get("howCreated") != "User":
            return ""
        inner_filter = where.get("filter") or {}
        entry = where
    else:
        inner_filter = where
        entry = {}
    clauses = inner_filter.get("Where") or []
    from_map = _from_map(inner_filter)
    parts = [
        _describe_condition(c["Condition"], from_map)
        for c in clauses
        if isinstance(c, dict) and "Condition" in c
    ]
    if not parts:
        return ""
    text = " AND ".join(parts)
    flags = []
    if entry.get("isHiddenInViewMode"):
        flags.append("oculto")
    if entry.get("isLockedInViewMode"):
        flags.append("travado")
    return text + (f" — {', '.join(flags)}" if flags else "")


def filters_from_config(filter_config) -> list[str]:
    if not isinstance(filter_config, dict):
        return []
    return [d for d in (describe_filter(f) for f in filter_config.get("filters") or []) if d]


# ---------------------------------------------------------------------------
# Leitura do relatorio (PBIR)
# ---------------------------------------------------------------------------

def find_report_dir(pbip: Path) -> Path:
    """Pasta `<nome>.Report` a partir de um `.pbip`, da pasta do projeto ou da propria `.Report`."""
    p = Path(pbip)
    if p.is_file() and p.suffix.lower() == ".pbip":
        data = read_json(p)
        for art in data.get("artifacts") or []:
            rel = deep_get(art, "report", "path")
            if rel and (p.parent / rel).is_dir():
                return (p.parent / rel).resolve()
        guess = p.with_suffix(".Report")
        if guess.is_dir():
            return guess.resolve()
        raise FileNotFoundError(f"{p}: o .pbip nao aponta para uma pasta .Report existente")
    if p.is_dir():
        if p.name.endswith(".Report"):
            return p.resolve()
        pbips = sorted(p.glob("*.pbip"))
        if len(pbips) == 1:
            return find_report_dir(pbips[0])
        reports = sorted(d for d in p.iterdir() if d.is_dir() and d.name.endswith(".Report"))
        if len(reports) == 1:
            return reports[0].resolve()
        raise FileNotFoundError(f"{p}: esperava um .pbip ou uma pasta .Report, achei {len(pbips)} e {len(reports)}")
    raise FileNotFoundError(f"{p}: nao existe")


def resolve_model(pbir_path: Path) -> Path | None:
    """Pasta .SemanticModel consumida pelo relatorio, lida do `definition.pbir`.

    Devolve None se nao ha `datasetReference.byPath` (modelo ligado por `byConnection`, no Servico)
    ou se a pasta nao existe. Nunca deduz o modelo pelo nome do relatorio.
    Aceita o arquivo `definition.pbir` ou a pasta `.Report` que o contem.
    """
    p = Path(pbir_path)
    if p.is_dir():
        p = p / "definition.pbir"
    if not p.is_file():
        return None
    rel = deep_get(read_json(p), "datasetReference", "byPath", "path")
    if not rel:
        return None
    model_dir = (p.parent / rel).resolve()
    return model_dir if model_dir.is_dir() else None


def _definition_dir(report_dir: Path) -> Path:
    d = Path(report_dir)
    if (d / "definition").is_dir():
        return d / "definition"
    if (d / "pages").is_dir() or (d / "report.json").is_file():
        return d
    raise FileNotFoundError(f"{d}: nao ha pasta definition/ (PBIR)")


def _page_order(pages_json) -> list[str]:
    def extract(data) -> list[str]:
        if isinstance(data, list):
            out = []
            for item in data:
                if isinstance(item, str):
                    out.append(item)
                elif isinstance(item, dict):
                    n = item.get("name") or item.get("id")
                    if n:
                        out.append(str(n))
            return out
        if isinstance(data, dict):
            for key in ("pageOrder", "sections", "pages", "items"):
                val = data.get(key)
                if val and isinstance(val, list):
                    return extract(val)
        return []
    return extract(pages_json)


def _num(v) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def load_report(report_dir: Path) -> Report:
    """Le um relatorio PBIR (pasta `<nome>.Report`) e devolve paginas, visuais, grupos e filtros."""
    report_dir = Path(report_dir)
    definition = _definition_dir(report_dir)
    report = Report(path=report_dir, name=report_dir.name.removesuffix(".Report"))

    pages_dir = definition / "pages"
    pages_json = read_json(pages_dir / "pages.json") if (pages_dir / "pages.json").is_file() else None
    order = _page_order(pages_json)
    if isinstance(pages_json, dict):
        report.active_page = pages_json.get("activePageName") or None
    on_disk = sorted(d.name for d in pages_dir.iterdir() if (d / "page.json").is_file()) if pages_dir.is_dir() else []
    if not order:
        if on_disk:
            report.warnings.append("pages.json sem ordem de paginas: usei a ordem alfabetica das pastas")
        order = on_disk
    else:
        order = [f for f in order if (pages_dir / f / "page.json").is_file()] + [
            f for f in on_disk if f not in order
        ]

    report_json = definition / "report.json"
    if (definition / "filters.json").is_file():           # formato antigo
        report.filters = filters_from_config(read_json(definition / "filters.json"))
    if not report.filters and report_json.is_file():       # formato atual: embutido no report.json
        report.filters = filters_from_config(read_json(report_json).get("filterConfig"))

    for folder in order:
        page_dir = pages_dir / folder
        data = read_json(page_dir / "page.json")
        page_type = data.get("type") or data.get("pageType") or ""
        hidden = data.get("visibility") == "HiddenInViewMode" or bool(data.get("hiddenInViewMode"))
        filters = []
        if (page_dir / "filters.json").is_file():
            filters = filters_from_config(read_json(page_dir / "filters.json"))
        if not filters:
            filters = filters_from_config(data.get("filterConfig"))
        report.pages.append(Page(
            folder=folder,
            display_name=data.get("displayName") or folder,
            hidden=hidden,
            is_tooltip=page_type == "Tooltip",
            width=_num(data.get("width")),
            height=_num(data.get("height")),
            filters=filters,
        ))

        groups: dict[str, Group] = {}
        visuals: list[Visual] = []
        visuals_dir = page_dir / "visuals"
        for vdir in sorted(visuals_dir.iterdir()) if visuals_dir.is_dir() else []:
            vfile = vdir / "visual.json"
            if not vfile.is_file():
                continue
            try:
                vdata = read_json(vfile)
            except ValueError as e:
                report.warnings.append(f"{folder}/{vdir.name}: visual.json invalido ({e})")
                continue
            pos = vdata.get("position") or {}
            common = dict(
                name=vdata.get("name") or vdir.name,
                page=folder,
                x=_num(pos.get("x")), y=_num(pos.get("y")),
                width=_num(pos.get("width")), height=_num(pos.get("height")),
                parent_group=vdata.get("parentGroupName"),
                raw=vdata,
            )
            if "visualGroup" in vdata and "visual" not in vdata:
                groups[common["name"]] = Group(
                    display_name=str(deep_get(vdata, "visualGroup", "displayName") or ""), **common)
            else:
                visuals.append(Visual(visual_type=deep_get(vdata, "visual", "visualType") or "unknown", **common))
        for g in groups.values():
            g.abs_x, g.abs_y = absolute_position(g, groups)
        for v in visuals:
            v.abs_x, v.abs_y = absolute_position(v, groups)
        report.groups[folder] = groups
        report.visuals.extend(visuals)
    return report


# ---------------------------------------------------------------------------
# Campos de um visual
# ---------------------------------------------------------------------------

def visual_title(v) -> str:
    """Titulo literal do visual: `visualContainerObjects.title`, depois `objects.header` (slicers antigos)."""
    for path in (
        ("visualContainerObjects", "title", 0, "properties", "text", "expr", "Literal", "Value"),
        ("objects", "header", 0, "properties", "text", "expr", "Literal", "Value"),
    ):
        val = deep_get(v.inner, *path)
        if val and isinstance(val, str):
            return unquote_literal(val)
    return ""


def textbox_text(v) -> str:
    paragraphs = deep_get(v.inner, "objects", "general", 0, "properties", "paragraphs", default=[])
    parts = []
    for para in paragraphs if isinstance(paragraphs, list) else []:
        if isinstance(para, dict):
            for run in para.get("textRuns", []):
                val = run.get("value", "") if isinstance(run, dict) else ""
                if val and str(val).strip():
                    parts.append(str(val).strip())
    return " ".join(parts).strip()


def _tooltip_at(v, container: str, *tail: str) -> dict | None:
    base = ("visualContainerObjects", container, 0, "properties") + tail
    lit = deep_get(v.inner, *base, "expr", "Literal", "Value")
    if lit:
        return {"type": "literal", "value": unquote_literal(lit)}
    prop = deep_get(v.inner, *base, "expr", "Measure", "Property")
    if prop:
        return {"type": "measure", "value": str(prop)}
    raw = deep_get(v.inner, *base)
    if isinstance(raw, str) and raw:
        return {"type": "literal", "value": raw}
    return None


def tooltip_info(v) -> dict | None:
    """Informativo (i): imagem com `visualLink.tooltip` (literal ou medida)."""
    return _tooltip_at(v, "visualLink", "tooltip")


def help_tooltip(v) -> dict | None:
    """Ajuda (?) do cabecalho: `visualHeaderTooltip.text`. Mecanismo distinto do (i)."""
    return _tooltip_at(v, "visualHeaderTooltip", "text")


def _col_ref(expr) -> str | None:
    if not isinstance(expr, dict):
        return None
    if "Column" in expr:
        entity = deep_get(expr, "Column", "Expression", "SourceRef", "Entity") or ""
        prop = deep_get(expr, "Column", "Property") or ""
        return f"{entity}[{prop}]" if (entity and prop) else (str(prop) if prop else None)
    if "HierarchyLevel" in expr:
        entity = deep_get(expr, "HierarchyLevel", "Expression", "Expression", "SourceRef", "Entity") or ""
        hier = deep_get(expr, "HierarchyLevel", "Expression", "Property") or ""
        level = deep_get(expr, "HierarchyLevel", "Level") or ""
        return f"{entity}[{hier}.{level}]" if entity else (f"{hier}.{level}" if hier else None)
    return None


def _projections(v):
    """(role, projecao) das projecoes ativas do queryState."""
    state = deep_get(v.inner, "query", "queryState", default={})
    if not isinstance(state, dict):
        return
    for role, data in state.items():
        if not isinstance(data, dict):
            continue
        for proj in data.get("projections") or []:
            if isinstance(proj, dict) and proj.get("active") is not False:
                yield role, proj


def _field_ref(proj) -> tuple[bool, str | None]:
    expr = proj.get("field") or proj.get("expr") or {}
    if "Measure" in expr:
        p = deep_get(expr, "Measure", "Property")
        return True, (str(p) if p else None)
    return False, _col_ref(expr)


def display_names(v) -> dict[str, str]:
    """{referencia tecnica: rotulo visivel}. O rotulo mora em `projections[].displayName`.

    `queryRef` e `nativeQueryRef` congelam o estado de criacao da projecao e nao acompanham
    renomeacao: nunca servem de rotulo. Slicer e cartao normalmente nao tem displayName; ali o
    rotulo visivel e o titulo do visual.
    """
    labels: dict[str, str] = {}
    for _role, proj in _projections(v):
        name = proj.get("displayName")
        _is_measure, ref = _field_ref(proj)
        if name and ref and ref not in labels:
            labels[ref] = str(name)
    return labels


def query_fields(v) -> tuple[list[str], list[str]]:
    """(medidas, colunas) do queryState, sem repeticao e na ordem de aparicao."""
    measures: list[str] = []
    columns: list[str] = []
    for _role, proj in _projections(v):
        is_measure, ref = _field_ref(proj)
        target = measures if is_measure else columns
        if ref and ref not in target:
            target.append(ref)
    return measures, columns


_ROLE_CATEGORY = {"Category", "Rows"}
_ROLE_SERIES = {"Series", "Legend"}


def dim_roles(v) -> dict[str, list[str]]:
    """Colunas por papel: 'category' (eixo), 'series' (legenda) e 'other'."""
    result: dict[str, list[str]] = {}
    for role, proj in _projections(v):
        is_measure, ref = _field_ref(proj)
        if is_measure or not ref:
            continue
        key = "category" if role in _ROLE_CATEGORY else "series" if role in _ROLE_SERIES else "other"
        lst = result.setdefault(key, [])
        if ref not in lst:
            lst.append(ref)
    return result


def sync_group(v) -> str | None:
    """Nome do grupo de sincronizacao do slicer (objeto atual ou string legada)."""
    sg = deep_get(v.inner, "syncGroup")
    if isinstance(sg, dict):
        sg = sg.get("groupName")
    if sg is None:
        sg = deep_get(v.inner, "syncSlicerData", "syncGroup")
        if isinstance(sg, dict):
            sg = sg.get("groupName")
    return str(sg) if sg else None


def visual_filters(v) -> list[str]:
    return filters_from_config(v.raw.get("filterConfig"))


# ---------------------------------------------------------------------------
# Classificacao de visualType
# ---------------------------------------------------------------------------

VISUAL_CLASSIFICATION = {
    "slicer": "Filtro", "advancedSlicerVisual": "Filtro", "listSlicer": "Filtro", "textSlicer": "Filtro",
    "cardVisual": "Indicador", "card": "Indicador", "multiRowCard": "Indicador", "kpiVisual": "Indicador",
    "kpi": "Indicador",
    "tableEx": "Tabela", "matrix": "Tabela", "pivotTable": "Tabela",
    "clusteredColumnChart": "Gráfico", "columnChart": "Gráfico", "clusteredBarChart": "Gráfico",
    "barChart": "Gráfico", "lineChart": "Gráfico", "pieChart": "Gráfico",
    "hundredPercentStackedBarChart": "Gráfico", "hundredPercentStackedColumnChart": "Gráfico",
    "hundredPercentStackedAreaChart": "Gráfico", "stackedBarChart": "Gráfico",
    "stackedColumnChart": "Gráfico", "stackedAreaChart": "Gráfico", "areaChart": "Gráfico",
    "funnel": "Gráfico", "lineClusteredColumnComboChart": "Gráfico",
    "lineStackedColumnComboChart": "Gráfico", "treemap": "Gráfico", "map": "Gráfico",
    "azureMap": "Gráfico", "filledMap": "Gráfico", "ribbonChart": "Gráfico",
    "waterfallChart": "Gráfico", "scatterChart": "Gráfico", "bubbleChart": "Gráfico", "gauge": "Gráfico",
    "donutChart": "Verificar", "image": "Verificar", "textbox": "Verificar", "scorecard": "Verificar",
    "actionButton": "Ignorar", "shape": "Ignorar", "basicShape": "Ignorar", "pageNavigator": "Ignorar",
}

IGNORE_REASONS = {
    "actionButton": "botão de ação / navegação",
    "shape": "shape decorativo",
    "basicShape": "shape decorativo",
    "pageNavigator": "navegador de páginas",
}

DOCUMENTABLE = ("Filtro", "Indicador", "Tabela", "Gráfico")


def classify_visual(v) -> tuple[str, str]:
    """(classe, motivo). Classes: Filtro, Indicador, Tabela, Gráfico, Informativo, TítuloGrupo, Ignorar.

    Container de grupo nao passa por aqui: o carregador o separa em `Report.groups`.
    """
    vt = v.visual_type
    cls = VISUAL_CLASSIFICATION.get(vt)
    if cls is None:
        return "Ignorar", f"tipo desconhecido: {vt}"
    if cls == "Ignorar":
        return "Ignorar", IGNORE_REASONS.get(vt, f"tipo {vt}")
    if cls == "Verificar":
        if vt == "image":
            return ("Informativo", "") if tooltip_info(v) else ("Ignorar", "imagem decorativa (sem tooltip)")
        if vt == "textbox":
            return ("TítuloGrupo", "") if v.parent_group else ("Ignorar", "textbox sem parentGroupName")
        if vt == "donutChart":
            _, cols = query_fields(v)
            return ("Gráfico", "") if cols else ("Indicador", "")
        if vt == "scorecard":
            return "Indicador", ""
    return cls, ""


# ---------------------------------------------------------------------------
# Medidas (TMDL)
# ---------------------------------------------------------------------------

_MEASURE_DECL = re.compile(r"^([ \t]*)measure[ \t]+('(?:[^']|'')+'|`[^`]+`|[^=\s]+)[ \t]*=[ \t]*(.*)$")
_TABLE_DECL = re.compile(r"^table[ \t]+(.+?)\s*$")
_META_LINE = re.compile(
    r"^\s*(?:formatString|displayFolder|description|isHidden|lineageTag|sourceLineageTag|summarizeBy"
    r"|changedProperty|dataType|isKey|dataCategory|annotation|extendedProperty|kpi\w*"
    r"|detailRowsDefinition|formatStringDefinition)\b"
)
_DISPLAY_FOLDER = re.compile(r"^\s*displayFolder:\s*(.+?)\s*$")


def _width(s: str) -> int:
    return len(s.expandtabs(4))


def _indent_of(line: str) -> str:
    return line[: len(line) - len(line.lstrip(" \t"))]


def _unquote_name(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == "'" and raw[-1] == "'":
        return raw[1:-1].replace("''", "'")
    return raw.strip("`").strip()


def parse_measures(text: str, table: str = "") -> dict[str, Measure]:
    """Extrai as medidas de um texto TMDL.

    O corpo de uma medida termina na primeira linha nao vazia cuja indentacao seja menor ou igual
    a da palavra `measure` (e o proximo objeto: `column`, `partition`, `table`...). Sem esse corte,
    a ultima medida de um arquivo absorve as definicoes seguintes. Linhas de propriedade
    (`formatString`, `displayFolder`, `lineageTag`...) encerram a expressao.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    out: dict[str, Measure] = {}
    i = 0
    while i < len(lines):
        m = _MEASURE_DECL.match(lines[i])
        if not m:
            i += 1
            continue
        decl_width = _width(m.group(1))
        name = _unquote_name(m.group(2))
        first = m.group(3).rstrip()
        body: list[str] = []
        j = i + 1
        while j < len(lines):
            ln = lines[j]
            if ln.strip() and _width(_indent_of(ln)) <= decl_width:
                break
            body.append(ln)
            j += 1
        expr_lines: list[str] = []
        folder = ""
        in_meta = False
        for ln in body:
            if not in_meta and _META_LINE.match(ln):
                in_meta = True
            if in_meta:
                fm = _DISPLAY_FOLDER.match(ln)
                if fm:
                    folder = fm.group(1).strip("'\"")
            else:
                expr_lines.append(ln)
        expr = textwrap.dedent("\n".join(expr_lines).expandtabs(4)).strip("\n")
        expr = (first + ("\n" + expr if expr.strip() else "")).strip()
        if expr.startswith("```"):
            expr = expr.strip("`").strip()
        expr = re.sub(r"\n{3,}", "\n\n", expr).strip()
        if name and expr:
            out[name] = Measure(name=name, table=table, expression=expr, display_folder=folder)
        i = j
    return out


def load_measures(model_dir: Path) -> dict[str, Measure]:
    """Medidas de um `<nome>.SemanticModel` (TMDL em `definition/**/*.tmdl`)."""
    model_dir = Path(model_dir)
    definition = model_dir / "definition"
    if not definition.is_dir():
        return {}
    measures: dict[str, Measure] = {}
    for f in sorted(definition.rglob("*.tmdl")):
        text = f.read_text(encoding="utf-8-sig", errors="replace")
        table = ""
        for line in text.splitlines():
            tm = _TABLE_DECL.match(line)
            if tm:
                table = _unquote_name(tm.group(1))
                break
        measures.update(parse_measures(text, table))
    return measures
