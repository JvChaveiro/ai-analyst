#!/usr/bin/env python3
"""Renomeia um projeto PBIP (3 renames em disco + 4 arquivos de conteúdo).

Uso:
  python rename_pbip_project.py <caminho> <novo-nome> [--apply]

<caminho> é o `.pbip` (projeto completo) ou a pasta `.Report` (relatório fino, sem modelo próprio).
Sem `--apply` só lista as operações (dry run).

Projeto completo (7 operações):
  editar   <nome>.pbip                      artifacts[0].report.path
  editar   <nome>.Report/.platform          metadata.displayName
  editar   <nome>.Report/definition.pbir    datasetReference.byPath.path
  editar   <nome>.SemanticModel/.platform   metadata.displayName
  renomear <nome>.Report, <nome>.SemanticModel, <nome>.pbip
Relatório fino (2 operações): `displayName` do `.platform` + rename da pasta `.Report`.

Não toca no `logicalId`, em ids de página/visual nem em StaticResources. Os valores são trocados
por substituição exata do literal JSON (BOM e CRLF ficam intactos). Rename de disco é por
`Path.rename`: dentro de um repositório git, prefira renomear com `git mv` e usar este script só
para as edições (ou rode-o e deixe o git detectar o rename). Renomear o modelo compartilhado
obriga a repontar o `definition.pbir` de cada relatório filho no mesmo commit
(`scan_logical_ids.py --orphans` acusa os que sobrarem).

Só biblioteca padrão.
"""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path

INVALID_CHARS = set('\\/:*?"<>|')


def _check_name(new_name: str) -> None:
    if not new_name or new_name != new_name.strip():
        raise ValueError("nome vazio ou com espaço nas pontas")
    if INVALID_CHARS & set(new_name):
        raise ValueError(f"nome com caractere inválido: {''.join(sorted(INVALID_CHARS & set(new_name)))}")
    if new_name.endswith("."):
        raise ValueError("nome não pode terminar em ponto")


def _replace_literal(path: Path, old_value: str, new_value: str, check) -> None:
    """Troca o literal JSON `"old_value"` por `"new_value"`, exigindo 1 ocorrência."""
    raw = path.read_bytes()
    data = json.loads(raw.decode("utf-8-sig"))
    if check(data) != old_value:
        raise ValueError(f"{path}: valor atual inesperado: {check(data)!r} (esperado {old_value!r})")
    old_lit = json.dumps(old_value, ensure_ascii=False).encode("utf-8")
    new_lit = json.dumps(new_value, ensure_ascii=False).encode("utf-8")
    if raw.count(old_lit) != 1:
        raise ValueError(f"{path}: literal {old_lit.decode()} aparece {raw.count(old_lit)} vezes (esperado 1)")
    out = raw.replace(old_lit, new_lit)
    json.loads(out.decode("utf-8-sig"))
    path.write_bytes(out)


def _move(src: Path, dst: Path) -> None:
    if src.name.lower() == dst.name.lower() and src.name != dst.name:
        tmp = src.with_name(src.name + "." + uuid.uuid4().hex[:8] + ".tmp")
        src.rename(tmp)  # rename só de caixa passa por nome temporário
        tmp.rename(dst)
    else:
        src.rename(dst)


def rename_pbip_project(pbip: Path, new_name: str, apply: bool = False) -> list[str]:
    """Devolve as operações; aplica com `apply=True`. `pbip` = `.pbip` ou pasta `.Report` (fino)."""
    _check_name(new_name)
    pbip = Path(pbip)
    folder = pbip.parent
    thin = pbip.is_dir() and pbip.name.endswith(".Report")
    if not thin and pbip.suffix != ".pbip":
        raise ValueError("informe o .pbip (projeto completo) ou a pasta .Report (relatório fino)")
    old = pbip.name[: -len(".Report")] if thin else pbip.stem
    if old == new_name:
        raise ValueError("o nome novo é igual ao atual")

    report_old, report_new = folder / f"{old}.Report", folder / f"{new_name}.Report"
    model_old, model_new = folder / f"{old}.SemanticModel", folder / f"{new_name}.SemanticModel"
    pbip_old, pbip_new = folder / f"{old}.pbip", folder / f"{new_name}.pbip"
    if not report_old.is_dir():
        raise ValueError(f"{report_old} não existe")

    edits: list[tuple[str, Path, str, str, object]] = []  # (descrição, arquivo, antigo, novo, leitor)
    renames: list[tuple[Path, Path]] = [(report_old, report_new)]
    if not thin:
        if not model_old.is_dir() or not pbip_old.is_file():
            raise ValueError("projeto completo precisa de .pbip, .Report e .SemanticModel")
        edits.append((f"{old}.pbip: artifacts[0].report.path", pbip_old, f"{old}.Report", f"{new_name}.Report",
                      lambda d: d["artifacts"][0]["report"]["path"]))
    edits.append((f"{old}.Report/.platform: metadata.displayName", report_old / ".platform", old, new_name,
                  lambda d: d["metadata"]["displayName"]))
    if not thin:
        edits.append((f"{old}.Report/definition.pbir: datasetReference.byPath.path", report_old / "definition.pbir",
                      f"../{old}.SemanticModel", f"../{new_name}.SemanticModel",
                      lambda d: d["datasetReference"]["byPath"]["path"]))
        edits.append((f"{old}.SemanticModel/.platform: metadata.displayName", model_old / ".platform", old, new_name,
                      lambda d: d["metadata"]["displayName"]))
        renames += [(model_old, model_new), (pbip_old, pbip_new)]

    for src, dst in renames:
        if dst.exists() and src.name.lower() != dst.name.lower():
            raise ValueError(f"destino já existe: {dst}")

    ops = [f"editar {desc}: {o} -> {n}" for desc, _f, o, n, _r in edits]
    ops += [f"renomear {s.name} -> {d.name}" for s, d in renames]
    if not apply:
        return ops

    for _desc, path, o, n, reader in edits:
        _replace_literal(path, o, n, reader)
    for src, dst in renames:
        _move(src, dst)
    return ops


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", type=Path)
    ap.add_argument("new_name")
    ap.add_argument("--apply", action="store_true", help="aplica (sem a flag, só lista)")
    args = ap.parse_args(argv)
    try:
        ops = rename_pbip_project(args.path, args.new_name, apply=args.apply)
    except ValueError as exc:
        print(f"ERRO: {exc}", file=sys.stderr)
        return 1
    for op in ops:
        print(op)
    print("aplicado" if args.apply else "dry run: nada foi alterado (use --apply)")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
