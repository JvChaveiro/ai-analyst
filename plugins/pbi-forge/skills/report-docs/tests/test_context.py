"""Testes do contexto PBIR/TMDL com carimbo git (build_report_context.py)."""
import json

import build_report_context as brc


def build(project, out):
    return brc.main([str(project / "sales_demo.pbip"), "--out", str(out)])


def test_context_has_report_and_model_blocks(project, work):
    out = work / "saida" / "ctx.md"
    assert build(project, out) == 0
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Project context: sales_demo\n")
    assert "**Modelo semântico:** `sales_demo`" in text
    assert "## sales_demo.Report/definition/report.json" in text
    assert "## sales_demo.Report/definition/pages/overview/visuals/v_card/visual.json" in text
    assert "## sales_demo.SemanticModel/definition/tables/fact_sales.tmdl" in text
    assert "```tmdl\ntable fact_sales" in text
    assert "**Git commit:** nao disponivel" in text            # pasta fora de repositorio
    assert "**Total de arquivos incluidos:** 22" in text        # 20 json do relatorio + 2 tmdl
    # todo bloco json do contexto faz parse
    blocks = text.split("```json\n")[1:]
    assert blocks and all(json.loads(b.split("\n```")[0]) is not None for b in blocks)


def test_context_is_utf8_without_bom_lf_and_no_control_chars(project, work):
    out = work / "ctx.md"
    build(project, out)
    data = out.read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in data
    assert not [b for b in data if b < 0x20 and b not in (0x09, 0x0A)]
    assert "Visão Geral" in data.decode("utf-8")


def test_context_strips_bom_from_sources(project, work):
    f = project / "sales_demo.Report" / "definition" / "report.json"
    f.write_bytes(b"\xef\xbb\xbf" + f.read_bytes())
    out = work / "ctx.md"
    build(project, out)
    assert "﻿" not in out.read_text(encoding="utf-8")


def test_context_accepts_report_dir_and_project_dir(project, work):
    a, b = work / "a.md", work / "b.md"
    assert brc.main([str(project), "--out", str(a)]) == 0
    assert brc.main([str(project / "sales_demo.Report"), "--out", str(b)]) == 0
    assert a.read_text(encoding="utf-8") == b.read_text(encoding="utf-8")


def test_context_without_resolved_model_still_writes_report(project, work):
    pbir = project / "sales_demo.Report" / "definition.pbir"
    pbir.write_text(json.dumps({"version": "4.0", "datasetReference": {"byConnection": {"connectionString": "x"}}}),
                    encoding="utf-8")
    out = work / "ctx.md"
    assert build(project, out) == 0
    text = out.read_text(encoding="utf-8")
    assert "não resolvido" in text and ".tmdl" not in text


def test_missing_project_is_a_clean_error(work, capsys):
    assert brc.main([str(work / "nao_existe"), "--out", str(work / "c.md")]) == 1
    assert "[ERRO]" in capsys.readouterr().out


def commit_all(project, git, init_git, message, date):
    git(project, "add", "-A")
    git(project, "commit", "-q", "-m", message, date=date)


def test_check_ok_then_outdated_after_a_new_commit(project, work, git, init_git, capsys):
    init_git(project)
    commit_all(project, git, init_git, "base", "2026-03-01T12:00:00")
    out = work / "ctx.md"
    build(project, out)
    assert "**Git commit:** `" in out.read_text(encoding="utf-8")
    assert brc.main([str(project / "sales_demo.pbip"), "--out", str(out), "--check"]) == 0
    assert "[OK]" in capsys.readouterr().out

    page = project / "sales_demo.Report" / "definition" / "pages" / "overview" / "page.json"
    data = json.loads(page.read_text(encoding="utf-8"))
    data["displayName"] = "Visão Geral 2"
    page.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    commit_all(project, git, init_git, "rename page", "2026-04-01T12:00:00")
    assert brc.main([str(project / "sales_demo.pbip"), "--out", str(out), "--check"]) == 1
    out_text = capsys.readouterr().out
    assert "[DESATUALIZADO]" in out_text and "regerar" in out_text

    build(project, out)       # regenerar depois do commit volta ao OK
    assert brc.main([str(project / "sales_demo.pbip"), "--out", str(out), "--check"]) == 0


def test_check_without_commit_for_folder_is_sem_hash_not_false_ok(project, work, git, init_git, capsys):
    """Gerar antes de commitar nao pode cair no ultimo commit do repositorio (daria OK falso)."""
    init_git(project)
    (project / "README.txt").write_text("outro arquivo", encoding="utf-8")
    git(project, "add", "README.txt")
    git(project, "commit", "-q", "-m", "so o readme")           # nenhum commit toca as pastas do projeto
    out = work / "ctx.md"
    build(project, out)
    assert "**Git commit:** nao disponivel" in out.read_text(encoding="utf-8")
    assert brc.main([str(project / "sales_demo.pbip"), "--out", str(out), "--check"]) == 1
    assert "[SEM HASH]" in capsys.readouterr().out


def test_check_missing_context_file_is_sem_hash(project, work, capsys):
    assert brc.main([str(project / "sales_demo.pbip"), "--out", str(work / "nao_existe.md"), "--check"]) == 1
    assert "[SEM HASH]" in capsys.readouterr().out
