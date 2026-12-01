"""Testes do catalogo de documentacao (catalog.py): formato, integridade, CLI e datas via git."""
import inspect
from datetime import datetime
from pathlib import Path

import pytest

import catalog as cat

SAMPLE = """\
# catalogo de teste
clients:
  - key: demo
    title: Cliente Exemplo
  - key: outro
    title: Outro Cliente

documents:
  - key: sales_demo
    client: demo
    title: Painel de Vendas
  - key: orders_demo
    client: demo
    title: Pedidos - Visão Geral

reports:
  - id: sales_demo
    client: demo
    document: sales_demo
    status: documentado
  - id: sales_demo_b
    client: demo
    document: sales_demo
    status: documentar
    title: Painel de Vendas B
    variant: so a regiao sul
  - id: orders_demo
    client: demo
    document: orders_demo
    status: documentar
  - id: base_interna
    client: demo
    status: nao_documentar   # base de apoio
"""


def write_catalog(folder: Path, text: str = SAMPLE) -> Path:
    path = folder / "catalog.yml"
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def fake_reports(*ids: str) -> dict[str, Path]:
    return {i: Path(f"{i}.Report") for i in ids}


ALL_IDS = ("sales_demo", "sales_demo_b", "orders_demo", "base_interna")


# --- titulo -> nome de arquivo ------------------------------------------------

def test_title_to_filename_markdown_and_azure():
    assert cat.title_to_filename("Painel de Vendas") == "Painel-de-Vendas"
    assert cat.title_to_filename("Filial-Norte", "azure-devops-wiki") == "Filial%2DNorte"
    assert cat.title_to_filename("Pedidos: Visão Geral", "azure-devops-wiki") == "Pedidos%3A-Visão-Geral"


@pytest.mark.parametrize("title", ["", " x", "x ", ".x", "x.", "a/b", "a\\b", "a#b", "a%b", "a\x07b"])
def test_title_to_filename_rejects_instead_of_fixing(title):
    with pytest.raises(cat.CatalogError):
        cat.title_to_filename(title)


def test_markdown_profile_rejects_colon_azure_profile_encodes_it():
    with pytest.raises(cat.CatalogError):
        cat.title_to_filename("Pedidos: Visão Geral", "markdown")
    assert "%3A" in cat.title_to_filename("Pedidos: Visão Geral", "azure-devops-wiki")


def test_unknown_profile_is_an_error():
    with pytest.raises(cat.CatalogError):
        cat.title_to_filename("x", "confluence")


# --- leitura -----------------------------------------------------------------

def test_parse_catalog_reads_the_three_sections():
    c = cat.parse_catalog(SAMPLE)
    assert set(c.clients) == {"demo", "outro"}
    assert c.documents["orders_demo"].title == "Pedidos - Visão Geral"
    assert c.reports["sales_demo_b"].variant == "so a regiao sul"
    assert c.reports["base_interna"].status == "nao_documentar"    # comentario no fim da linha


@pytest.mark.parametrize("text, fragment", [
    ("clients:\n  - key: a\n    title: x: y\n", "aspas"),
    ("clients:\n  - key: a\n    title: x\n    cor: azul\n", "campo 'cor'"),
    ("clients:\n  - key: a\n    key: b\n    title: x\n", "repetido"),
    ("pessoas:\n", "seção desconhecida"),
    ("clients:\n  - key: a\n", "sem"),
    ("reports:\n  - id: r\n    client: c\n    status: pronto\n", "status 'pronto'"),
    ("clients:\n  - key: a\n    title: \"aberta\n", "aspas sem fechamento"),
    ("clients:\n  - key: a\n    title: x\n  - key: a\n    title: y\n", "repetido"),
])
def test_parse_catalog_rejects_with_line_and_reason(text, fragment):
    with pytest.raises(cat.CatalogError) as e:
        cat.parse_catalog(text)
    assert fragment in str(e.value)
    assert "linha" in str(e.value)


# --- paths -------------------------------------------------------------------

def test_document_path_follows_profile(work):
    c = cat.parse_catalog(SAMPLE)
    assert cat.document_path(c, "sales_demo", work) == work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    p = cat.document_path(c, "orders_demo", work, "azure-devops-wiki")
    assert p == work / "Cliente-Exemplo" / "Pedidos-%2D-Visão-Geral.md"


def test_document_for_path_finds_the_document(work):
    c = cat.parse_catalog(SAMPLE)
    target = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    assert cat.document_for_path(c, target, work).key == "sales_demo"
    assert cat.document_for_path(c, work / "x.md", work) is None


def test_discover_items_skips_excluded_hidden_and_does_not_descend(work):
    for rel in ("a/x.Report", "a/x.SemanticModel", "homolog/y.Report", ".oculta/z.Report",
                "b/nested.Report/definition/pages/p.Report"):
        (work / rel).mkdir(parents=True)
    found = cat.discover_items(work, ".Report", exclude_top=("homolog",))
    assert set(found) == {"x", "nested"}
    assert set(cat.discover_items(work, ".SemanticModel")) == {"x"}


def test_discover_items_duplicate_id_is_an_error(work):
    (work / "a" / "x.Report").mkdir(parents=True)
    (work / "b" / "x.Report").mkdir(parents=True)
    with pytest.raises(cat.CatalogError):
        cat.discover_items(work, ".Report")


# --- integridade ---------------------------------------------------------------

def check(text=SAMPLE, ids=ALL_IDS, docs_root=Path("nao_existe"), profile="markdown"):
    return cat.check_integrity(cat.parse_catalog(text), fake_reports(*ids), docs_root, profile)


def test_integrity_clean_catalog_has_no_errors(work):
    doc = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"     # o unico `documentado` exige o arquivo
    doc.parent.mkdir()
    doc.write_text("# Painel de Vendas (Area, Contexto)\n", encoding="utf-8")
    assert check(docs_root=work) == []


def test_integrity_report_without_line_and_line_without_report():
    errors = check(ids=("sales_demo", "sales_demo_b", "orders_demo", "novo"))
    assert any("sem linha no catálogo: novo" in e for e in errors)
    assert any("sem relatório: base_interna" in e for e in errors)


def test_integrity_variant_rules():
    no_title = SAMPLE.replace("    title: Painel de Vendas B\n    variant: so a regiao sul\n", "")
    assert any("precisa de title" in e for e in check(no_title))
    principal_with_title = SAMPLE.replace("  - id: orders_demo\n    client: demo\n",
                                          "  - id: orders_demo\n    client: demo\n    title: x\n    variant: y\n")
    assert any("title/variant só existem em variante" in e for e in check(principal_with_title))


def test_integrity_nao_documentar_with_document_and_missing_document():
    bad = SAMPLE.replace("    status: nao_documentar", "    document: sales_demo\n    status: nao_documentar")
    assert any("nao_documentar não aponta" in e for e in check(bad))
    missing = SAMPLE.replace("document: orders_demo\n", "document: fantasma\n")
    assert any("documento 'fantasma' não existe" in e for e in check(missing))


def test_integrity_document_key_must_be_the_principal_report():
    text = SAMPLE.replace("  - key: orders_demo\n    client: demo", "  - key: chave_solta\n    client: demo")
    assert any("chave tem que ser o id do relatório principal" in e for e in check(text))


def test_integrity_unknown_client_and_duplicate_title():
    unknown = SAMPLE.replace("    client: demo\n    title: Painel de Vendas", "    client: fantasma\n    title: Painel de Vendas")
    assert any("cliente 'fantasma' não existe" in e for e in check(unknown))
    dup = SAMPLE.replace("title: Pedidos - Visão Geral", "title: painel de vendas")
    assert any("título repetido na pasta demo" in e for e in check(dup))


def test_integrity_documentado_requires_file_and_h1_matching(work):
    errors = check(docs_root=work)
    assert any("documentado, mas o arquivo do documento não existe" in e for e in errors)
    doc = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    doc.parent.mkdir()
    doc.write_text("# Outro Titulo (Area, Contexto)\n", encoding="utf-8")
    errors = check(docs_root=work)
    assert any("H1 'Outro Titulo' difere do título do catálogo 'Painel de Vendas'" in e for e in errors)
    doc.write_text("# Painel de Vendas (Area, Contexto)\n", encoding="utf-8")
    assert check(docs_root=work) == []


def test_parse_h1_accepts_optional_prefix(work):
    f = work / "d.md"
    f.write_text("# Documentação – Painel X (Comercial, Varejo)\n", encoding="utf-8")
    assert cat.parse_h1(f) == ("Painel X", "Comercial, Varejo")
    f.write_text("# Painel Y\n", encoding="utf-8")
    assert cat.parse_h1(f) == ("Painel Y", "—")


# --- set_status ----------------------------------------------------------------

def test_set_status_preserves_comments_order_and_line_endings(work):
    path = work / "catalog.yml"
    path.write_bytes(SAMPLE.replace("\n", "\r\n").encode("utf-8"))
    changed = cat.set_status({"orders_demo", "sales_demo"}, "documentado", path)
    assert changed == ["orders_demo"]     # sales_demo ja estava documentado
    data = path.read_bytes().decode("utf-8")
    assert "\r\n" in data and "\n" not in data.replace("\r\n", "")
    assert "# base de apoio" in data
    assert cat.parse_catalog(data).reports["orders_demo"].status == "documentado"


def test_set_status_rejects_unknown_status(work):
    with pytest.raises(cat.CatalogError):
        cat.set_status({"x"}, "aprovado", write_catalog(work))


# --- CLI -----------------------------------------------------------------------

def make_report(root: Path, rid: str) -> Path:
    d = root / "projetos" / f"{rid}.Report"
    (d / "definition").mkdir(parents=True)
    (d / "definition.pbir").write_text('{"version": "4.0", "datasetReference": {"byPath": {"path": "../m.SemanticModel"}}}',
                                       encoding="utf-8")
    (root / "projetos" / "m.SemanticModel").mkdir(exist_ok=True)
    return d


def test_cli_list_and_status_filter(work, capsys):
    path = write_catalog(work)
    assert cat.main(["--catalog", str(path), "list"]) == 0
    out = capsys.readouterr().out
    assert "sales_demo\tdemo\tdocumentado\tPainel de Vendas" in out
    assert "sales_demo_b\tdemo\tdocumentar\tvariante de sales_demo" in out
    cat.main(["--catalog", str(path), "list", "--status", "nao_documentar"])
    assert capsys.readouterr().out.strip() == "base_interna\tdemo\tnao_documentar"


def test_cli_where_reports_variant_model_and_artifacts(work, capsys):
    path = write_catalog(work)
    for rid in ALL_IDS:
        make_report(work, rid)
    (work / "inventory").mkdir()
    (work / "inventory" / "sales_demo_inventory.md").write_text("x", encoding="utf-8")
    assert cat.main(["--catalog", str(path), "where", "sales_demo"]) == 0
    out = capsys.readouterr().out
    assert "status: documentado" in out and "modelo: m" in out
    assert "inventario: " in out and "(existe)" in out.split("inventario: ")[1].splitlines()[0]
    assert "enriquecido: " in out and "(ausente)" in out.split("enriquecido: ")[1].splitlines()[0]
    assert "documento: " in out and "Painel-de-Vendas.md" in out

    assert cat.main(["--catalog", str(path), "where", "sales_demo_b"]) == 0
    out = capsys.readouterr().out
    assert "variante_de: sales_demo" in out and "diferenca: so a regiao sul" in out
    assert "inventario" not in out            # variante usa o inventario do principal

    assert cat.main(["--catalog", str(path), "where", "base_interna"]) == 0
    assert "documento" not in capsys.readouterr().out    # nao_documentar para aqui

    assert cat.main(["--catalog", str(path), "where", "fantasma"]) == 1


def test_cli_where_without_document_entry_does_not_break(work, capsys):
    text = SAMPLE + "  - id: sem_doc\n    client: demo\n    document: sem_doc\n    status: documentar\n"
    path = write_catalog(work, text)
    make_report(work, "sem_doc")
    assert cat.main(["--catalog", str(path), "where", "sem_doc"]) == 0
    assert "documento: não cadastrado em documents" in capsys.readouterr().out


def test_cli_set_status_refuses_documentado_and_unknown_ids(work, capsys):
    path = write_catalog(work)
    assert cat.main(["--catalog", str(path), "set-status", "documentado", "orders_demo"]) == 1
    assert "só é escrito pelo validador" in capsys.readouterr().out
    assert cat.main(["--catalog", str(path), "set-status", "nao_documentar", "fantasma"]) == 1
    assert cat.main(["--catalog", str(path), "set-status", "nao_documentar", "orders_demo"]) == 0
    assert cat.load_catalog(path).reports["orders_demo"].status == "nao_documentar"


def test_cli_check_exit_code(work, capsys):
    path = write_catalog(work)
    for rid in ALL_IDS[1:]:
        make_report(work, rid)
    assert cat.main(["--catalog", str(path), "check"]) == 1       # falta sales_demo e o arquivo do documento
    assert "linha do catálogo sem relatório: sales_demo" in capsys.readouterr().out


def test_cli_rejects_broken_catalog(work, capsys):
    path = write_catalog(work, "clients:\n  - key: a\n")
    assert cat.main(["--catalog", str(path), "list"]) == 1
    assert "[ERRO] catálogo" in capsys.readouterr().out


# --- git: revisao do documento e mudanca do painel -----------------------------

def test_revision_date_does_not_use_invert_grep(work, init_git, git):
    # (1) o codigo nao usa o filtro do git que faz perder o rename
    assert "--invert-grep" not in inspect.getsource(cat)
    # (2) comportamento: um commit so de mover, com trailer, nao conta como revisao
    init_git(work)
    doc = work / "Doc Antigo.md"
    doc.write_text("# Painel (A, B)\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "content", date="2026-03-01T12:00:00")
    git(work, "mv", "Doc Antigo.md", "Doc Novo.md")
    git(work, "commit", "-q", "-m", "move\n\nDoc-Revision: none", date="2026-09-01T12:00:00")
    t = cat.doc_revision_time(work / "Doc Novo.md")
    assert datetime.fromtimestamp(t).strftime("%Y-%m-%d") == "2026-03-01"


def test_revision_date_counts_real_edit_after_rename(work, init_git, git):
    init_git(work)
    doc = work / "d.md"
    doc.write_text("# P (A, B)\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "c1", date="2026-03-01T12:00:00")
    doc.write_text("# P (A, B)\nmais\n", encoding="utf-8")
    git(work, "commit", "-q", "-am", "c2", date="2026-05-01T12:00:00")
    assert datetime.fromtimestamp(cat.doc_revision_time(doc)).strftime("%Y-%m-%d") == "2026-05-01"
    assert cat.doc_revision_time(work / "nao_versionado.md") == 0


def test_dirty_doc_is_detected(work, init_git, git):
    init_git(work)
    doc = work / "d.md"
    doc.write_text("a\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "c1")
    assert cat.doc_is_dirty(doc) is False
    doc.write_text("b\n", encoding="utf-8")
    assert cat.doc_is_dirty(doc) is True


def test_item_commit_time_reads_delivery_branch_not_head(work, init_git, git):
    init_git(work)
    rd = work / "x.Report"
    rd.mkdir()
    (rd / "a.json").write_text("{}", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "main", date="2026-08-01T12:00:00")
    git(work, "checkout", "-q", "-b", "trabalho")
    (rd / "a.json").write_text('{"x": 1}', encoding="utf-8")
    git(work, "commit", "-q", "-am", "branch", date="2026-10-01T12:00:00")
    day = lambda t: datetime.fromtimestamp(t).strftime("%Y-%m-%d")
    assert day(cat.item_commit_time(rd, "main")) == "2026-08-01"
    assert day(cat.item_commit_time(rd, None)) == "2026-10-01"
    assert day(cat.item_commit_time(rd, "inexistente")) == "2026-10-01"     # sem a branch, cai para o HEAD
    assert cat.current_branch(work) == "trabalho"


def test_cli_freshness_flags_doc_behind_panel(work, init_git, git, capsys):
    path = write_catalog(work)
    init_git(work)
    make_report(work, "sales_demo")
    (work / "projetos" / "sales_demo.Report" / "definition" / "p.json").write_text("{}", encoding="utf-8")
    doc = work / "Cliente-Exemplo" / "Painel-de-Vendas.md"
    doc.parent.mkdir()
    doc.write_text("# Painel de Vendas (A, B)\n", encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "doc", date="2026-03-01T12:00:00")
    rep = work / "projetos" / "sales_demo.Report" / "definition" / "p.json"
    rep.write_text('{"mudou": true}', encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-q", "-m", "painel", date="2026-06-01T12:00:00")
    assert cat.main(["--catalog", str(path), "freshness", "sales_demo"]) == 1
    out = capsys.readouterr().out
    assert "revisao_doc: 2026-03-01" in out and "mudanca_painel: 2026-06-01" in out
    assert "DOC ATRÁS DO PAINEL" in out
