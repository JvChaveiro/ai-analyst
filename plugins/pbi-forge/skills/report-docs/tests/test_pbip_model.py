"""Testes do parser unico de PBIR/TMDL (pbip_model.py)."""
import json
from pathlib import Path

import pbip_model as pm


def load(project: Path) -> pm.Report:
    return pm.load_report(pm.find_report_dir(project))


def page_by_name(report: pm.Report, name: str) -> pm.Page:
    return next(p for p in report.pages if p.display_name == name)


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")


# --- paginas -----------------------------------------------------------------

def test_pages_follow_pages_json_order(project):
    report = load(project)
    assert [p.display_name for p in report.pages] == ["Visão Geral", "Detalhe", "Dica de Vendas"]
    assert report.active_page == "detail"
    assert report.name == "sales_demo"


def test_tooltip_page_detected_by_type_key(project):
    report = load(project)
    assert page_by_name(report, "Dica de Vendas").is_tooltip is True
    assert page_by_name(report, "Detalhe").is_tooltip is False   # oculta, mas nao e tooltip


def test_tooltip_page_falls_back_to_legacy_pagetype(project):
    page_json = project / "sales_demo.Report/definition/pages/detail/page.json"
    data = json.loads(page_json.read_text(encoding="utf-8"))
    data["pageType"] = "Tooltip"
    write_json(page_json, data)
    assert page_by_name(load(project), "Detalhe").is_tooltip is True


def test_hidden_page_reads_both_spellings(project):
    page_json = project / "sales_demo.Report/definition/pages/overview/page.json"
    data = json.loads(page_json.read_text(encoding="utf-8"))
    data["hiddenInViewMode"] = True          # grafia legada
    write_json(page_json, data)
    report = load(project)
    assert page_by_name(report, "Visão Geral").hidden is True    # legada
    assert page_by_name(report, "Detalhe").hidden is True         # atual (visibility)


def test_pages_without_order_fall_back_to_alphabetical_with_warning(project):
    pages_json = project / "sales_demo.Report/definition/pages/pages.json"
    write_json(pages_json, {"activePageName": "overview"})
    report = load(project)
    assert [p.folder for p in report.pages] == ["detail", "overview", "tip"]
    assert any("alfab" in w for w in report.warnings)


def test_report_and_page_filters(project):
    report = load(project)
    assert report.filters == ["`dim_date[year]` >= 2024"]    # sufixo L do PBIR some


# --- grupos e posicao --------------------------------------------------------

def test_group_container_is_group_not_unknown(project):
    report = load(project)
    page = page_by_name(report, "Visão Geral").folder
    groups = report.groups_of(page)
    assert {"grp_outer", "grp_inner", "grp_empty"} <= set(groups)
    assert groups["grp_inner"].display_name == "Totais"
    assert groups["grp_inner"].parent_group == "grp_outer"
    assert all(v.visual_type != "unknown" for v in report.visuals)
    assert "grp_outer" not in {v.name for v in report.visuals}


def test_absolute_position_sums_group_chain(project):
    report = load(project)
    page = page_by_name(report, "Visão Geral").folder
    chart = next(v for v in report.visuals_of(page) if v.name == "v_chart")
    # visual (10, 5) em grp_inner (20, 30) dentro de grp_outer (100, 100)
    assert pm.absolute_position(chart, report.groups_of(page)) == (130.0, 135.0)
    assert (chart.abs_x, chart.abs_y) == (130.0, 135.0)


def test_absolute_position_accepts_list_and_survives_cycle():
    a = pm.Group(name="a", page="p", x=10, y=10, parent_group="b")
    b = pm.Group(name="b", page="p", x=1, y=1, parent_group="a")
    v = pm.Visual(name="v", page="p", visual_type="card", x=5, y=5, parent_group="a")
    x, y = pm.absolute_position(v, [a, b])    # ciclo a -> b -> a nao pode travar
    assert (x, y) == (16.0, 16.0)


def test_reading_order_band_50_not_taborder(project):
    report = load(project)
    page = page_by_name(report, "Visão Geral").folder
    cards = [v for v in report.visuals_of(page) if v.visual_type == "cardVisual"]
    tab = {v.name: v.raw["position"]["tabOrder"] for v in cards}
    assert tab["v_card"] > tab["v_card2"]            # tabOrder invertido em relacao a tela
    assert [v.name for v in pm.reading_order(cards)] == ["v_card", "v_card2"]


def test_reading_order_groups_close_y_in_the_same_band():
    def v(name, x, y):
        return pm.Visual(name=name, page="p", visual_type="card", x=x, y=y, abs_x=x, abs_y=y)
    a, b, c = v("a", 300, 100), v("b", 100, 120), v("c", 50, 200)    # y 100 e 120 caem na faixa 100
    assert [x.name for x in pm.reading_order([a, b, c])] == ["b", "a", "c"]
    assert [x.name for x in pm.reading_order([a, b, c], band=10)] == ["a", "b", "c"]


# --- campos de visual --------------------------------------------------------

def test_label_uses_projection_displayname_not_queryref(project):
    report = load(project)
    chart = next(v for v in report.visuals if v.name == "v_chart")
    labels = pm.display_names(chart)
    assert labels == {"dim_product[category]": "Categoria", "sales__sum": "Vendas"}
    assert "old_category" not in " ".join(labels.values())


def test_query_fields_split_measures_columns_and_roles(project):
    chart = next(v for v in load(project).visuals if v.name == "v_chart")
    assert pm.query_fields(chart) == (["sales__sum"], ["dim_product[category]"])
    assert pm.dim_roles(chart) == {"category": ["dim_product[category]"]}


def test_visual_title_and_textbox_text(project):
    report = load(project)
    by = {v.name: v for v in report.visuals}
    assert pm.visual_title(by["v_card"]) == "Total de vendas"
    assert pm.visual_title(by["v_btn"]) == ""
    assert pm.textbox_text(by["tb_title"]) == "Resumo de vendas"


def test_visual_title_unescapes_doubled_quotes():
    inner = {"visualContainerObjects": {"title": [{"properties": {"text": {"expr": {"Literal": {
        "Value": "'Vendas d''água'"}}}}}]}}
    v = pm.Visual(name="v", page="p", visual_type="card", raw={"visual": inner})
    assert pm.visual_title(v) == "Vendas d'água"


def test_sync_group_object_and_legacy_string():
    obj = pm.Visual(name="a", page="p", visual_type="slicer", raw={"visual": {"syncGroup": {"groupName": "g1"}}})
    legacy = pm.Visual(name="b", page="p", visual_type="slicer",
                       raw={"visual": {"syncSlicerData": {"syncGroup": "g2"}}})
    none = pm.Visual(name="c", page="p", visual_type="slicer", raw={"visual": {}})
    assert (pm.sync_group(obj), pm.sync_group(legacy), pm.sync_group(none)) == ("g1", "g2", None)


def test_tooltip_info_and_help_tooltip_are_distinct_mechanisms(project):
    by = {v.name: v for v in load(project).visuals}
    assert pm.tooltip_info(by["v_icon"]) == {"type": "literal", "value": "Soma das vendas do período"}
    assert pm.help_tooltip(by["v_icon"]) is None
    assert pm.help_tooltip(by["v_table"])["type"] == "literal"
    assert pm.tooltip_info(by["v_table"]) is None


def test_classify_visual(project):
    by = {v.name: v for v in load(project).visuals}
    assert pm.classify_visual(by["v_slicer_period"])[0] == "Filtro"
    assert pm.classify_visual(by["v_card"])[0] == "Indicador"
    assert pm.classify_visual(by["v_table"])[0] == "Tabela"
    assert pm.classify_visual(by["v_chart"])[0] == "Gráfico"
    assert pm.classify_visual(by["v_icon"])[0] == "Informativo"
    assert pm.classify_visual(by["tb_title"])[0] == "TítuloGrupo"
    assert pm.classify_visual(by["v_btn"]) == ("Ignorar", "botão de ação / navegação")
    odd = pm.Visual(name="x", page="p", visual_type="pbiviz_custom")
    assert pm.classify_visual(odd) == ("Ignorar", "tipo desconhecido: pbiviz_custom")


# --- filtros -----------------------------------------------------------------

def entry(how: str) -> dict:
    return {"name": "f", "howCreated": how, "filter": {
        "From": [{"Name": "c", "Entity": "dim_customer"}],
        "Where": [{"Condition": {"Comparison": {
            "ComparisonKind": 0,
            "Left": {"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "segment"}},
            "Right": {"Literal": {"Value": "'A'"}}}}}]}}


def test_filter_ignores_howcreated_not_user():
    assert pm.describe_filter(entry("Auto")) == ""
    assert pm.describe_filter(entry("User")) == "`dim_customer[segment]` = A"


def test_filter_without_where_is_ignored_and_flags_are_appended():
    assert pm.describe_filter({"howCreated": "User", "filter": {"Where": []}}) == ""
    e = entry("User")
    e["isHiddenInViewMode"] = True
    e["isLockedInViewMode"] = True
    assert pm.describe_filter(e).endswith("— oculto, travado")


def test_filter_in_truncates_long_value_lists():
    values = [[{"Literal": {"Value": f"'v{i}'"}}] for i in range(8)]
    e = {"howCreated": "User", "filter": {"From": [{"Name": "c", "Entity": "t"}], "Where": [{"Condition": {"In": {
        "Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "c"}}, "Property": "k"}}],
        "Values": values}}}]}}
    text = pm.describe_filter(e)
    assert text.startswith("`t[k]` IN (v0, v1, v2, v3, v4, v5, …(+2))")


def test_visual_filters_use_user_filters_only(project):
    table = next(v for v in load(project).visuals if v.name == "v_table")
    assert pm.visual_filters(table) == ["`dim_customer[segment]` IN (A, B)"]


# --- modelo ------------------------------------------------------------------

def test_resolve_model_by_path(project):
    model = pm.resolve_model(project / "sales_demo.Report" / "definition.pbir")
    assert model is not None and model.name == "sales_demo.SemanticModel"
    assert pm.resolve_model(project / "sales_demo.Report") == model     # aceita a pasta .Report


def test_resolve_model_by_connection_or_missing_dir_is_none(project):
    pbir = project / "sales_demo.Report" / "definition.pbir"
    write_json(pbir, {"version": "4.0", "datasetReference": {"byConnection": {"connectionString": "x"}}})
    assert pm.resolve_model(pbir) is None
    write_json(pbir, {"version": "4.0", "datasetReference": {"byPath": {"path": "../nao_existe.SemanticModel"}}})
    assert pm.resolve_model(pbir) is None


def test_resolve_model_never_deduces_by_report_name(project):
    pbir = project / "sales_demo.Report" / "definition.pbir"
    other = project / "outro_modelo.SemanticModel"
    other.mkdir()
    write_json(pbir, {"version": "4.0", "datasetReference": {"byPath": {"path": "../outro_modelo.SemanticModel"}}})
    assert pm.resolve_model(pbir).name == "outro_modelo.SemanticModel"


def test_find_report_dir_from_pbip_project_folder_and_report_dir(project):
    expected = (project / "sales_demo.Report").resolve()
    assert pm.find_report_dir(project / "sales_demo.pbip") == expected
    assert pm.find_report_dir(project) == expected
    assert pm.find_report_dir(project / "sales_demo.Report") == expected


def test_measure_parser_cuts_on_dedent(project):
    measures = pm.load_measures(project / "sales_demo.SemanticModel")
    assert set(measures) == {"sales__sum", "orders__count", "sales per order", "tooltip_sales__text",
                             "sales__sum--gt0"}
    # a ultima medida nao absorve `column`/`partition` que vem depois
    last = measures["sales__sum--gt0"].expression
    assert last == "VAR s = [sales__sum]\nRETURN IF(s > 0, s)"
    assert "column" not in last and "partition" not in last and "dataType" not in last


def test_measure_parser_strips_property_lines_and_reads_folder(project):
    measures = pm.load_measures(project / "sales_demo.SemanticModel")
    m = measures["sales__sum"]
    assert m.expression == "SUM(fact_sales[sales])"
    assert (m.table, m.display_folder) == ("fact_sales", "Vendas")
    assert measures["orders__count"].expression == "COUNTROWS(fact_sales)"      # multilinha apos o '='
    assert measures["tooltip_sales__text"].expression == '"Soma das vendas do período"'


def test_parse_measures_handles_quoted_names_and_triple_backtick_fences():
    text = (
        "table t\n"
        "\tmeasure 'Margin %' = DIVIDE([a], [b])\n"
        "\t\tformatString: 0%\n"
        "\tmeasure fenced = ```\n"
        "\t\t\tSUM(t[x])\n"
        "\t\t\t```\n"
        "\t\tlineageTag: z\n"
        "\tcolumn x\n"
    )
    out = pm.parse_measures(text, "t")
    assert out["Margin %"].expression == "DIVIDE([a], [b])"
    assert out["fenced"].expression == "SUM(t[x])"


def test_load_measures_without_definition_folder_is_empty(work):
    assert pm.load_measures(work) == {}
