#!/usr/bin/env python3
"""Lista os relatórios PBIP de uma pasta que leem uma tabela da origem de dados.

Busca pelo OBJETO lido da origem (não pelo nome da tabela no modelo, que pode ter sido
renomeada no Power BI):
  - Power Query nativo:  Source{[Schema="...", Item="<tabela>"]}
  - SQL embutido:        FROM/JOIN [schema.]<tabela>

Sem --ref, lê os arquivos em disco. Com --ref <git-ref>, lê a árvore do commit
(`git ls-tree` + `git show`), sem depender da branch atual nem de alteração não commitada.

Uso:
  python table_usage.py <tabela> [<tabela> ...] --root <pasta> [--ref <git-ref>] [--group-depth N]

Só biblioteca padrão.
"""
from __future__ import annotations

import argparse
import posixpath
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True)


class DiskSource:
    """Arquivos em disco sob a raiz."""

    def __init__(self, root: Path):
        self.root = root

    def files(self, suffix: str) -> list[str]:
        out = []
        for p in self.root.rglob("*"):
            if p.is_file() and p.name.endswith(suffix) and ".git" not in p.relative_to(self.root).parts:
                out.append(p.relative_to(self.root).as_posix())
        return sorted(out)

    def read(self, rel: str) -> str:
        return (self.root / rel).read_text(encoding="utf-8-sig", errors="replace")

    def label(self) -> str:
        return "disco (arquivos da pasta, não de um commit)"


class GitSource:
    """Árvore de uma ref git; caminhos relativos à raiz (que pode ser subpasta do repo)."""

    def __init__(self, root: Path, ref: str):
        self.root, self.ref = root, ref
        head = git(root, "log", "-1", "--format=%h %ad", "--date=short", ref)
        if head.returncode != 0:
            sys.exit(f"ERRO: ref '{ref}' não existe em {root}.")
        self.head = head.stdout.decode("utf-8", "replace").strip()
        ls = git(root, "ls-tree", "-r", "--name-only", "-z", ref)
        if ls.returncode != 0:
            sys.exit(f"ERRO no git ls-tree: {ls.stderr.decode('utf-8', 'replace').strip()}")
        self.paths = [p for p in ls.stdout.decode("utf-8", "replace").split("\0") if p]

    def files(self, suffix: str) -> list[str]:
        return sorted(p for p in self.paths if p.endswith(suffix))

    def read(self, rel: str) -> str:
        r = git(self.root, "show", f"{self.ref}:./{rel}")
        return r.stdout.decode("utf-8-sig", "replace")

    def label(self) -> str:
        return f"{self.ref} @ {self.head}"


def model_of(path: str) -> str | None:
    """'cli/x.SemanticModel/definition/t.tmdl' -> 'cli/x.SemanticModel'."""
    m = re.match(r"^(.*?\.SemanticModel)/", path)
    return m.group(1) if m else None


def model_table_name(path: str) -> str:
    stem = posixpath.basename(path)
    return stem[:-5] if stem.endswith(".tmdl") else stem


def reports_by_model(src) -> dict[str, list[str]]:
    """Mapa modelo -> relatórios (.Report) que apontam para ele via definition.pbir byPath."""
    mapping: dict[str, list[str]] = defaultdict(list)
    for path in src.files("definition.pbir"):
        m = re.search(r'"path"\s*:\s*"([^"]+)"', src.read(path))
        if not m:
            continue
        report_dir = posixpath.dirname(path)
        target = posixpath.normpath(posixpath.join(report_dir, m.group(1)))
        mapping[target].append(report_dir)
    return mapping


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tables", nargs="+", help="nome(s) da tabela na origem (ex.: fact_sales)")
    ap.add_argument("--root", required=True, help="pasta que contém os projetos PBIP")
    ap.add_argument("--ref", help="ref git a ler (padrão: arquivos em disco)")
    ap.add_argument("--group-depth", type=int, default=0,
                    help="N primeiras pastas do caminho viram o grupo (ex.: cliente); 0 = sem grupo")
    args = ap.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        sys.exit(f"ERRO: {root} não é uma pasta.")
    src = GitSource(root, args.ref) if args.ref else DiskSource(root)

    tmdl_files = [(p, src.read(p).splitlines()) for p in src.files(".tmdl")]
    model_reports = reports_by_model(src)

    for raw in args.tables:
        table = raw.strip().split(".")[-1]  # aceita 'schema.tabela'
        t = re.escape(table)
        pat_m = re.compile(rf'Item\s*=\s*"{t}"', re.I)
        pat_sql = re.compile(rf'(from|join)\s+(\S*\.)?["`\[]?{t}([^a-z0-9_]|$)', re.I)

        hits: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
        for kind, pat in (("Power Query", pat_m), ("SQL", pat_sql)):
            for path, lines in tmdl_files:
                model = model_of(path)
                if not model:
                    continue
                for text in lines:
                    if not pat.search(text):
                        continue
                    if kind == "Power Query":
                        sch = re.search(r'Schema\s*=\s*"([^"]+)"', text)
                    else:
                        sch = re.search(rf'([a-z0-9_]+)\.["`\[]?{t}', text, re.I)
                    hits[model].add((model_table_name(path), kind, sch.group(1) if sch else "?"))

        print(f"## {table}")
        if not hits:
            print("Nenhum relatório lê essa tabela.\n")
            continue

        n_reports, lines_out = 0, []
        for model in sorted(hits):
            reports = model_reports.get(model) or []
            n_reports += max(len(reports), 1)
            model_name = posixpath.basename(model)[: -len(".SemanticModel")]
            uses = []
            for mtable, via, schema in sorted(hits[model]):
                ren = "" if mtable.lower() == table.lower() else " (renomeada)"
                uses.append(f"`{mtable}`{ren} via {via}, schema {schema}")
            if reports:
                names = ", ".join(f"`{posixpath.basename(r)[:-len('.Report')]}`" for r in sorted(reports))
            else:
                names = "(sem .Report apontando para o modelo)"
            group = ""
            if args.group_depth > 0:
                parts = model.split("/")[:-1][: args.group_depth]
                if parts:
                    group = f"**{'/'.join(parts)}**: "
            lines_out.append(f"- {group}{names}. Modelo `{model_name}`: " + "; ".join(uses))
        print(f"{n_reports} relatório(s):")
        print("\n".join(lines_out))
        print()

    print(f"-# {src.label()}")


if __name__ == "__main__":
    main()
