import json
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
EXAMPLES = sorted((SKILL / "exemplos").glob("*.spec.json"))


def generate(spec, out):
    return subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "generate_mockup.py"), str(spec), "--out", str(out)],
        capture_output=True, encoding="utf-8")


@pytest.mark.parametrize("spec", EXAMPLES, ids=lambda p: p.name)
def test_example_passes(spec, tmp_path):
    run = generate(spec, tmp_path)
    assert run.returncode == 0, run.stdout + run.stderr


def test_short_slicer_is_rejected(tmp_path):
    spec = json.loads(EXAMPLES[0].read_text(encoding="utf-8"))
    spec["filtros"]["h"] = 60
    path = tmp_path / "short.spec.json"
    path.write_text(json.dumps(spec), encoding="utf-8")
    run = generate(path, tmp_path)
    assert run.returncode == 1
    assert "REPROVADO: filtros" in run.stdout


def test_client_standard_overrides_house(tmp_path):
    std = tmp_path / "padrao.json"
    std.write_text(json.dumps({"margem": 15, "vao": 10, "cores": {"tela": "#F2EAE3"}}), encoding="utf-8")
    run = subprocess.run(
        [sys.executable, str(SKILL / "scripts" / "generate_mockup.py"), str(EXAMPLES[-1]),
         "--out", str(tmp_path), "--padrao", str(std)],
        capture_output=True, encoding="utf-8")
    assert run.returncode == 0, run.stdout + run.stderr
    back = next(tmp_path.glob("*.fundo.svg")).read_text(encoding="utf-8")
    assert "#F2EAE3" in back and 'x="15"' in back
