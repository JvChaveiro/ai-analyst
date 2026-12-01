"""Configuracao dos testes do pipeline de documentacao.

- coloca `scripts/` no sys.path (o `-I` e o pytest nao o fazem sozinhos);
- `project`: copia do projeto sintetico `sales_demo` numa pasta com ESPACO e ACENTO no nome
  (Restricao 15: todo teste que recebe caminho usa uma pasta assim);
- `git`: helper para repositorios temporarios.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))

FIXTURE = HERE / "fixtures" / "sales_demo"


@pytest.fixture
def work(tmp_path) -> Path:
    """Pasta de trabalho com espaco e acento."""
    folder = tmp_path / "Área de Teste 01"
    folder.mkdir()
    return folder


@pytest.fixture
def project(work) -> Path:
    """Copia gravavel de sales_demo; devolve a pasta do projeto (onde esta o .pbip)."""
    dest = work / "sales_demo"
    shutil.copytree(FIXTURE, dest)
    return dest


def run_git(repo: Path, *args: str, date: str | None = None) -> str:
    env = dict(os.environ)
    if date:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    r = subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True,
                       text=True, encoding="utf-8", env=env)
    return r.stdout


@pytest.fixture
def git():
    return run_git


def init_repo(repo: Path, branch: str = "main") -> None:
    run_git(repo, "init", "-q", "-b", branch)
    run_git(repo, "config", "user.email", "test")
    run_git(repo, "config", "user.name", "t")
    run_git(repo, "config", "commit.gpgsign", "false")


@pytest.fixture
def init_git():
    return init_repo
