"""Testes do audit_conventions.py e do audit_model.py com fixtures sintéticas.

Toda fixture vive em pasta com espaço e acento (Restrição 15).
"""
import json
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
AUDIT = SCRIPTS / "audit_conventions.py"
MODEL = SCRIPTS / "audit_model.py"


def run(script, *args, expect=None):
    r = subprocess.run(
        [sys.executable, "-I", str(script), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8",
    )
    if expect is not None:
        assert r.returncode == expect, r.stdout + r.stderr
    return r


def lit(value):
    return {"expr": {"Literal": {"Value": value}}}


def visual(name, vtype, x, y, w, h, z, *, title=None, show=None, parent=None,
           fields=(), sort=None, search=None, padding=None):
    container = {}
    title_props = {}
    if title is not None:
        title_props["text"] = lit("'%s'" % title)
    if show is not None:
        title_props["show"] = lit("true" if show else "false")
    if title_props:
        container["title"] = [{"properties": title_props}]
    for lado, valor in (padding or {}).items():
        container.setdefault("padding", [{"properties": {}}])[0]["properties"][lado] = lit("%sD" % valor)
    j = {
        "name": name,
        "position": {"x": x, "y": y, "width": w, "height": h, "z": z},
        "visual": {"visualType": vtype, "visualContainerObjects": container},
    }
    if parent:
        j["parentGroupName"] = parent
    if fields:
        j["visual"]["query"] = {"queryState": {"Values": {"projections": [
            {"field": {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}}
            for t, c in fields]}}}
        if sort:
            j["visual"]["query"]["sortDefinition"] = {"sort": [{"direction": sort}]}
    if search is not None:
        j["visual"]["objects"] = {"general": [{"properties": {"selfFilterEnabled": lit(str(search).lower())}}]}
    return j


def group(name, display, x, y, w, h, z, parent=None):
    j = {"name": name, "position": {"x": x, "y": y, "width": w, "height": h, "z": z},
         "visualGroup": {"displayName": display, "groupMode": "ScaleMode"}}
    if parent:
        j["parentGroupName"] = parent
    return j


def build_report(base, nodes, interactions=None):
    """Cria <base>/Área de Teste 01/relatório x.Report com a página 'p1' e devolve a pasta .Report."""
    rep = base / "Área de Teste 01" / "relatório x.Report"
    pdir = rep / "definition" / "pages"
    (pdir / "p1" / "visuals").mkdir(parents=True)
    (pdir / "pages.json").write_text(json.dumps({"pageOrder": ["p1"]}), encoding="utf-8")
    page = {"name": "p1", "displayName": "Página 1", "width": 1400, "height": 900}
    if interactions:
        page["visualInteractions"] = interactions
    (pdir / "p1" / "page.json").write_text(json.dumps(page, ensure_ascii=False), encoding="utf-8")
    (rep / "definition" / "report.json").write_text(
        json.dumps({"objects": {"outspacePane": [{"properties": {"visible": lit("false")}}]}}),
        encoding="utf-8")
    for n in nodes:
        d = pdir / "p1" / "visuals" / n["name"]
        d.mkdir()
        (d / "visual.json").write_text(json.dumps(n, ensure_ascii=False), encoding="utf-8")
    return rep


def lines_with(stdout, texto):
    return [ln for ln in stdout.splitlines() if texto in ln]


def test_registered_title_by_state_not_type(tmp_path):
    rep = build_report(tmp_path, [
        visual("bar00000000000000000", "barChart", 0, 0, 100, 100, 1, show=False),
        visual("slc00000000000000000", "slicer", 0, 100, 100, 50, 2, show=True, search=True),
        visual("txt00000000000000000", "textbox", 0, 200, 100, 50, 3),
        visual("col00000000000000000", "columnChart", 0, 300, 100, 100, 4),
        visual("ok000000000000000000", "shape", 0, 400, 100, 50, 5, title="divider"),
    ])
    r = run(AUDIT, rep)
    corpo = r.stdout
    assert lines_with(corpo, "§17.A"), corpo
    assert lines_with(corpo, "bar00000"), "título desligado na instância, sem texto: deve acusar"
    assert lines_with(corpo, "txt00000"), "título desligado pelo tema, sem texto: deve acusar"
    assert not lines_with(corpo, "slc00000"), "título visível: não precisa de registro"
    assert not lines_with(corpo, "col00000"), "gráfico com título do tema: não precisa de registro"
    assert not lines_with(corpo, "ok000000")


def test_z_not_compared_between_same_rect_siblings(tmp_path):
    rep = build_report(tmp_path, [
        visual("a0000000000000000000", "barChart", 0, 0, 100, 100, 5000, title="a"),
        visual("b0000000000000000000", "lineChart", 0, 0, 100, 100, 1000, title="b"),
    ])
    r = run(AUDIT, rep)
    assert "§17.B" not in r.stdout, r.stdout

    rep2 = build_report(tmp_path / "outro", [
        visual("c0000000000000000000", "barChart", 0, 0, 100, 100, 5000, title="c"),
        visual("d0000000000000000000", "lineChart", 0, 200, 100, 100, 1000, title="d"),
    ])
    r2 = run(AUDIT, rep2)
    assert "§17.B" in r2.stdout, "controle: z menor embaixo continua sendo desvio"


def test_overlap_not_counted_as_second_title(tmp_path):
    nodes = [
        group("g1000000000000000000", "group - Sales", 0, 0, 400, 300, 1),
        visual("c1000000000000000000", "barChart", 0, 0, 300, 300, 2, title="Sales", parent="g1000000000000000000"),
        visual("c2000000000000000000", "lineChart", 0, 0, 300, 300, 3, title="Sales", parent="g1000000000000000000"),
        visual("s1000000000000000000", "slicer", 300, 0, 100, 300, 4, title="sales_filter",
               parent="g1000000000000000000", search=True),
    ]
    r = run(AUDIT, build_report(tmp_path, nodes))
    assert not lines_with(r.stdout, "group - Sales"), r.stdout

    nodes2 = [
        group("g2000000000000000000", "group - Sales", 0, 0, 800, 300, 1),
        visual("c3000000000000000000", "barChart", 0, 0, 300, 300, 2, title="a", parent="g2000000000000000000"),
        visual("c4000000000000000000", "lineChart", 400, 0, 300, 300, 3, title="b", parent="g2000000000000000000"),
    ]
    r2 = run(AUDIT, build_report(tmp_path / "outro", nodes2))
    assert lines_with(r2.stdout, "group - Sales"), "controle: dois gráficos lado a lado não são composto"


def slicer_report(base, fields, **kw):
    return build_report(base, [visual("sl000000000000000000", "slicer", 0, 0, 200, 60, 1,
                                      title="filtro", fields=fields, **kw)])


def test_config_override_turns_rule_off(tmp_path):
    rep = slicer_report(tmp_path, [("dim_x", "name")])
    assert lines_with(run(AUDIT, rep).stdout, "§18.B"), "default: barra de pesquisa acusa"

    cfg = tmp_path / "Configuração" / "cliente.json"
    cfg.parent.mkdir()
    cfg.write_text(json.dumps({"rules": {"search_bar": "off"}}), encoding="utf-8")
    r = run(AUDIT, rep, "--config", cfg, expect=0)
    assert "§18.B" not in r.stdout

    # regra de fato não desliga: interação órfã segue como ERRO
    cfg.write_text(json.dumps({"rules": {"orphan_interaction": "off"}}), encoding="utf-8")
    rep2 = build_report(tmp_path / "outro", [
        visual("v0000000000000000000", "barChart", 0, 0, 100, 100, 1, title="v")],
        interactions=[{"source": "v0000000000000000000", "target": "fantasma", "type": "NoFilter"}])
    r2 = run(AUDIT, rep2, "--config", cfg, expect=1)
    assert "ERRO" in r2.stdout and "§12" in r2.stdout


def test_period_regex_configurable(tmp_path):
    rep = slicer_report(tmp_path, [("dim_date", "fiscal_cycle")], search=True)
    assert "§18.A" not in run(AUDIT, rep).stdout

    cfg = tmp_path / "Configuração" / "cliente.json"
    cfg.parent.mkdir()
    cfg.write_text(json.dumps({"period_columns_regex": ["cycle"]}), encoding="utf-8")
    assert "§18.A" in run(AUDIT, rep, "--config", cfg).stdout

    rep_ok = slicer_report(tmp_path / "ok", [("dim_date", "fiscal_cycle")], search=True, sort="Descending")
    assert "§18.A" not in run(AUDIT, rep_ok, "--config", cfg).stdout


def test_theme_found_via_plugin_root():
    r = run(AUDIT, "--theme")
    assert "default_theme" in r.stdout, r.stdout + r.stderr


# ----------------------------------------------------------------- audit_model

TABLE_SALES = """table fact_sales
\tcolumn sales_sk
\t\tdataType: int64

\tpartition fact_sales = m
\t\tmode: import
\t\tsource = let a = 1 in a
"""

TABLE_MEASURE = """table measure
\tmeasure 'Total Sales' = SUM(fact_sales[amount])
\t\tdisplayFolder: sales

\tmeasure sales__sum = SUM(fact_sales[amount])
\t\tdisplayFolder: sales
"""


def build_model(base):
    proj = base / "Área de Teste 01" / "demo"
    d = proj / "modelo.SemanticModel" / "definition"
    (d / "tables").mkdir(parents=True)
    (d / "tables" / "fact_sales.tmdl").write_text(TABLE_SALES, encoding="utf-8")
    (d / "tables" / "measure.tmdl").write_text(TABLE_MEASURE, encoding="utf-8")
    (d / "model.tmdl").write_text("model Model\n\tculture: pt-BR\n", encoding="utf-8")
    rep = proj / "modelo.Report"
    (rep / "definition").mkdir(parents=True)
    (rep / "definition.pbir").write_text('{"datasetReference": {"byPath": {"path": "../modelo.SemanticModel"}}}',
                                         encoding="utf-8")
    (rep / "definition" / "report.json").write_text("{}", encoding="utf-8")
    (proj / "modelo.pbip").write_text("{}", encoding="utf-8")
    return proj


def nomes_fora_do_padrao(saida):
    checks = next(iter(saida["models"].values()))["checks"]
    rotulos = [k for k in checks if "nome de medida" in k]
    return sorted(v for k in rotulos for v in checks[k])


def test_audit_model_uses_config_regex(tmp_path):
    proj = build_model(tmp_path)
    out = tmp_path / "Saída" / "modelo.json"
    out.parent.mkdir()
    run(MODEL, proj, "--out", out, expect=0)
    assert nomes_fora_do_padrao(json.loads(out.read_text(encoding="utf-8"))) == ["Total Sales"]

    cfg = tmp_path / "Configuração" / "cliente.json"
    cfg.parent.mkdir()
    cfg.write_text(json.dumps({"measure_regex": r"^[A-Z][A-Za-z ]+$"}), encoding="utf-8")
    run(MODEL, proj / "modelo.pbip", "--out", out, "--config", cfg, expect=0)
    assert nomes_fora_do_padrao(json.loads(out.read_text(encoding="utf-8"))) == ["sales__sum"]


def test_audit_model_exclude_dirs_and_default_has_no_house_values(tmp_path):
    build_model(tmp_path)
    out = tmp_path / "Saída" / "modelo.json"
    out.parent.mkdir()
    cfg = tmp_path / "Configuração" / "cliente.json"
    cfg.parent.mkdir()
    cfg.write_text(json.dumps({"exclude_dirs": ["demo"]}), encoding="utf-8")
    run(MODEL, tmp_path / "Área de Teste 01", "--out", out, "--config", cfg, expect=0)
    assert json.loads(out.read_text(encoding="utf-8"))["models"] == {}
    default = (SCRIPTS / "audit-config.default.json").read_text(encoding="utf-8")
    for termo in ("homolog", "consultorias", "presentation", "user" + "ScopedRole"):
        assert termo not in default
