# -*- coding: utf-8 -*-
"""Auditoria de um projeto PBIP: BOM, parse JSON, tokens restantes, name × pasta.

Uso:
    python audit.py                      # a galeria (visual_gallery)
    python audit.py <pasta.Report> [<pasta.SemanticModel>]

Falha (exit 1) se houver: BOM em qualquer arquivo; JSON que não faz parse;
token `<...>` ou sentinela `%%` restante; `visual.json` cujo `name` difere do
nome da pasta.
"""
import json
import re
import sys
from pathlib import Path


def audit(report, semantic=None):
    """Devolve (n_json, problemas) para as pastas dadas."""
    report = Path(report)
    problemas = []
    bases = [report] + ([Path(semantic)] if semantic else [])
    for base in bases:
        for f in base.rglob("*"):
            if f.is_file() and f.read_bytes()[:3] == b"\xef\xbb\xbf":
                problemas.append(f"BOM: {f}")
    n_json = 0
    for f in report.rglob("*.json"):
        n_json += 1
        txt = f.read_text(encoding="utf-8")
        try:
            d = json.loads(txt)
        except Exception as e:
            problemas.append(f"JSON inválido: {f} ({e})")
            continue
        if re.search(r"<[A-Z0-9_]+>", txt) or "%%" in txt:
            problemas.append(f"token/sentinela restante: {f}")
        if f.name == "visual.json" and d.get("name") != f.parent.name:
            problemas.append(f"name != pasta: {f}")
    return n_json, problemas


def main(argv):
    if argv:
        report = Path(argv[0])
        semantic = Path(argv[1]) if len(argv) > 1 else None
    else:
        from gallery_config import REPORT, SEMANTIC
        report, semantic = REPORT, SEMANTIC
    n_json, problemas = audit(report, semantic)
    print(f"{n_json} JSONs verificados no Report; BOM varrido em Report"
          + (" + SemanticModel" if semantic else ""))
    if problemas:
        print("PROBLEMAS:")
        for p in problemas:
            print(" -", p)
        return 1
    print("OK — nenhum problema.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
