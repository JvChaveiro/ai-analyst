"""check_links.py <raiz> -- confere referencias em Markdown (e hooks/scripts do plugin).

Acusa:
- link Markdown relativo [x](caminho) sem arquivo;
- ${CLAUDE_PLUGIN_ROOT}/<p> sem arquivo em PF/<p> (PF = <raiz>/plugins/pbi-forge, ou a propria
  raiz se essa pasta nao existir);
- citacao "<arquivo>.md §N" (ou "§N" no proprio arquivo) cujo cabecalho "## N." nao existe.
Trechos em cerca de codigo (```) e codigo inline nao entram na checagem de link e de citacao.
Sai com 1 se houver problema.
"""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".worktrees"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLUGIN_RE = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`)\]\"'<>,;|]+)")
CITE_FILE_RE = re.compile(
    r"(?P<file>[\w./\\-]*[\w-]\.md)[`)*_]*\s*,?\s*§\s*(?P<n>\d+)(?P<rest>(?:\s*[–,-]\s*§?\s*\d+|\s+(?:e|ou|and)\s+§\s*\d+)*)"
)
CITE_BARE_RE = re.compile(r"§\s*(\d+)((?:\s*[–,-]\s*§?\s*\d+|\s+(?:e|ou|and)\s+§\s*\d+)*)")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")


def md_files(root: Path):
    for f in sorted(root.rglob("*.md")):
        if not (set(f.relative_to(root).parts[:-1]) & SKIP_DIRS):
            yield f


def split_lines(text: str):
    """Devolve (linha, em_cerca) para cada linha."""
    fenced = False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            yield line, True
        else:
            yield line, fenced


def headers_of(path: Path, cache={}):
    if path not in cache:
        cache[path] = [
            l for l, fenced in split_lines(path.read_text(encoding="utf-8-sig")) if not fenced and l.startswith("#")
        ]
    return cache[path]


def has_section(path: Path, n: str) -> bool:
    pat = re.compile(rf"^#{{1,6}}\s+§?{n}(?:\.|\s|$)")
    return any(pat.match(h) for h in headers_of(path))


def numbers(first: str, rest: str):
    return [first] + re.findall(r"\d+", rest)


def main(argv):
    if len(argv) != 1:
        print(__doc__)
        return 2
    root = Path(argv[0]).resolve()
    pf = root / "plugins" / "pbi-forge"
    if not pf.is_dir():
        pf = root
    mds = list(md_files(root))
    by_name = {}
    for m in mds:
        by_name.setdefault(m.name.lower(), []).append(m)
    stems = {m.stem.lower(): m for m in mds}
    problems = []

    def resolve_doc(ref: str, here: Path):
        ref = ref.replace("\\", "/")
        for cand in (here.parent / ref, root / ref):
            if cand.is_file():
                return [cand]
        return by_name.get(Path(ref).name.lower(), [])

    for f in mds:
        text = f.read_text(encoding="utf-8-sig")
        rel = f.relative_to(root)
        for no, (line, fenced) in enumerate(split_lines(text), 1):
            for m in PLUGIN_RE.finditer(line):
                p = m.group(1).rstrip(".:")
                if any(c in p for c in "*{<$"):
                    continue
                if not (pf / p).exists():
                    problems.append(f"{rel}:{no}: ${{CLAUDE_PLUGIN_ROOT}}/{p} nao existe em {pf.name}/")
            if fenced:
                continue
            line = INLINE_CODE_RE.sub(lambda m: m.group(0) if "§" in m.group(0) or ".md" in m.group(0) else "", line)
            for m in LINK_RE.finditer(INLINE_CODE_RE.sub("", line)):
                target = m.group(1).strip("<>")
                if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#") or "${" in target:
                    continue
                path = unquote(target.split("#")[0].split("?")[0])
                if not path:
                    continue
                base = root if path.startswith("/") else f.parent
                if not (base / path.lstrip("/")).exists():
                    problems.append(f"{rel}:{no}: link quebrado ({target})")
            covered = []
            for m in CITE_FILE_RE.finditer(line):
                covered.append(m.span())
                docs = resolve_doc(m.group("file"), f)
                for n in numbers(m.group("n"), m.group("rest")):
                    if not docs:
                        problems.append(f"{rel}:{no}: citacao {m.group('file')} §{n}: arquivo nao encontrado")
                    elif not any(has_section(d, n) for d in docs):
                        problems.append(f"{rel}:{no}: citacao {m.group('file')} §{n}: cabecalho '## {n}.' nao existe")
            for m in CITE_BARE_RE.finditer(line):
                if any(a <= m.start() < b for a, b in covered):
                    continue
                target = f
                before = line[: m.start()]
                tm = re.search(r"([\w-]+)[`)*_\s,]{0,6}$", before)
                if tm and tm.group(1).lower() in stems:
                    target = stems[tm.group(1).lower()]
                for n in numbers(m.group(1), m.group(2)):
                    if not has_section(target, n):
                        problems.append(
                            f"{rel}:{no}: citacao §{n}: cabecalho '## {n}.' nao existe em {target.relative_to(root)}"
                        )
    for p in problems:
        print(f"PROBLEMA {p}")
    print(f"{len(mds)} arquivo(s) .md verificado(s), {len(problems)} problema(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
