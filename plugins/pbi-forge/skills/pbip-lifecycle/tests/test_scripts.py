"""Testes dos scripts de pbip-lifecycle. Toda pasta de trabalho tem espaço e acento no nome."""
import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

from new_logical_id import new_logical_id  # noqa: E402
from rename_pbip_project import rename_pbip_project  # noqa: E402
from scan_logical_ids import find_orphan_pbir, scan_logical_ids  # noqa: E402


def platform_text(kind: str, name: str, logical_id: str, crlf: bool = True) -> str:
    body = (
        "{\n"
        '  "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",\n'
        '  "metadata": {\n'
        f'    "type": "{kind}",\n'
        f'    "displayName": "{name}"\n'
        "  },\n"
        '  "config": {\n'
        '    "version": "2.0",\n'
        f'    "logicalId": "{logical_id}"\n'
        "  }\n"
        "}\n"
    )
    return body.replace("\n", "\r\n") if crlf else body


def write(path: Path, text: str, bom: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    path.write_bytes(data)


def make_project(base: Path, name: str = "cliente__vendas", thin: bool = False) -> Path:
    """Cria um projeto mínimo. Devolve o .pbip (ou a pasta .Report, se thin)."""
    rid, mid = str(uuid.uuid4()), str(uuid.uuid4())
    rep = base / f"{name}.Report"
    write(rep / ".platform", platform_text("Report", name, rid), bom=True)
    model_ref = f"../{name}.SemanticModel"
    write(
        rep / "definition.pbir",
        json.dumps({"version": "4.0", "datasetReference": {"byPath": {"path": model_ref}}}, indent=2) + "\n",
    )
    if thin:
        return rep
    sm = base / f"{name}.SemanticModel"
    write(sm / ".platform", platform_text("SemanticModel", name, mid))
    write(sm / "definition.pbism", json.dumps({"version": "4.2"}) + "\n")
    write(
        base / f"{name}.pbip",
        json.dumps({"version": "1.0", "artifacts": [{"report": {"path": f"{name}.Report"}}]}, indent=2) + "\n",
    )
    return base / f"{name}.pbip"


@pytest.fixture
def work(tmp_path: Path) -> Path:
    d = tmp_path / "Área de Teste 01"
    d.mkdir()
    return d


def test_scan_finds_duplicate_after_folder_copy(work: Path):
    make_project(work / "a", "cliente__vendas")
    shutil.copytree(work / "a", work / "b")  # clone por cópia de pasta
    dups = scan_logical_ids(work)
    assert len(dups) == 2  # Report e SemanticModel
    for paths in dups.values():
        assert len(paths) == 2
        assert {p.parent.parent.name for p in paths} == {"a", "b"}


def test_scan_clean_returns_empty(work: Path):
    make_project(work / "a", "cliente__vendas")
    make_project(work / "b", "cliente__estoque")
    assert scan_logical_ids(work) == {}


def test_scan_cli_exit_code_with_accent_and_space(work: Path):
    make_project(work / "a")
    shutil.copytree(work / "a", work / "b")

    def run():
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPTS / "scan_logical_ids.py"), str(work)],
            capture_output=True, text=True, encoding="utf-8",
        )

    assert run().returncode == 1
    shutil.rmtree(work / "b")
    assert run().returncode == 0


def test_orphan_pbir_detected(work: Path):
    make_project(work / "a", "cliente__vendas")
    assert find_orphan_pbir(work) == []
    shutil.rmtree(work / "a" / "cliente__vendas.SemanticModel")
    orphans = find_orphan_pbir(work)
    assert len(orphans) == 1 and orphans[0][0].name == "definition.pbir"


def test_new_logical_id_changes_only_that_value(work: Path):
    make_project(work / "a")
    item = work / "a" / "cliente__vendas.Report"
    other = work / "a" / "cliente__vendas.SemanticModel"
    before = (item / ".platform").read_bytes()
    other_before = (other / ".platform").read_bytes()
    old, new = new_logical_id(item)
    after = (item / ".platform").read_bytes()
    assert old != new and uuid.UUID(new)
    assert before.startswith(b"\xef\xbb\xbf") and after.startswith(b"\xef\xbb\xbf")  # BOM intacto
    assert before.count(b"\r\n") == after.count(b"\r\n")  # CRLF intacto
    assert len(before) == len(after)
    assert after == before.replace(old.encode(), new.encode())
    assert json.loads(after.decode("utf-8-sig"))["config"]["logicalId"] == new
    assert (other / ".platform").read_bytes() == other_before  # outro item não se toca


def test_rename_dry_run_lists_ops_without_touching_disk(work: Path):
    pbip = make_project(work / "a")
    snapshot = {p.relative_to(work): p.read_bytes() for p in work.rglob("*") if p.is_file()}
    ops = rename_pbip_project(pbip, "cliente__estoque")
    assert len(ops) == 7  # 4 edições + 3 renames
    assert sum(o.startswith("renomear") for o in ops) == 3
    assert sum(o.startswith("editar") for o in ops) == 4
    after = {p.relative_to(work): p.read_bytes() for p in work.rglob("*") if p.is_file()}
    assert after == snapshot


def test_rename_apply_updates_pbip_pbir_and_platform_displayname(work: Path):
    pbip = make_project(work / "a")
    base = work / "a"
    ids_before = {
        k: json.loads((base / f"cliente__vendas.{k}" / ".platform").read_bytes().decode("utf-8-sig"))["config"]["logicalId"]
        for k in ("Report", "SemanticModel")
    }
    ops = rename_pbip_project(pbip, "cliente__estoque_v2.1", apply=True)
    assert len(ops) == 7
    assert not (base / "cliente__vendas.pbip").exists()
    new = "cliente__estoque_v2.1"
    assert json.loads((base / f"{new}.pbip").read_text("utf-8"))["artifacts"][0]["report"]["path"] == f"{new}.Report"
    pbir = json.loads((base / f"{new}.Report" / "definition.pbir").read_text("utf-8"))
    assert pbir["datasetReference"]["byPath"]["path"] == f"../{new}.SemanticModel"
    for k in ("Report", "SemanticModel"):
        raw = (base / f"{new}.{k}" / ".platform").read_bytes()
        data = json.loads(raw.decode("utf-8-sig"))
        assert data["metadata"]["displayName"] == new
        assert data["config"]["logicalId"] == ids_before[k]  # identidade preservada
    assert (base / f"{new}.Report" / ".platform").read_bytes().startswith(b"\xef\xbb\xbf")
    assert find_orphan_pbir(work) == []
    assert scan_logical_ids(work) == {}


def test_rename_thin_report(work: Path):
    rep = make_project(work / "a", "cliente__vendas", thin=True)
    ops = rename_pbip_project(rep, "cliente__vendas_gerente")
    assert len(ops) == 2  # 1 edição (.platform) + 1 rename
    assert not (work / "a" / "cliente__vendas_gerente.Report").exists()
    rename_pbip_project(rep, "cliente__vendas_gerente", apply=True)
    new = work / "a" / "cliente__vendas_gerente.Report"
    data = json.loads((new / ".platform").read_bytes().decode("utf-8-sig"))
    assert data["metadata"]["displayName"] == "cliente__vendas_gerente"
    # o definition.pbir aponta para o modelo compartilhado e não se toca
    pbir = json.loads((new / "definition.pbir").read_text("utf-8"))
    assert pbir["datasetReference"]["byPath"]["path"] == "../cliente__vendas.SemanticModel"


def test_rename_refuses_existing_destination_and_bad_name(work: Path):
    pbip = make_project(work / "a")
    (work / "a" / "cliente__estoque.Report").mkdir()
    with pytest.raises(ValueError):
        rename_pbip_project(pbip, "cliente__estoque", apply=True)
    with pytest.raises(ValueError):
        rename_pbip_project(pbip, "nome:invalido")
    with pytest.raises(ValueError):
        rename_pbip_project(pbip, "termina_em_ponto.")


def test_rename_only_case_change(work: Path):
    pbip = make_project(work / "a", "cliente__vendas")
    rename_pbip_project(pbip, "Cliente__Vendas", apply=True)
    names = {p.name for p in (work / "a").iterdir()}
    assert names == {"Cliente__Vendas.pbip", "Cliente__Vendas.Report", "Cliente__Vendas.SemanticModel"}
