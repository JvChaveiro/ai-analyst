#!/usr/bin/env python3
"""build_report_inventory.py -- Etapa 1 do pipeline: inventario estrutural de um relatorio.

Extrai mecanicamente TUDO o que nao exige interpretacao (paginas, visuais em ordem de leitura,
campos, titulos, sincronizacao de slicers, filtros, DAX das medidas, tooltips), para que a etapa de
enriquecimento receba um `.md` compacto e nao precise abrir centenas de JSON. Nenhuma frase de
negocio sai daqui.

Uso:
    python -I build_report_inventory.py <pbip> --out <inventario.md>
        [--no-style-check] [--style-regex <regex>]

`<pbip>` e o arquivo `.pbip`, a pasta do projeto ou a pasta `.Report`. O relatorio e lido
direto dos arquivos PBIR (via pbip_model.py), e o modelo e resolvido pelo `definition.pbir`.

A linha `Nomenclatura` mede quantas das medidas referenciadas seguem o estilo da casa
(`--style-regex`, padrao `.+__.+`) e vira o aviso "fora do estilo da casa"; `--no-style-check` a
omite (convencao propria do cliente).

Limitacao conhecida: "slicer de escopo visual" e uma heuristica (slicer dentro de um grupo que
tambem contem grafico, tabela ou indicador). Ela depende de o relatorio agrupar as camadas dessa
forma; o cruzamento com `visualInteractions` do page.json seria mais robusto.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbip_model as pm  # noqa: E402

DEFAULT_STYLE_REGEX = r".+__.+"


@dataclass
class Row:
    """Um visual e o que o inventario descobriu sobre ele."""
    v: pm.Visual
    cls: str = ""
    reason: str = ""
    informativo: dict | None = None
    help: dict | None = None
    filters: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Associacao de informativos (i), slicers de escopo, sincronizacao
# ---------------------------------------------------------------------------

def associate_informativos(informativos: list[Row], documentable: list[Row]) -> None:
    """Liga cada (i) ao visual cujo retangulo contem o centro da imagem (o menor, se varios).

    Candidatos: os documentaveis do mesmo grupo; sem grupo, todos da pagina. Sem retangulo que
    contenha, vale a menor distancia centro a centro.
    """
    for info in informativos:
        tip = pm.tooltip_info(info.v)
        info.informativo = tip
        same = [d for d in documentable if info.v.parent_group and d.v.parent_group == info.v.parent_group]
        candidates = same or documentable
        if not candidates:
            continue
        cx = info.v.abs_x + info.v.width / 2
        cy = info.v.abs_y + info.v.height / 2
        containing = [
            d for d in candidates
            if d.v.abs_x <= cx <= d.v.abs_x + d.v.width and d.v.abs_y <= cy <= d.v.abs_y + d.v.height
        ]
        if containing:
            target = min(containing, key=lambda d: d.v.width * d.v.height)
        else:
            target = min(candidates, key=lambda d: math.hypot(
                cx - (d.v.abs_x + d.v.width / 2), cy - (d.v.abs_y + d.v.height / 2)))
        if target.informativo is None:
            target.informativo = tip


def identify_scope_slicers(rows: list[Row]) -> set[str]:
    """Slicers dentro de um grupo que tambem contem grafico, tabela ou indicador (heuristica)."""
    classes: dict[str, set[str]] = {}
    for r in rows:
        if r.v.parent_group and r.cls not in ("Ignorar", "TítuloGrupo", "Informativo"):
            classes.setdefault(r.v.parent_group, set()).add(r.cls)
    mixed = {g for g, c in classes.items() if "Filtro" in c and c - {"Filtro"}}
    return {r.v.name for r in rows if r.cls == "Filtro" and r.v.parent_group in mixed}


def build_syncgroup_map(pages: list[dict]) -> dict[str, list[str]]:
    """{grupo de sincronizacao: paginas que o usam}. So sincroniza de fato com mais de uma pagina."""
    result: dict[str, list[str]] = {}
    for page in pages:
        for r in page["documentable"]:
            if r.cls == "Filtro":
                sg = pm.sync_group(r.v)
                if sg:
                    names = result.setdefault(sg, [])
                    if page["display_name"] not in names:
                        names.append(page["display_name"])
    return result


# ---------------------------------------------------------------------------
# Processamento de pagina
# ---------------------------------------------------------------------------

def process_page(report: pm.Report, page: pm.Page, page_num: int) -> dict:
    groups = report.groups_of(page.folder)
    rows = [Row(v) for v in report.visuals_of(page.folder)]
    for r in rows:
        r.cls, r.reason = pm.classify_visual(r.v)
        r.help = pm.help_tooltip(r.v)
        r.filters = pm.visual_filters(r.v)

    group_titles = {g.name: g.display_name for g in groups.values() if g.display_name}
    for r in rows:   # o texto de um textbox no grupo sobrescreve o nome do grupo
        if r.cls == "TítuloGrupo":
            text = pm.textbox_text(r.v)
            if text:
                group_titles[r.v.parent_group] = text

    informativos = [r for r in rows if r.cls == "Informativo"]
    documentable = [r for r in rows if r.cls in pm.DOCUMENTABLE]
    associate_informativos(informativos, documentable)

    group_textboxes: dict[str, dict] = {}
    for r in rows:
        if r.v.visual_type == "textbox" and r.v.parent_group and r.v.parent_group not in group_textboxes:
            title, text = pm.visual_title(r.v), pm.textbox_text(r.v)
            if title or text:
                group_textboxes[r.v.parent_group] = {"title": title, "text": text}

    occupied = {r.v.parent_group for r in rows} | {g.parent_group for g in groups.values()}
    ignored = [
        {"type": r.v.visual_type, "x": r.v.abs_x, "y": r.v.abs_y, "reason": r.reason or r.cls}
        for r in rows if r.cls in ("Ignorar", "TítuloGrupo")
    ] + [
        {"type": "grupo", "x": g.abs_x, "y": g.abs_y, "reason": "container de grupo sem visuais"}
        for g in groups.values() if g.name not in occupied
    ]
    ordered = pm.reading_order([r.v for r in documentable])
    by_name = {r.v.name: r for r in documentable}
    return {
        "page_num": page_num,
        "display_name": page.display_name,
        "folder": page.folder,
        "hidden": page.hidden,
        "is_tooltip": page.is_tooltip,
        "width": page.width,
        "height": page.height,
        "filters": page.filters,
        "documentable": [by_name[v.name] for v in ordered],
        "ignored": ignored,
        "informativos": informativos,
        "group_titles": group_titles,
        "group_parents": {g.name: g.parent_group for g in groups.values()},
        "group_textboxes": group_textboxes,
        "scope_slicers": identify_scope_slicers(rows),
        "name_to_abs": {**{r.v.name: (r.v.abs_x, r.v.abs_y) for r in rows},
                        **{g.name: (g.abs_x, g.abs_y) for g in groups.values()}},
        "name_to_rel": {**{r.v.name: (r.v.x, r.v.y) for r in rows},
                        **{g.name: (g.x, g.y) for g in groups.values()}},
    }


# ---------------------------------------------------------------------------
# Formatacao
# ---------------------------------------------------------------------------

def fmt_pos(r: Row) -> str:
    return f"[y:{int(r.v.abs_y)}, x:{int(r.v.abs_x)}]"


def _ref(ref: str, labels: dict[str, str]) -> str:
    label = labels.get(ref)
    return f'"{label}" (`{ref}`)' if label else f"`{ref}`"


def _dax_literal(name: str, dax_map: dict) -> str | None:
    m = dax_map.get(name)
    if not m:
        return None
    lit = re.match(r'^["\'](.+)["\']$', m.expression.strip())
    return lit.group(1) if lit else None


def _tooltip_inline(inf: dict | None, dax_map: dict) -> str:
    if not inf:
        return "(i): não"
    if inf["type"] == "literal":
        return f'(i): sim → "{inf["value"]}"'
    lit = _dax_literal(inf["value"], dax_map)
    if lit:
        return f'(i): sim (medida: `{inf["value"]}` → "{lit}")'
    return f'(i): sim (medida: `{inf["value"]}`)'


def _help_lines(r: Row, dax_map: dict) -> list[str]:
    ht = r.help
    if not ht:
        return []
    if ht["type"] == "literal":
        value = str(ht["value"]).replace("''", "'")
        blocks = [b.strip() for b in re.split(r"[\r\n]+", value) if b.strip()]
        return [f'   → ajuda (?): "{" | ".join(blocks)}"']
    lit = _dax_literal(ht["value"], dax_map)
    if lit:
        return [f'   → ajuda (?): medida `{ht["value"]}` → "{lit}"']
    return [f'   → ajuda (?): medida `{ht["value"]}`']


def _tail(r: Row, dax_map: dict) -> list[str]:
    lines = [f"   → filtro: {f}" for f in r.filters]
    return lines + _help_lines(r, dax_map)


def _join(items: list[str], labels: dict[str, str]) -> str:
    return ", ".join(_ref(i, labels) for i in items)


def fmt_filtro(r: Row, sg_map: dict, dax_map: dict) -> list[str]:
    measures, columns = pm.query_fields(r.v)
    labels = pm.display_names(r.v)
    parts = [f"{fmt_pos(r)} {r.v.visual_type}"]
    field_ = columns[0] if columns else (measures[0] if measures else None)
    if field_:
        parts.append(f"{'campo' if columns else 'medida'}: {_ref(field_, labels)}")
    title = pm.visual_title(r.v)
    if title:
        parts.append(f'título: "{title}"')
    sg = pm.sync_group(r.v)
    if sg:
        pages = sg_map.get(sg, [])
        parts.append(f'syncGroup: "{sg}"' + (f" — sync: {', '.join(pages)}" if len(pages) > 1 else ""))
    else:
        parts.append("syncGroup: null")
    return [" — ".join(parts)] + _tail(r, dax_map)


def fmt_indicador(r: Row, dax_map: dict) -> list[str]:
    measures, columns = pm.query_fields(r.v)
    labels = pm.display_names(r.v)
    parts = [f"{fmt_pos(r)} {r.v.visual_type}"]
    if measures:
        parts.append(("medida: " if len(measures) == 1 else "medida(s): ") + _join(measures, labels))
    if columns:
        parts.append("eixo: " + _join(columns, labels))
    title = pm.visual_title(r.v)
    if title:
        parts.append(f'título: "{title}"')
    parts.append(_tooltip_inline(r.informativo, dax_map))
    return [" — ".join(parts)] + _tail(r, dax_map)


def fmt_grafico_tabela(r: Row, dax_map: dict) -> list[str]:
    measures, _ = pm.query_fields(r.v)
    roles = pm.dim_roles(r.v)
    labels = pm.display_names(r.v)
    parts = [f"{fmt_pos(r)} {r.v.visual_type}"]
    if measures:
        parts.append(("medida: " if len(measures) == 1 else "medidas: ") + _join(measures, labels))
    if roles.get("category"):
        parts.append("eixo: " + _join(roles["category"], labels))
    if roles.get("series"):
        parts.append("legenda: " + _join(roles["series"], labels))
    other = roles.get("other", [])
    if other:
        parts.append(("eixo: " if len(other) == 1 else "eixos: ") + _join(other, labels))
    title = pm.visual_title(r.v)
    if title:
        parts.append(f'título: "{title}"')
    parts.append(_tooltip_inline(r.informativo, dax_map))
    return [" — ".join(parts)] + _tail(r, dax_map)


def render_group_header(gid: str, page: dict, with_textbox: bool) -> str:
    titles, name_to_abs = page["group_titles"], page["name_to_abs"]
    name = titles.get(gid, "")
    abs_pos = name_to_abs.get(gid, (0, 0))
    name_part = f'"{name}"' if name else "(sem nome)"
    parent_id = page["group_parents"].get(gid)
    if parent_id:
        rel = page["name_to_rel"].get(gid, abs_pos)
        pos_part = f"pos: x={int(rel[0])}, y={int(rel[1])} → abs: x={int(abs_pos[0])}, y={int(abs_pos[1])}"
    else:
        pos_part = f"pos grupo: x={int(abs_pos[0])}, y={int(abs_pos[1])}"
    tb_note = ""
    if with_textbox:
        tb = page["group_textboxes"].get(gid)
        if tb:
            parts = []
            if tb.get("title"):
                parts.append(f'título: "{tb["title"]}"')
            if tb.get("text"):
                parts.append(f'texto: "{tb["text"]}"')
            tb_note = f' — textbox ({"; ".join(parts)})' if parts else " — textbox (sem conteúdo legível)"
        else:
            tb_note = " — sem textbox"
    if parent_id:
        parent_name = titles.get(parent_id, "")
        parent_part = f'parentGroupName: "{parent_name}" [{parent_id}]' if parent_name else f"parentGroupName: [{parent_id}]"
        return f"**Sub-grupo: {name_part} (name: {gid}, {parent_part}, {pos_part}){tb_note}**"
    return f"Grupo: {name_part} (name: {gid}, {pos_part}){tb_note}"


def render_section(title: str, rows: list[Row], page: dict, formatter, empty_msg: str,
                   scope: set[str] | None = None, with_textbox: bool = True) -> list[str]:
    lines = [f"### {title}", ""]
    scope_rows: list[Row] = []
    if scope:
        scope_rows = [r for r in rows if r.v.name in scope]
        rows = [r for r in rows if r.v.name not in scope]
    if not rows and not scope_rows:
        return lines + [empty_msg, ""]

    grouped: dict[str, list[Row]] = {}
    loose: list[Row] = []
    for r in rows:
        (grouped.setdefault(r.v.parent_group, []) if r.v.parent_group else loose).append(r)
    counter = 1
    for gid, members in grouped.items():
        lines += [render_group_header(gid, page, with_textbox), ""]
        for r in members:
            vl = formatter(r)
            lines += [f"{counter}. {vl[0]}"] + vl[1:]
            counter += 1
        lines.append("")
    if loose:
        if grouped:
            lines += ["**Sem grupo:**", ""]
        for r in loose:
            vl = formatter(r)
            lines += [f"{counter}. {vl[0]}"] + vl[1:]
            counter += 1
        lines.append("")
    if scope_rows:
        lines += ["**Slicers de escopo visual** (filtram apenas os gráficos do seu próprio grupo — na "
                  "documentação final, documentar como filtro dentro do grupo ao qual pertencem, não na "
                  "tabela global de filtros):", ""]
        for r in scope_rows:
            measures, columns = pm.query_fields(r.v)
            fld = columns[0] if columns else (measures[0] if measures else "?")
            sg = pm.sync_group(r.v)
            grp = page["group_titles"].get(r.v.parent_group, r.v.parent_group)
            lines.append(f'- slicer `{fld}` → grupo "{grp}"' + (f' — syncGroup: "{sg}"' if sg else ""))
        lines.append("")
    return lines


def render_page(page: dict, sg_map: dict, dax_map: dict) -> list[str]:
    if page["hidden"]:
        visibility = "oculta:tooltip" if page["is_tooltip"] else "oculta:suporte"
    else:
        visibility = "visível"
    lines = [f"## Página {page['page_num']}: {page['display_name']} [{visibility}]", ""]
    if page["width"] and page["height"]:
        lines += [f"Dimensões: {int(page['width'])} × {int(page['height'])}", ""]
    for f in page["filters"]:
        lines.append(f"**Filtro de página:** {f}")
    if page["filters"]:
        lines.append("")

    doc = page["documentable"]
    scope = page["scope_slicers"]
    lines += render_section("Filtros", [r for r in doc if r.cls == "Filtro"], page,
                            lambda r: fmt_filtro(r, sg_map, dax_map), "_(nenhum filtro identificado)_",
                            scope=scope, with_textbox=False)
    lines += render_section("Indicadores", [r for r in doc if r.cls == "Indicador"], page,
                            lambda r: fmt_indicador(r, dax_map), "_(nenhum indicador identificado)_")
    lines += render_section("Gráficos e Tabelas", [r for r in doc if r.cls in ("Gráfico", "Tabela")], page,
                            lambda r: fmt_grafico_tabela(r, dax_map), "_(nenhum gráfico ou tabela identificado)_")
    lines += ["### Ignorados", ""]
    if not page["ignored"]:
        lines.append("_(nenhum)_")
    for ig in page["ignored"]:
        lines.append(f"- [{ig['type']}] [y:{int(ig['y'])}, x:{int(ig['x'])}] — motivo: {ig['reason']}")
    return lines + ["", "---", ""]


def render_dax_appendix(referenced: list[str], dax_map: dict) -> list[str]:
    relevant = [(m, dax_map[m]) for m in referenced if m in dax_map]
    if not relevant:
        return []
    lines = ["---", "", "## Apêndice: Expressões DAX", "",
             "_Medidas referenciadas no relatório, extraídas do modelo semântico._",
             "_Use como referência para redigir os campos **Regra** e descrições na Etapa 2._", ""]
    for name, measure in relevant:
        lines += [f"### `{name}`", "```dax", measure.expression, "```", ""]
    return lines


def style_status(measures: list[str], regex: str) -> str:
    """Aderencia das medidas referenciadas ao estilo da casa (>= 0,8 refatorado; >= 0,3 parcial)."""
    if not measures:
        return "sem medidas para verificar"
    pattern = re.compile(regex)
    hits = sum(1 for m in measures if pattern.match(m))
    ratio = hits / len(measures)
    if ratio >= 0.8:
        return f"no estilo da casa — medidas seguem o padrão `{regex}`"
    if ratio >= 0.3:
        return f"parcialmente no estilo da casa ({hits}/{len(measures)} medidas seguem `{regex}`)"
    return f"fora do estilo da casa — medidas não seguem o padrão `{regex}`"


# ---------------------------------------------------------------------------
# Orquestracao
# ---------------------------------------------------------------------------

def build_inventory(pbip: Path, out: Path, style_check: bool = True,
                    style_regex: str = DEFAULT_STYLE_REGEX) -> Path:
    report_dir = pm.find_report_dir(pbip)
    report = pm.load_report(report_dir)
    model_dir = pm.resolve_model(report_dir)
    dax_map = pm.load_measures(model_dir) if model_dir else {}
    if not report.pages:
        raise ValueError(f"{report_dir.name}: nenhuma página encontrada")

    pages = [process_page(report, p, i) for i, p in enumerate(report.pages, 1)]
    sg_map = build_syncgroup_map(pages)

    referenced: list[str] = []
    seen: set[str] = set()

    def add(name):
        if name and name not in seen:
            seen.add(name)
            referenced.append(name)

    for page in pages:
        for r in page["documentable"]:
            for m in pm.query_fields(r.v)[0]:
                add(m)
            for tip in (r.informativo, r.help):
                if tip and tip["type"] == "measure":
                    add(tip["value"])
        for info in page["informativos"]:
            if info.informativo and info.informativo["type"] == "measure":
                add(info.informativo["value"])

    total_doc = sum(len(p["documentable"]) for p in pages)
    total_ign = sum(len(p["ignored"]) for p in pages)
    lines = [f"# Inventário: {report.name}", "", f"Gerado em: {date.today().isoformat()}",
             f"Projeto: {report_dir.name}"]
    if dax_map:
        lines.append(f"Modelo semântico: {model_dir.name} ({len(dax_map)} medidas)")
    lines += ["", f"**Páginas:** {len(pages)}", f"**Visuais documentáveis:** {total_doc}",
              f"**Visuais ignorados/containers:** {total_ign}"]
    if style_check:
        lines.append(f"**Nomenclatura:** {style_status(referenced, style_regex)}")
    lines += ["", "---", ""]

    info_lines = [f"- **Filtro de nível de relatório:** {f}" for f in report.filters]
    active = next((i for i, p in enumerate(report.pages) if p.folder == report.active_page), None)
    if active not in (None, 0):
        info_lines.append(f'- **Página ativa ao abrir:** "{report.pages[active].display_name}" '
                          f'(não é a primeira página — o usuário é direcionado diretamente para ela)')
    if info_lines:
        lines += ["## Informações Relevantes", ""] + info_lines + ["", "---", ""]
    for page in pages:
        lines += render_page(page, sg_map, dax_map)
    lines += render_dax_appendix(referenced, dax_map)
    for w in report.warnings:
        print(f"   [AVISO] {w}")

    content = "\n".join(lines).replace(" ", "\n").replace(" ", "\n")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8", newline="\n")
    with_dax = len([m for m in referenced if m in dax_map])
    print(f"   [ok] {out.name}  —  {total_doc} visuais, {with_dax}/{len(referenced)} medidas com DAX  —  "
          f"{out.stat().st_size / 1024:.1f} KB")
    return out


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="build_report_inventory.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("pbip", help=".pbip, pasta do projeto ou pasta .Report")
    ap.add_argument("--out", required=True, help="arquivo .md do inventário")
    ap.add_argument("--no-style-check", action="store_true", help="omite a linha Nomenclatura")
    ap.add_argument("--style-regex", default=DEFAULT_STYLE_REGEX, help="padrão de nome de medida da casa")
    args = ap.parse_args(argv)
    try:
        build_inventory(Path(args.pbip), Path(args.out), not args.no_style_check, args.style_regex)
    except (FileNotFoundError, ValueError) as e:
        print(f"[ERRO] {e}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
