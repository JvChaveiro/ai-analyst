"""check_files.py <caminho>... -- confere arquivos de texto que o Desktop vai abrir.

Acusa: BOM, CRLF, caractere < 0x20 fora de TAB/LF, UTF-8 invalido e JSON que nao faz parse
(.json, .pbir, .pbism, .platform). Sai com 1 se houver problema.
"""
import json
import sys
from pathlib import Path

JSON_EXT = {".json", ".pbir", ".pbism", ".platform"}
BINARY_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".webp", ".bmp", ".pdf", ".zip", ".gz", ".7z",
    ".abf", ".pbix", ".pbit", ".xlsx", ".parquet", ".woff", ".woff2", ".ttf", ".otf", ".pyc",
    ".mp4", ".svgz",
}
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".worktrees"}


def iter_files(paths):
    for raw in paths:
        p = Path(raw)
        if p.is_file():
            yield p
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and not (set(f.relative_to(p).parts[:-1]) & SKIP_DIRS):
                    yield f
        else:
            print(f"PROBLEMA {raw}: caminho nao existe")
            yield None


def check_file(f: Path):
    problems = []
    if f.suffix.lower() in BINARY_EXT:
        return problems
    data = f.read_bytes()
    if data.startswith(b"\xef\xbb\xbf"):
        problems.append("BOM UTF-8 no inicio")
        data = data[3:]
    if b"\r\n" in data:
        problems.append("CRLF (usar LF)")
    stripped = data.replace(b"\r\n", b"\n")
    bad = sorted({b for b in stripped if b < 0x20 and b not in (0x09, 0x0A)})
    if bad:
        problems.append("caractere de controle: " + ", ".join(f"0x{b:02X}" for b in bad))
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        problems.append(f"UTF-8 invalido: {e}")
        return problems
    if f.suffix.lower() in JSON_EXT:
        try:
            json.loads(text)
        except ValueError as e:
            # Template com marcador <TOKEN> fora de string (substituído pelo builder):
            # troca o marcador por 0 e tenta de novo; só acusa se continuar inválido.
            import re
            tokenized = re.sub(r'(?<!")<[A-Z][A-Z0-9_]*>(?!")', "0", text)
            try:
                if tokenized == text:
                    raise e
                json.loads(tokenized)
            except ValueError as e2:
                problems.append(f"JSON invalido: {e2}")
    return problems


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    n_files = n_bad = 0
    for f in iter_files(argv):
        if f is None:
            n_bad += 1
            continue
        n_files += 1
        for msg in check_file(f):
            print(f"PROBLEMA {f}: {msg}")
            n_bad += 1
    print(f"{n_files} arquivo(s) verificado(s), {n_bad} problema(s)")
    return 1 if n_bad else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
