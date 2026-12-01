"""Testes do inventario estrutural (build_report_inventory.py) sobre o projeto sintetico."""
import json
import re

import pytest

import build_report_inventory as bri
import pbip_model as pm


@pytest.fixture
def inventory(project, work) -> str:
    out = work / "saida" / "inv.md"
    assert bri.main([str(project / "sales_demo.pbip"), "--out", str(out)]) == 0
    return out.read_text(encoding="utf-8")


def line_with(text: str, needle: str) -> str:
    return next(line for line in text.splitlines() if needle in line)


def test_header_and_page_visibility_tags(inventory):
    assert inventory.startswith("# Inventário: sales_demo\n")
    assert "## Página 1: Visão Geral [visível]" in inventory
    assert "## Página 2: Detalhe [oculta:suporte]" in inventory
    assert "## Página 3: Dica de Vendas [oculta:tooltip]" in inventory     # tooltip pela chave `type`
    assert "**Páginas:** 3" in inventory
    assert "Dimensões: 1280 × 720" in inventory


def test_group_container_is_group_not_unknown(inventory):
    assert "unknown" not in inventory and "tipo desconhecido" not in inventory
    header = line_with(inventory, "Sub-grupo")
    assert header.startswith('**Sub-grupo: "Totais" (name: grp_inner')
    assert 'parentGroupName: "Resumo de vendas" [grp_outer]' in header   # o texto do textbox no grupo vence o nome do container
    assert "pos: x=20, y=30 → abs: x=120, y=130" in header          # relativa -> absoluta
    # grupo sem filhos aparece como ignorado, com motivo proprio
    assert "- [grupo] [y:5, x:5] — motivo: container de grupo sem visuais" in inventory


def test_label_uses_projection_displayname_not_queryref(inventory):
    line = line_with(inventory, "clusteredColumnChart")
    assert '"Vendas" (`sales__sum`)' in line
    assert '"Categoria" (`dim_product[category]`)' in line
    assert "old_category" not in inventory and "sales_old_name" not in inventory


def test_absolute_position_and_reading_order(inventory):
    chart = line_with(inventory, "clusteredColumnChart")
    assert "[y:135, x:130]" in chart                                  # soma da cadeia de grupos
    idx = [inventory.index(t) for t in ('título: "Total de vendas"', 'título: "Pedidos"',
                                        'título: "Vendas por categoria"', 'título: "Detalhe de clientes"')]
    assert idx == sorted(idx)                                         # faixas de 50 px, nunca tabOrder


def test_informativo_is_linked_to_the_card_that_contains_it(inventory):
    card = line_with(inventory, 'título: "Total de vendas"')
    assert '(i): sim → "Soma das vendas do período"' in card
    assert "(i): não" in line_with(inventory, 'título: "Pedidos"')


def test_help_tooltip_is_a_separate_line_with_paragraphs_joined(inventory):
    assert '   → ajuda (?): "Lista os clientes. | Ordenada por vendas."' in inventory


def test_only_user_filters_are_documented(inventory):
    assert "   → filtro: `dim_customer[segment]` IN (A, B)" in inventory
    assert "'Z'" not in inventory and " = Z" not in inventory          # howCreated != User fica de fora


def test_report_level_filter_and_active_page_go_to_relevant_info(inventory):
    block = inventory.split("## Informações Relevantes")[1].split("---")[0]
    assert "**Filtro de nível de relatório:** `dim_date[year]` >= 2024" in block
    assert '**Página ativa ao abrir:** "Detalhe"' in block


def test_sync_group_lists_pages_only_when_shared(inventory):
    shared = line_with(inventory, 'campo: `dim_date[period]`')
    assert 'syncGroup: "periodo" — sync: Visão Geral, Detalhe' in shared
    alone = line_with(inventory, 'campo: `dim_customer[customer_name]` — título: "Cliente"')
    assert 'syncGroup: "so_aqui"' in alone and "— sync:" not in alone


def test_decorative_visuals_are_listed_as_ignored(inventory):
    assert "- [actionButton] [y:10, x:1200] — motivo: botão de ação / navegação" in inventory
    assert "- [textbox]" in inventory                                  # titulo de grupo


def test_dax_appendix_has_only_referenced_measures(inventory):
    appendix = inventory.split("## Apêndice: Expressões DAX")[1]
    assert "### `sales__sum`\n```dax\nSUM(fact_sales[sales])\n```" in appendix
    assert "### `orders__count`" in appendix
    assert "sales__sum--gt0" not in appendix and "sales per order" not in appendix
    assert "formatString" not in appendix and "lineageTag" not in appendix


def test_nomenclature_line_and_switches(project, work):
    out = work / "i.md"
    bri.main([str(project), "--out", str(out)])
    assert "**Nomenclatura:** no estilo da casa" in out.read_text(encoding="utf-8")
    bri.main([str(project), "--out", str(out), "--style-regex", r"^tbl_.+"])
    assert "fora do estilo da casa" in out.read_text(encoding="utf-8")
    bri.main([str(project), "--out", str(out), "--no-style-check"])
    assert "Nomenclatura" not in out.read_text(encoding="utf-8")


def test_style_status_thresholds():
    assert bri.style_status([], r".+__.+") == "sem medidas para verificar"
    assert bri.style_status(["a__b"] * 4 + ["x"], r".+__.+").startswith("no estilo")
    assert bri.style_status(["a__b", "x", "y"], r".+__.+").startswith("parcialmente")
    assert bri.style_status(["x", "y", "z", "w"], r".+__.+").startswith("fora do estilo")


def test_scope_slicer_heuristic():
    def row(name, vtype, cls, group):
        return bri.Row(pm.Visual(name=name, page="p", visual_type=vtype, parent_group=group), cls=cls)
    rows = [row("s1", "slicer", "Filtro", "g1"), row("c1", "clusteredColumnChart", "Gráfico", "g1"),
            row("s2", "slicer", "Filtro", "g2"), row("s3", "slicer", "Filtro", None)]
    assert bri.identify_scope_slicers(rows) == {"s1"}                # g2 so tem slicer; s3 nao tem grupo


def test_scope_slicer_goes_to_its_own_list(project, work):
    folder = project / "sales_demo.Report/definition/pages/overview/visuals"
    slicer = json.loads((folder / "v_slicer_customer/visual.json").read_text(encoding="utf-8"))
    slicer["parentGroupName"] = "grp_inner"        # agora dentro do grupo que contem o grafico
    (folder / "v_slicer_customer/visual.json").write_text(json.dumps(slicer), encoding="utf-8")
    out = work / "i.md"
    bri.main([str(project), "--out", str(out)])
    text = out.read_text(encoding="utf-8")
    assert "**Slicers de escopo visual**" in text
    assert '- slicer `dim_customer[customer_name]` → grupo "Totais" — syncGroup: "so_aqui"' in text


def test_output_is_utf8_without_bom_and_lf(project, work):
    out = work / "i.md"
    bri.main([str(project), "--out", str(out)])
    data = out.read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf") and b"\r" not in data
    assert not [b for b in data if b < 0x20 and b not in (0x09, 0x0A)]


def test_report_without_model_has_no_appendix(project, work):
    pbir = project / "sales_demo.Report" / "definition.pbir"
    pbir.write_text(json.dumps({"version": "4.0", "datasetReference": {"byConnection": {"connectionString": "x"}}}),
                    encoding="utf-8")
    out = work / "i.md"
    assert bri.main([str(project), "--out", str(out)]) == 0
    text = out.read_text(encoding="utf-8")
    assert "Apêndice" not in text and re.search(r"`sales__sum`", text)


def test_report_without_pages_is_a_clean_error(work, capsys):
    rep = work / "vazio" / "x.Report"
    (rep / "definition" / "pages").mkdir(parents=True)
    assert bri.main([str(rep), "--out", str(work / "i.md")]) == 1
    assert "[ERRO]" in capsys.readouterr().out
