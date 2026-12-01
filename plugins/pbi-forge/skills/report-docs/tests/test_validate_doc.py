"""Testes do validador em 3 camadas (validate_doc.py) contra o projeto sintetico."""
from pathlib import Path

import pytest

import catalog as cat
import validate_doc as vd

DOC = """\
# Painel de Vendas (Comercial, Varejo)

## Sumário

- [1. Objetivo do Documento](#1-objetivo-do-documento)
- [2. Informações de Acesso e Configuração](#2-informações-de-acesso-e-configuração)
- [3. Glossário](#3-glossário)
- [4. Visão geral do painel](#4-visão-geral-do-painel)
- [5. Página: Visão Geral](#5-página-visão-geral)
- [6. Página: Detalhe](#6-página-detalhe)
- [7. Página: Dica de Vendas](#7-página-dica-de-vendas)

## 1. Objetivo do Documento

Apresenta as vendas por categoria.

---

## 2. Informações de Acesso e Configuração

- **Fontes de dados**: base de vendas.

---

## 3. Glossário

- **Venda líquida**: vendas sem devoluções.

---

## 4. Visão geral do painel

- Duas páginas navegáveis e uma de apoio.

---

## 5. Página: Visão Geral

### 5.1 Filtros

| Filtro | Campo | Sincronizado |
|---|---|---|
| **Período** | `dim_date[period]` | ✅ Sim |
| **Cliente** | `dim_customer[customer_name]` | ❌ Não |

### 5.2 Indicadores

- **Total de vendas**
  - Medida: `sales__sum`
  - `Regra`: soma de `fact_sales[sales]`
- **Pedidos**
  - Medida: `orders__count`
  - `Regra`: contagem de linhas de `fact_sales`

### 5.3 Gráficos e Tabelas

- **Vendas por categoria** *(gráfico de colunas)*
  - `Regra`: nenhuma
- **Detalhe de clientes** *(tabela)*
  - `Regra`: nenhuma

---

## 6. Página: Detalhe

> 🔒 **Página acessível apenas por navegação**

### 6.1 Filtros

| Filtro | Campo | Sincronizado |
|---|---|---|
| **Período** | `dim_date[period]` | ✅ Sim |

### 6.3 Gráficos e Tabelas

- **Pedidos por cliente** *(tabela)*
  - `Regra`: nenhuma

---

## 7. Página: Dica de Vendas

> 🔒 **Página acessível apenas como tooltip**

- Exibe o total de vendas ao passar o mouse.
"""

GLOSSARY = """\
# Glossário

| Termo canônico | Definição |
|---|---|
| Venda líquida | Vendas sem devoluções |
| Ticket médio | Valor médio por pedido |
"""


@pytest.fixture
def doc_file(work):
    def make(text: str = DOC) -> Path:
        f = work / "Painel de Vendas.md"
        f.write_text(text, encoding="utf-8", newline="\n")
        return f
    return make


def run(doc: Path, project: Path, **kw) -> vd.ValidationResult:
    return vd.validate_doc(doc, pbip=project / "sales_demo.pbip", **kw)


def errors(result):
    return result.messages("error")


def warnings(result):
    return result.messages("warning")


# --- documento correto ---------------------------------------------------------

def test_valid_doc_passes_all_layers(doc_file, project, work):
    gl = work / "glossario.md"
    gl.write_text(GLOSSARY, encoding="utf-8")
    result = run(doc_file(), project, glossary=gl)
    assert errors(result) == []
    assert warnings(result) == []
    assert result.count("ok") >= 15


# --- camada 1 ------------------------------------------------------------------

def test_layer1_required_sections(doc_file, project):
    text = DOC.replace("## 3. Glossário", "## 3. Termos")
    assert errors(vd.validate_doc(doc_file(text), layers={1})) == []        # so o numero conta
    text = DOC.replace("## 3. Glossário", "## 9. Termos")
    assert any("Seção 3 (Glossário) ausente" in e for e in errors(vd.validate_doc(doc_file(text), layers={1})))


def test_layer1_needs_a_page_section_and_a_summary(doc_file):
    only_intro = DOC.split("## 5. Página: Visão Geral")[0]
    errs = errors(vd.validate_doc(doc_file(only_intro), layers={1}))
    assert any("Nenhuma seção de página" in e for e in errs)
    errs = errors(vd.validate_doc(doc_file(DOC.replace("## Sumário", "## Indice")), layers={1}))
    assert any("Seção Sumário não encontrada" in e for e in errs)


def test_layer1_summary_link_without_heading_is_a_warning(doc_file):
    text = DOC.replace("(#6-página-detalhe)", "(#6-pagina-inexistente)")
    assert any("sem heading correspondente" in w for w in warnings(vd.validate_doc(doc_file(text), layers={1})))


def test_layer1_markdown_profile_flags_absolute_url_and_missing_anchor(doc_file):
    text = DOC.replace("(#3-glossário)", "(https://exemplo.invalid/doc#3)").replace("(#4-visão-geral-do-painel)", "(doc.md)")
    ws = warnings(vd.validate_doc(doc_file(text), layers={1}))
    assert any("URL absoluta" in w for w in ws)
    assert any("sem a forma esperada" in w for w in ws)


def test_layer1_azure_profile_requires_page_path_in_links(doc_file, work):
    ws = warnings(vd.validate_doc(doc_file(), layers={1}, profile="azure-devops-wiki"))
    assert any("sem a forma esperada" in w for w in ws)        # '#ancora' sozinho nao funciona na Wiki
    azure = DOC.replace("(#", "(/Cliente-Exemplo/Painel-de-Vendas#")
    result = vd.validate_doc(doc_file(azure), layers={1}, profile="azure-devops-wiki",
                             wiki_root=work.parent)
    assert any("apontando para outra página" in w for w in warnings(result))   # o caminho real e outro
    assert not any("sem a forma esperada" in w for w in warnings(result))


def test_anchor_functions():
    assert vd.azure_anchor("5. Página: Cascateamento de Volume") == "5.-página:-cascateamento-de-volume"
    assert vd.azure_anchor("4.2 Informações relevantes") == "4.2-informações-relevantes"
    assert vd.markdown_anchor("5. Página: Cascateamento de Volume") == "5-página-cascateamento-de-volume"
    assert vd.markdown_anchor("3. Glossário") == "3-glossário"


def test_wiki_page_url_encodes_each_segment(work):
    root = work / "wiki"
    page = root / "Cliente Exemplo" / "Filial%2DNorte.md"
    assert vd.wiki_page_url(page, root) == "/Cliente%20Exemplo/Filial%252DNorte"


def test_layer1_tables_in_sections_1_to_4_and_measure_backticks(doc_file):
    text = DOC.replace("- **Fontes de dados**: base de vendas.",
                       "| Fonte | Tipo |\n|---|---|\n| base | sql |")
    assert any("tabelas Markdown" in e for e in errors(vd.validate_doc(doc_file(text), layers={1})))
    text = DOC.replace("Medida: `orders__count`", "Medida: orders__count")
    assert any("sem backticks" in e for e in errors(vd.validate_doc(doc_file(text), layers={1})))


def test_layer1_missing_separator_is_a_warning(doc_file):
    text = DOC.replace("Apresenta as vendas por categoria.\n\n---\n", "Apresenta as vendas por categoria.\n")
    assert any("sem separador" in w for w in warnings(vd.validate_doc(doc_file(text), layers={1})))


# --- camada 2 ------------------------------------------------------------------

def test_validate_layer2_flags_visual_missing_in_doc(doc_file, project):
    text = DOC.replace("- **Pedidos**\n  - Medida: `orders__count`\n  - `Regra`: contagem de linhas de `fact_sales`\n", "")
    errs = errors(run(doc_file(text), project))
    assert any("[Visão Geral] Visual 'Pedidos' existe no painel mas não está documentado" in e for e in errs)
    assert len(errs) == 1


def test_layer2_page_missing_extra_and_order(doc_file, project):
    errs = errors(run(doc_file(DOC.replace("## 7. Página: Dica de Vendas", "## 7. Página: Outra")), project))
    assert any("'Outra' documentada não existe no Power BI" in e for e in errs)
    assert any("'Dica de Vendas' existe no Power BI mas não está documentada" in e for e in errs)
    swapped = DOC.replace("## 5. Página: Visão Geral", "## 5. Página: TMP").replace(
        "## 6. Página: Detalhe", "## 5. Página: Visão Geral").replace("## 5. Página: TMP", "## 6. Página: Detalhe")
    # as secoes mantem o conteudo, mas o titulo troca: ordem das paginas diverge
    errs = errors(run(doc_file(swapped), project, layers={2}))
    assert any("Ordem das páginas diverge" in e for e in errs)


def test_layer2_hidden_page_needs_note_and_visible_page_must_not_have_it(doc_file, project):
    errs = errors(run(doc_file(DOC.replace("> 🔒 **Página acessível apenas por navegação**\n", "")), project))
    assert any("Página 'Detalhe' é oculta" in e and "falta nota" in e for e in errs)
    text = DOC.replace("### 5.1 Filtros", "> 🔒 **Página acessível por engano**\n\n### 5.1 Filtros")
    assert any("é visível mas tem nota" in w for w in warnings(run(doc_file(text), project)))


def test_layer2_tooltip_page_must_not_have_filters_or_indicators(doc_file, project):
    text = DOC.replace("- Exibe o total", "### 7.1 Indicadores\n\n- Exibe o total")
    assert any("tooltip 'Dica de Vendas' não deve ter seção de Indicadores" in e for e in errors(run(doc_file(text), project)))


def test_layer2_slicer_field_must_be_documented(doc_file, project):
    # outro campo da mesma tabela: aviso de formato (nao da para afirmar que esta errado)
    text = DOC.replace("`dim_customer[customer_name]`", "`dim_customer[outro_campo]`")
    result = run(doc_file(text), project)
    assert any("Slicer 'Cliente'" in w and "dim_customer[customer_name]" in w for w in warnings(result))
    assert errors(result) == []
    # slicer ausente da secao: erro
    text = DOC.replace("| **Cliente** | `dim_customer[customer_name]` | ❌ Não |\n", "")
    errs = errors(run(doc_file(text), project))
    assert any("Slicer 'Cliente'" in e and "não documentado" in e for e in errs)


def test_layer2_sync_flags_both_directions(doc_file, project):
    both_wrong = DOC.replace("| **Período** | `dim_date[period]` | ✅ Sim |\n| **Cliente**", "| **Período** | `dim_date[period]` | ❌ Não |\n| **Cliente**", 1)
    both_wrong = both_wrong.replace("`dim_customer[customer_name]` | ❌ Não", "`dim_customer[customer_name]` | ✅ Sim")
    errs = errors(run(doc_file(both_wrong), project))
    assert any("'Período'" in e and "sincronizado no painel mas documentado como ❌ Não" in e for e in errs)
    assert any("'Cliente'" in e and "documentado como ✅ Sim mas está sozinho no syncGroup 'so_aqui'" in e for e in errs)


def test_layer2_reads_report_from_pbip_not_from_a_context_file(doc_file, project):
    """Muda o relatorio: o validador enxerga na hora (nao ha contexto intermediario)."""
    page = project / "sales_demo.Report/definition/pages/overview/visuals/v_card2/visual.json"
    import json
    data = json.loads(page.read_text(encoding="utf-8"))
    data["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"] = "'Faturamento'"
    page.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    errs = errors(run(doc_file(), project))
    assert any("Visual 'Faturamento' existe no painel" in e for e in errs)


def test_layer2_skipped_without_pbip(doc_file):
    result = vd.validate_doc(doc_file())
    assert any("--pbip não informado" in w for w in warnings(result))
    assert errors(result) == []


def test_layer2_unreadable_report_is_an_error_not_a_crash(doc_file, work):
    result = vd.validate_doc(doc_file(), pbip=work / "nao_existe", layers={2})
    assert any("não consegui ler o relatório" in e for e in errors(result))


def test_layer2_documented_names_without_real_title_are_a_warning(doc_file, project):
    text = DOC.replace("- **Detalhe de clientes**", "- **Zebra Quantica**")
    result = run(doc_file(text), project)
    assert any("Zebra Quantica" in w for w in warnings(result))


def test_layer2_order_warning_when_doc_swaps_visuals(doc_file, project):
    text = DOC.replace("- **Total de vendas**", "- **TMP**").replace("- **Pedidos**", "- **Total de vendas**").replace("- **TMP**", "- **Pedidos**")
    ws = warnings(run(doc_file(text), project))
    assert any("ORDEM" in w or "documentado antes de" in w for w in ws)


# --- camada 3 ------------------------------------------------------------------

def test_validate_layer3_reads_table_glossary(doc_file, work):
    gl = work / "glossario.md"
    gl.write_text(GLOSSARY, encoding="utf-8")
    text = DOC.replace("Apresenta as vendas por categoria.", "Apresenta as vendas e o ticket médio por categoria.")
    ws = warnings(vd.validate_doc(doc_file(text), glossary=gl, layers={3}))
    assert any("não definidos no glossário local: Ticket médio" in w for w in ws)
    assert not any("Termo canônico" in w or "Definição" in w for w in ws)       # cabecalho nao e termo


def test_parse_glossary_terms_skips_header_and_separator():
    assert vd.parse_glossary_terms(GLOSSARY) == ["Venda líquida", "Ticket médio"]
    two_tables = GLOSSARY + "\n| Sigla | Significado |\n|:--|:--|\n| **ABC** | x |\n"
    assert vd.parse_glossary_terms(two_tables) == ["Venda líquida", "Ticket médio", "ABC"]
    assert vd.parse_glossary_terms("- **Termo**: definicao em bullet\n") == []     # bullet nao e lido


def test_layer3_bullet_glossary_gets_an_explicit_warning(doc_file, work):
    gl = work / "g.md"
    gl.write_text("- **Termo**: definicao\n", encoding="utf-8")
    ws = warnings(vd.validate_doc(doc_file(), glossary=gl, layers={3}))
    assert any("sem nenhuma tabela de termos" in w for w in ws)         # nao passa em silencio


def test_layer3_missing_glossary_file_and_no_glossary_argument(doc_file, work):
    assert any("não encontrado" in w for w in warnings(vd.validate_doc(doc_file(), glossary=work / "x.md", layers={3})))
    ok = vd.validate_doc(doc_file(), layers={3}).messages("ok")
    assert any("Nenhum glossário informado" in m for m in ok)


def test_layer3_regra_and_todo_markers(doc_file):
    no_rules = DOC.replace("`Regra`", "Rule")
    assert any("Nenhum campo `Regra`" in w for w in warnings(vd.validate_doc(doc_file(no_rules), layers={3})))
    todo = DOC + "\n- Objetivo do painel: [TODO]\n"
    assert any("1 marca(s) [TODO]" in w for w in warnings(vd.validate_doc(doc_file(todo), layers={3})))


def test_layer3_style_notice_is_recognized(doc_file):
    text = DOC + "\n> ⚠️ Este relatório está fora do estilo da casa.\n"
    assert any("fora do estilo da casa" in m for m in vd.validate_doc(doc_file(text), layers={3}).messages("ok"))


# --- CLI e promocao ------------------------------------------------------------

def test_cli_exit_codes_and_layer_selection(doc_file, project, capsys):
    doc = doc_file()
    assert vd.main([str(doc), "--pbip", str(project / "sales_demo.pbip")]) == 0
    broken = doc_file(DOC.replace("## 4. Visão geral do painel", "## 9. Outra"))
    assert vd.main([str(broken)]) == 1
    assert vd.main([str(doc), "--layer", "7"]) == 1
    assert vd.main([str(doc), "--layer", "a,b"]) == 1
    assert vd.main([str(doc.with_name("nao_existe.md"))]) == 1
    out = capsys.readouterr().out
    assert "Resumo:" in out and "camada(s) inválida(s)" in out


CATALOG = """\
clients:
  - key: demo
    title: Cliente Exemplo
documents:
  - key: sales_demo
    client: demo
    title: Painel de Vendas
reports:
  - id: sales_demo
    client: demo
    document: sales_demo
    status: documentar
  - id: sales_demo_b
    client: demo
    document: sales_demo
    status: documentar
    title: Painel de Vendas B
    variant: so a regiao sul
  - id: outro_painel
    client: demo
    document: outro_painel
    status: documentar
"""


def test_full_validation_promotes_principal_and_variants_only(work, project, capsys):
    catalog = work / "catalog.yml"
    catalog.write_text(CATALOG, encoding="utf-8")
    doc = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    doc.parent.mkdir()
    doc.write_text(DOC, encoding="utf-8")
    argv = [str(doc), "--pbip", str(project / "sales_demo.pbip"), "--catalog", str(catalog)]
    assert vd.main(argv + ["--layer", "2"]) == 0                    # parcial nao promove
    assert cat.load_catalog(catalog).reports["sales_demo"].status == "documentar"
    assert vd.main(argv) == 0
    reports = cat.load_catalog(catalog).reports
    assert reports["sales_demo"].status == "documentado"
    assert reports["sales_demo_b"].status == "documentado"
    assert reports["outro_painel"].status == "documentar"
    assert "catálogo: sales_demo -> documentado" in capsys.readouterr().out


def test_failed_validation_does_not_promote(work, project):
    catalog = work / "catalog.yml"
    catalog.write_text(CATALOG, encoding="utf-8")
    doc = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    doc.parent.mkdir()
    doc.write_text(DOC.replace("## 7. Página: Dica de Vendas", "## 7. Página: Outra"), encoding="utf-8")
    assert vd.main([str(doc), "--pbip", str(project / "sales_demo.pbip"), "--catalog", str(catalog)]) == 1
    assert cat.load_catalog(catalog).reports["sales_demo"].status == "documentar"


def test_document_not_in_catalog_leaves_status_untouched(work, project, capsys):
    catalog = work / "catalog.yml"
    catalog.write_text(CATALOG, encoding="utf-8")
    doc = work / "Qualquer Lugar.md"
    doc.write_text(DOC, encoding="utf-8")
    assert vd.main([str(doc), "--pbip", str(project / "sales_demo.pbip"), "--catalog", str(catalog)]) == 0
    assert "não está listado em documents" in capsys.readouterr().out
    assert cat.load_catalog(catalog).reports["sales_demo"].status == "documentar"
