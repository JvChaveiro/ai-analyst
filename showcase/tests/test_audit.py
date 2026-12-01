# -*- coding: utf-8 -*-
"""Testes do audit.py da galeria, numa pasta com espaço e acento no nome."""
import json
import subprocess
import sys
from pathlib import Path

BUILDER = Path(__file__).resolve().parents[1] / "scripts" / "gallery_builder"
sys.path.insert(0, str(BUILDER))

import audit  # noqa: E402


def _projeto(base):
    report = base / "Relatório Ação.Report"
    visual = report / "definition" / "pages" / "p1" / "visuals" / "v1"
    visual.mkdir(parents=True)
    (visual / "visual.json").write_text(
        json.dumps({"name": "v1"}), encoding="utf-8")
    return report


def test_projeto_limpo(tmp_path):
    report = _projeto(tmp_path / "Área de Teste 01")
    n_json, problemas = audit.audit(report)
    assert n_json == 1 and problemas == []


def test_acusa_bom_token_e_nome(tmp_path):
    report = _projeto(tmp_path / "Área de Teste 01")
    visual = report / "definition" / "pages" / "p1" / "visuals" / "v1" / "visual.json"
    visual.write_bytes(b"\xef\xbb\xbf" + json.dumps(
        {"name": "outro", "x": "<VISUAL_NAME>"}).encode("utf-8"))
    _, problemas = audit.audit(report)
    texto = "\n".join(problemas)
    assert "BOM" in texto
    assert "JSON inválido" in texto or "token" in texto or "name != pasta" in texto


def test_cli_devolve_codigo_de_saida(tmp_path):
    report = _projeto(tmp_path / "Área de Teste 01")
    ok = subprocess.run([sys.executable, str(BUILDER / "audit.py"), str(report)],
                        capture_output=True, text=True)
    assert ok.returncode == 0
    (report / "definition" / "pages" / "p1" / "visuals" / "v1" / "visual.json"
     ).write_text("{", encoding="utf-8")
    ruim = subprocess.run([sys.executable, str(BUILDER / "audit.py"), str(report)],
                          capture_output=True, text=True)
    assert ruim.returncode == 1
