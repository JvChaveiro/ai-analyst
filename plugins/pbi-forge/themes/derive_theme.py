"""derive_theme.py --base <tema.json> --tokens <tokens.json> --out <tema-novo.json>

Gera um tema de cliente a partir de um tema base trocando cores.
Tokens: {"name": str, "colors": {"#RRGGBB": "#RRGGBB"}, "dataColors"?: [str]}
So strings que sao exatamente uma cor hex sao trocadas (sem diferenciar maiusculas).
Saida: UTF-8 sem BOM, LF.
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _replace(node, colors):
    if isinstance(node, dict):
        return {k: _replace(v, colors) for k, v in node.items()}
    if isinstance(node, list):
        return [_replace(v, colors) for v in node]
    if isinstance(node, str) and HEX.match(node):
        return colors.get(node.upper(), node)
    return node


def derive_theme(base: dict, tokens: dict) -> dict:
    colors = {k.upper(): v for k, v in tokens.get("colors", {}).items()}
    out = _replace(copy.deepcopy(base), colors)
    out["name"] = tokens["name"]
    if "dataColors" in tokens:
        out["dataColors"] = list(tokens["dataColors"])
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--tokens", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    base = json.loads(Path(args.base).read_text(encoding="utf-8-sig"))
    tokens = json.loads(Path(args.tokens).read_text(encoding="utf-8-sig"))
    out = derive_theme(base, tokens)
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
