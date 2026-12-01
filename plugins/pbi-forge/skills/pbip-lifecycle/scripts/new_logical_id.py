#!/usr/bin/env python3
"""Troca o `logicalId` do `.platform` de um item (pasta `.Report` ou `.SemanticModel`).

Uso:
  python new_logical_id.py <pasta-do-item> [<pasta-do-item> ...]

A troca é por substituição EXATA da string do GUID (36 -> 36 caracteres) nos bytes do arquivo,
com um `uuid4` por arquivo. BOM, CRLF e o resto do `.platform` ficam intactos. O JSON nunca é
reescrito.

ATENÇÃO: só use em item que NUNCA foi vinculado a um workspace (clone novo). Trocar o id de
item já vinculado faz o Serviço excluir e recriar o item (ids do Embedded mudam).
"""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path


def new_logical_id(item_dir: Path) -> tuple[str, str]:
    """Troca o logicalId do `.platform` em `item_dir`. Devolve (antigo, novo)."""
    platform = Path(item_dir) / ".platform"
    raw = platform.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    old = (data.get("config") or {}).get("logicalId")
    if not old:
        raise ValueError(f"{platform}: sem config.logicalId")
    old_bytes = old.encode("utf-8")
    if raw.count(old_bytes) != 1:
        raise ValueError(f"{platform}: o valor do logicalId aparece {raw.count(old_bytes)} vezes (esperado: 1)")
    new = str(uuid.uuid4())
    out = raw.replace(old_bytes, new.encode("utf-8"))
    if len(out) != len(raw):
        raise ValueError(f"{platform}: tamanho mudou (logicalId fora do formato de 36 caracteres)")
    platform.write_bytes(out)
    json.loads(out.decode("utf-8-sig"))  # confere que continua JSON válido
    return old, new


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in {"-h", "--help"}:
        print(__doc__)
        return 2
    for item in args:
        old, new = new_logical_id(Path(item))
        print(f"{item}: {old} -> {new}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
