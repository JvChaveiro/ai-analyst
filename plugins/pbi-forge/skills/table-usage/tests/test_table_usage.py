"""Testes do table_usage.py com repositorio git sintetico em pasta com espaco e acento."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "table_usage.py"


def run(*args):
    r = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), *map(str, args)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert r.returncode == 0, r.stderr
    return r.stdout


def git(root, *args):
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)


def write(root, rel, text):
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


def tmdl(item=None, sql=None):
    if item:
        src = f'Source = Sql.Database("srv", "db"), t = Source{{[Schema="dw", Item="{item}"]}}[Data]'
    else:
        src = f'Value.NativeQuery(Source, "select a#(lf)from dw.{sql} x#(lf)join dw.other o on 1=1")'
    return f"table t\n\tpartition p = m\n\t\tsource =\n\t\t\tlet {src} in t\n"


def pbir(model):
    return f'{{"datasetReference": {{"byPath": {{"path": "../{model}.SemanticModel"}}}}}}'


def make_repo(tmp_path):
    root = tmp_path / "Área de Teste 01"
    root.mkdir()
    git(root, "init", "-q")
    git(root, "config", "user.email", "teste")
    git(root, "config", "user.name", "t")
    write(root, "Cliente Exemplo/a.SemanticModel/definition/tables/fact_sales.tmdl", tmdl(item="fact_sales"))
    write(root, "Cliente Exemplo/a.Report/definition.pbir", pbir("a"))
    write(root, "Cliente Exemplo/b.SemanticModel/definition/tables/q.tmdl", tmdl(sql="fact_orders"))
    write(root, "Cliente Exemplo/b.Report/definition.pbir", pbir("b"))
    write(root, "Cliente Exemplo/c.SemanticModel/definition/tables/dim_x.tmdl", tmdl(item="fact_renamed"))
    write(root, "Cliente Exemplo/c.Report/definition.pbir", pbir("c"))
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "init")
    return root


def test_finds_pq_item(tmp_path):
    root = make_repo(tmp_path)
    out = run("fact_sales", "--root", root)
    assert "1 relatório(s)" in out
    assert "`a`" in out and "Power Query" in out


def test_finds_sql_from_join(tmp_path):
    root = make_repo(tmp_path)
    out = run("fact_orders", "--root", root)
    assert "`b`" in out and "SQL" in out
    out = run("dw.other", "--root", root)
    assert "SQL" in out and "`b`" in out


def test_renamed_in_model_still_found(tmp_path):
    root = make_repo(tmp_path)
    out = run("fact_renamed", "--root", root)
    assert "`c`" in out and "`dim_x` (renomeada)" in out
    assert "Nenhum relatório" in run("dim_x", "--root", root)


def test_ref_reads_git_tree_not_worktree(tmp_path):
    root = make_repo(tmp_path)
    # worktree diverge do commit: tabela sai do disco, mas continua na ref
    (root / "Cliente Exemplo/a.SemanticModel/definition/tables/fact_sales.tmdl").unlink()
    write(root, "Cliente Exemplo/d.SemanticModel/definition/tables/n.tmdl", tmdl(item="fact_new"))
    out = run("fact_sales", "--root", root, "--ref", "HEAD")
    assert "`a`" in out and "HEAD @" in out
    assert "Nenhum relatório" in run("fact_new", "--root", root, "--ref", "HEAD")


def test_no_ref_reads_disk(tmp_path):
    root = make_repo(tmp_path)
    (root / "Cliente Exemplo/a.SemanticModel/definition/tables/fact_sales.tmdl").unlink()
    write(root, "Cliente Exemplo/d.SemanticModel/definition/tables/n.tmdl", tmdl(item="fact_new"))
    write(root, "Cliente Exemplo/d.Report/definition.pbir", pbir("d"))
    assert "Nenhum relatório" in run("fact_sales", "--root", root)
    assert "`d`" in run("fact_new", "--root", root)


def test_group_depth(tmp_path):
    root = make_repo(tmp_path)
    out = run("fact_sales", "--root", root, "--group-depth", "1")
    assert "**Cliente Exemplo**" in out
    assert "**" not in run("fact_sales", "--root", root)
