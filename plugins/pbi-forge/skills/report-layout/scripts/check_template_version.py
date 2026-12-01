"""Confere se o template blank-report do plugin esta atras dos relatorios em uso.

Uso:
  python check_template_version.py <pasta dos relatorios de referencia, onde ficam os projetos PBIP>

Compara tres versoes que o Power BI Desktop grava ao salvar um projeto PBIP, cada uma
contra a mais nova encontrada nos relatorios da pasta:
  - report.json      ($schema .../report/<versao>/schema.json)
  - page.json        ($schema .../page/<versao>/schema.json, a maior entre as paginas)
  - definition.pbir  (campo "version")
Se alguma estiver mais nova num relatorio, o template foi gerado num Desktop mais
antigo: avisa e sai com codigo 1. Pasta inexistente ou sem nenhum report.json:
sai com codigo 2 (caminho errado nao passa como "em dia"). Receita de recriacao em
templates/blank-report/VERSION.md.

Apenas biblioteca padrao. Saida em UTF-8.
"""
import argparse
import glob
import json
import os
import re
import sys

# Garante saida UTF-8 mesmo em console Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PLUGIN_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
TEMPLATE = os.path.join(PLUGIN_ROOT, "templates", "blank-report", "blank_report.Report")


def _do_schema(tipo):
    padrao = re.compile(r"/%s/(\d+(?:\.\d+)*)/schema\.json$" % tipo)

    def ler(dados):
        m = padrao.search(dados.get("$schema", ""))
        return m.group(1) if m else None
    return ler


def _do_campo_version(dados):
    v = str(dados.get("version", ""))
    return v if re.fullmatch(r"\d+(?:\.\d+)*", v) else None


# (nome, glob relativo a uma pasta *.Report ou a raiz dos relatorios, leitor da versao)
PECAS = [
    ("report.json", os.path.join("definition", "report.json"), _do_schema("report")),
    ("page.json", os.path.join("definition", "pages", "*", "page.json"), _do_schema("page")),
    ("definition.pbir", "definition.pbir", _do_campo_version),
]


def versao(caminho, leitor):
    """Versao de um arquivo como tupla de inteiros, ou None."""
    try:
        with open(caminho, encoding="utf-8-sig") as f:
            texto_versao = leitor(json.load(f))
    except (OSError, ValueError, AttributeError):
        return None
    return tuple(int(p) for p in texto_versao.split(".")) if texto_versao else None


def mais_nova(arquivos, leitor):
    """(versao, caminho) mais nova entre os arquivos, ou (None, None)."""
    melhor, onde = None, None
    for caminho in arquivos:
        v = versao(caminho, leitor)
        if v is not None and (melhor is None or v > melhor):
            melhor, onde = v, caminho
    return melhor, onde


def texto(v):
    return ".".join(str(p) for p in v)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("relatorios", help="pasta com os projetos PBIP (busca recursiva)")
    args = ap.parse_args()

    # Caminho errado nao pode passar como "em dia": sai com 2.
    if not os.path.isdir(args.relatorios):
        print("ERRO: a pasta %s nao existe — passe a pasta que contem os projetos PBIP "
              "de referencia (clients/<nome>/ ou a pasta onde voce salva os relatorios)."
              % args.relatorios)
        return 2

    atrasado = False
    for nome, rel, leitor in PECAS:
        modelo, _ = mais_nova(glob.glob(os.path.join(TEMPLATE, rel)), leitor)
        if modelo is None:
            raise SystemExit("Nao consegui ler a versao de %s no template em %s" % (nome, TEMPLATE))
        em_uso, onde = mais_nova(
            glob.glob(os.path.join(args.relatorios, "**", rel), recursive=True), leitor)
        if em_uso is None:
            if nome == "report.json":
                print("ERRO: nenhum report.json com $schema reconhecido em %s — confira o caminho."
                      % args.relatorios)
                return 2
            print("%s: template %s; nenhum relatorio com versao reconhecida" % (nome, texto(modelo)))
            continue
        print("%s: template %s; mais novo em uso %s (%s)" % (nome, texto(modelo), texto(em_uso), onde))
        if modelo < em_uso:
            print("AVISO: template mais antigo que %s em %s (%s < %s) — recriar o template antes "
                  "de usar (receita em templates/blank-report/VERSION.md)."
                  % (onde, nome, texto(modelo), texto(em_uso)))
            atrasado = True

    if atrasado:
        return 1
    print("OK: template em dia.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
