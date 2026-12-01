#!/usr/bin/env python3
"""build_report_context.py -- Etapa 0 do pipeline: contexto PBIR/TMDL com carimbo git.

Concatena os JSON do relatorio (`<nome>.Report/definition/**/*.json`) e os TMDL do modelo que ele
consome (`<nome>.SemanticModel/definition/**/*.tmdl`) num unico `.md`, com o hash do ultimo commit
que tocou essas pastas no cabecalho. O modelo e resolvido pelo `definition.pbir` do relatorio.

Uso:
    python -I build_report_context.py <pbip> --out <contexto.md>
    python -I build_report_context.py <pbip> --out <contexto.md> --check

`<pbip>` e o arquivo `.pbip`, a pasta do projeto ou a pasta `.Report`.

`--check` nao grava nada: compara o hash gravado em `--out` com o commit atual da pasta e sai com
1 se o contexto estiver DESATUALIZADO ou SEM HASH.

Armadilha conhecida: gerar o contexto ANTES de commitar a mudanca no relatorio grava o hash do
commit anterior, e o proximo commit o invalida -- regenerar depois do commit. Pasta sem nenhum
commit grava "Git commit: nao disponivel" (e o `--check` acusa SEM HASH), em vez de cair no
ultimo commit do repositorio, que daria um OK falso.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
import pbip_model  # noqa: E402


def collect_files(definition_dir: Path, owner: str, extension: str, lang: str) -> list[tuple[str, str, str]]:
    """[(caminho relativo, linguagem, conteudo)] ordenado; `owner` e a pasta `<nome>.Report`/`.SemanticModel`."""
    items = []
    if not definition_dir.is_dir():
        return items
    for f in sorted(definition_dir.rglob(f"*{extension}")):
        rel = f"{owner}/definition/{f.relative_to(definition_dir).as_posix()}"
        try:
            content = f.read_text(encoding="utf-8-sig", errors="replace").replace("\r\n", "\n")
        except OSError as e:
            content = f"[Erro ao ler arquivo: {e}]"
        items.append((rel, lang, content))
    return items


def git_stamp(paths: list[Path]) -> dict | None:
    """Ultimo commit que tocou qualquer uma das pastas: {hash, date, message}; None se nao houver."""
    paths = [p for p in paths if p is not None]
    if not paths:
        return None
    code, out = catalog.git_out(paths[0].parent, "log", "-1", "--format=%H|%ai|%s", "--",
                                *[str(p) for p in paths])
    out = out.strip()
    if code != 0 or not out:
        return None
    parts = out.split("|", 2)
    return {"hash": parts[0], "date": parts[1] if len(parts) > 1 else "", "message": parts[2] if len(parts) > 2 else ""}


def resolve_project(pbip: Path) -> tuple[Path, Path | None]:
    report_dir = pbip_model.find_report_dir(pbip)
    return report_dir, pbip_model.resolve_model(report_dir)


def build_context(pbip: Path, out: Path) -> Path:
    report_dir, model_dir = resolve_project(pbip)
    name = report_dir.name.removesuffix(".Report")
    items = collect_files(report_dir / "definition", report_dir.name, ".json", "json")
    if model_dir is not None:
        items += collect_files(model_dir / "definition", model_dir.name, ".tmdl", "tmdl")
    stamp = git_stamp([report_dir, model_dir])

    head = [f"# Project context: {name}", "", f"**Relatório:** `{report_dir.name}`", ""]
    if model_dir is not None:
        head += [f"**Modelo semântico:** `{model_dir.name.removesuffix('.SemanticModel')}`", ""]
    else:
        head += ["**Modelo semântico:** não resolvido (`definition.pbir` sem `datasetReference.byPath`)", ""]
    if stamp:
        head += [f"**Git commit:** `{stamp['hash']}`", "", f"**Data do commit:** {stamp['date']}", ""]
        if stamp["message"]:
            head += [f"**Mensagem:** {stamp['message']}", ""]
    else:
        head += ["**Git commit:** nao disponivel", ""]
    head += [f"**Total de arquivos incluidos:** {len(items)}", "", "---", ""]
    body = []
    for rel, lang, content in items:
        body.append(f"## {rel}\n\n```{lang}\n{content}\n```\n")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(head) + "\n" + "\n".join(body), encoding="utf-8", newline="\n")
    return out


def read_saved_hash(context_file: Path) -> str | None:
    try:
        for line in context_file.read_text(encoding="utf-8-sig").splitlines():
            m = re.match(r"\*\*Git commit:\*\*\s+`([0-9a-f]{7,40})`", line)
            if m:
                return m.group(1)
    except OSError:
        pass
    return None


def check_context(pbip: Path, out: Path) -> int:
    """0 se o contexto esta em dia; 1 se DESATUALIZADO, SEM HASH ou inexistente."""
    out = Path(out)
    if not out.is_file():
        print(f"[SEM HASH] {out.name}: arquivo de contexto não existe")
        return 1
    try:
        report_dir, model_dir = resolve_project(pbip)
    except FileNotFoundError as e:
        print(f"[SEM HASH] {out.name}: {e}")
        return 1
    saved = read_saved_hash(out)
    stamp = git_stamp([report_dir, model_dir])
    if not saved:
        print(f"[SEM HASH] {out.name}: o contexto não tem hash gravado")
        return 1
    if not stamp:
        print(f"[SEM HASH] {out.name}: não consegui obter o commit atual da pasta (sem commit ou fora de repositório)")
        return 1
    current = stamp["hash"]
    if current.startswith(saved) or saved.startswith(current):
        print(f"[OK] {out.name}: atualizado ({current[:7]})")
        return 0
    print(f"[DESATUALIZADO] {out.name}: salvo {saved[:7]} -> atual {current[:7]}")
    print(f"   regerar: python -I build_report_context.py <pbip> --out {out}")
    return 1


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="build_report_context.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("pbip", help=".pbip, pasta do projeto ou pasta .Report")
    ap.add_argument("--out", required=True, help="arquivo .md de contexto (gravado, ou conferido com --check)")
    ap.add_argument("--check", action="store_true", help="só confere o hash gravado contra o commit atual")
    args = ap.parse_args(argv)
    pbip, out = Path(args.pbip), Path(args.out)
    try:
        if args.check:
            return check_context(pbip, out)
        written = build_context(pbip, out)
    except FileNotFoundError as e:
        print(f"[ERRO] {e}")
        return 1
    print(f"   {written.name}  --  {written.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
