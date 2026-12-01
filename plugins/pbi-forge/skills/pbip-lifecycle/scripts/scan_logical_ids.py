#!/usr/bin/env python3
"""Varre uma pasta atrás de `logicalId` duplicado nos `.platform` (checagem 100% do repositório).

Uso:
  python scan_logical_ids.py <pasta> [--orphans]

- Sem flag: lista cada `logicalId` que aparece em mais de um `.platform` e sai com 1 se houver.
- `--orphans`: acrescenta os `definition.pbir` cujo `datasetReference.byPath.path` aponta para uma
  pasta que não existe (modelo renomeado sem repontar o relatório). Também sai com 1.

Duplicidade em workspaces diferentes é inofensiva; no mesmo workspace estoura no primeiro sync.
O primeiro nível de pasta abaixo de <pasta> é impresso junto, para separar um caso do outro
(considere cada pasta de topo como um workspace).

Só biblioteca padrão.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".worktrees"}


def _walk(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        yield Path(dirpath), filenames


def _read_json(path: Path):
    try:
        return json.loads(path.read_bytes().decode("utf-8-sig"))
    except (OSError, ValueError):
        return None


def scan_logical_ids(root: Path) -> dict[str, list[Path]]:
    """Devolve só os `logicalId` repetidos: {id: [pasta do item, ...]}."""
    root = Path(root)
    found: dict[str, list[Path]] = defaultdict(list)
    for folder, files in _walk(root):
        if ".platform" not in files:
            continue
        data = _read_json(folder / ".platform")
        logical = (data or {}).get("config", {}).get("logicalId") if isinstance(data, dict) else None
        if logical:
            found[str(logical).lower()].append(folder / ".platform")
    return {k: v for k, v in found.items() if len(v) > 1}


def find_orphan_pbir(root: Path) -> list[tuple[Path, str]]:
    """`definition.pbir` com `byPath` para pasta inexistente: [(pbir, caminho apontado)]."""
    orphans = []
    for folder, files in _walk(Path(root)):
        if "definition.pbir" not in files:
            continue
        data = _read_json(folder / "definition.pbir")
        if not isinstance(data, dict):
            continue
        target = (data.get("datasetReference") or {}).get("byPath", {}).get("path")
        if target and not (folder / target).is_dir():
            orphans.append((folder / "definition.pbir", target))
    return orphans


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", type=Path)
    ap.add_argument("--orphans", action="store_true", help="também confere definition.pbir órfão")
    args = ap.parse_args(argv)
    root = args.root.resolve()
    bad = False

    dups = scan_logical_ids(root)
    for logical, paths in sorted(dups.items()):
        bad = True
        print(f"DUPLICADO {logical}")
        for p in paths:
            rel = p.parent.relative_to(root)
            top = rel.parts[0] if len(rel.parts) > 1 else "(raiz)"
            print(f"  [{top}] {rel.as_posix()}")
    if not dups:
        print("OK: nenhum logicalId duplicado")

    if args.orphans:
        orphans = find_orphan_pbir(root)
        for pbir, target in orphans:
            bad = True
            print(f"ÓRFÃO {pbir.relative_to(root).as_posix()} -> {target}")
        if not orphans:
            print("OK: nenhum definition.pbir órfão")
    return 1 if bad else 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
