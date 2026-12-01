import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from derive_theme import derive_theme  # noqa: E402

SCRIPT = Path(__file__).resolve().parent.parent / "derive_theme.py"


def base():
    return {
        "name": "default_theme",
        "background": "#aabbcc",
        "dataColors": ["#111111", "#222222"],
        "textClasses": {"title": {"fontFace": "DIN", "color": "#AABBCC"}},
        "visualStyles": {"*": {"*": {"x": [{"note": "#hashtag"}]}}},
    }


def test_replaces_mapped_hex_case_insensitive():
    out = derive_theme(base(), {"name": "cliente", "colors": {"#AABBCC": "#111111"}})
    assert out["background"] == "#111111"
    assert out["textClasses"]["title"]["color"] == "#111111"


def test_leaves_non_color_strings():
    out = derive_theme(base(), {"name": "cliente", "colors": {"#AABBCC": "#111111"}})
    assert out["textClasses"]["title"]["fontFace"] == "DIN"
    assert out["visualStyles"]["*"]["*"]["x"][0]["note"] == "#hashtag"


def test_sets_name():
    out = derive_theme(base(), {"name": "cliente_exemplo", "colors": {}})
    assert out["name"] == "cliente_exemplo"


def test_datacolors_override():
    tokens = {"name": "c", "colors": {}, "dataColors": ["#AAAAAA", "#BBBBBB", "#CCCCCC"]}
    assert derive_theme(base(), tokens)["dataColors"] == ["#AAAAAA", "#BBBBBB", "#CCCCCC"]


def test_does_not_mutate_input():
    b = base()
    derive_theme(b, {"name": "c", "colors": {"#AABBCC": "#111111"}})
    assert b["background"] == "#aabbcc"


def test_cli_writes_utf8_without_bom(tmp_path):
    pasta = tmp_path / "Área de Teste 01"
    pasta.mkdir()
    (pasta / "base.json").write_text(json.dumps(base(), ensure_ascii=False), encoding="utf-8")
    (pasta / "tokens.json").write_text(
        json.dumps({"name": "Cliente Ação", "colors": {"#AABBCC": "#111111"}}, ensure_ascii=False),
        encoding="utf-8",
    )
    out = pasta / "saída" / "tema.json"
    r = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--base", str(pasta / "base.json"),
         "--tokens", str(pasta / "tokens.json"), "--out", str(out)],
        capture_output=True, text=True,
    )
    assert r.returncode == 0, r.stderr
    raw = out.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf")
    assert b"\r" not in raw
    data = json.loads(raw.decode("utf-8"))
    assert data["name"] == "Cliente Ação"
    assert data["background"] == "#111111"
