"""Testes do extract_svg_blocks.py (fixtures em pasta com espaço e acento)."""
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "extract_svg_blocks.py"

SVG = """<svg width="1400" height="900" viewBox="0 0 1400 900" fill="none" xmlns="http://www.w3.org/2000/svg">
<rect width="1400" height="900" fill="#EBEBEB"/>
<rect x="16" y="46" width="1368" height="40" rx="8" fill="white"/>
<path d="M24 106H224C228.4 106 232 109.6 232 114V150C232 154.4 228.4 158 224 158H24V106Z" fill="white"/>
%s
</svg>
"""


def run(svg_text, tmp_path):
    pasta = tmp_path / "Área de Teste 01"
    pasta.mkdir()
    svg = pasta / "fundo página.svg"
    svg.write_text(svg_text, encoding="utf-8", newline="\n")
    return subprocess.run([sys.executable, "-I", str(SCRIPT), str(svg)],
                          capture_output=True, text=True, encoding="utf-8")


def test_svg_rect_and_absolute_path_bbox(tmp_path):
    r = run(SVG % '<path d="M10 20 H110 V70 H10 Z" fill="#fff"/>', tmp_path)
    assert r.returncode == 0, r.stderr
    assert "Pagina (viewBox): 1400 x 900" in r.stdout
    assert "Blocos brancos: 3" in r.stdout
    linhas = [ln.split() for ln in r.stdout.splitlines()]
    assert ["1", "10", "20", "100", "50"] in linhas
    assert ["2", "16", "46", "1368", "40"] in linhas
    assert ["3", "24", "106", "208", "52"] in linhas


def test_svg_relative_path_warns(tmp_path):
    r = run(SVG % '<path d="m10 20 h100 v50 h-100 z" fill="white"/>', tmp_path)
    assert r.returncode == 0, r.stderr
    assert "AVISO" in r.stdout and "relativ" in r.stdout
    assert "Blocos brancos: 2" in r.stdout
