#!/usr/bin/env python3
"""catalog.py -- catalogo de documentacao de um trabalho: cliente, documento e relatorio.

O catalogo e um arquivo `catalog.yml` por trabalho (tipicamente `clients/<nome>/docs/catalog.yml`),
passado por `--catalog`. Nada dele e versionado no repositorio da ferramenta.

Uso:
    python -I catalog.py --catalog <yml> list [--status S]
    python -I catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]
    python -I catalog.py --catalog <yml> set-status <documentar|nao_documentar> <id>...
    python -I catalog.py --catalog <yml> check [--root <pasta dos projetos>]
    python -I catalog.py --catalog <yml> freshness <id> [--root <pasta>] [--branch main]

Opcoes globais (antes do subcomando): `--profile markdown|azure-devops-wiki` (regra de nome de
arquivo), `--docs-root <pasta>` (onde ficam os documentos; padrao: a pasta do catalogo).

Formato (subconjunto estrito de YAML, so biblioteca padrao): tres secoes -- clients, documents,
reports --, cada uma uma lista de itens `  - campo: valor` com os demais campos em
`    campo: valor`. Comentario com `#`. Valor com `: ` vai entre aspas duplas. Qualquer outra
forma e erro, com o numero da linha.

Regras do modelo de dados:
    - `documents[].key` e o id do relatorio principal; o titulo comercial vira nome de arquivo;
    - relatorio que aponta para o documento de outro e variante e exige `title` (nome no portal)
      e `variant` (o que difere); variante nao tem inventario nem documento proprios;
    - `documentado` so e escrito pelo validador (validate_doc.py); a mao ficam `documentar` e
      `nao_documentar`.
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pbip_model  # noqa: E402

STATUSES = ("documentar", "documentado", "nao_documentar")
PROFILES = ("markdown", "azure-devops-wiki")
NO_REVISION_TRAILER = "Doc-Revision: none"
STAGE_FILES = {"contexto": ("contexts", "{id}_context.md"),
               "inventario": ("inventory", "{id}_inventory.md"),
               "enriquecido": ("enriched", "{id}_enriched.md")}

_AZURE_ENCODE = {"-": "%2D", ":": "%3A", "<": "%3C", ">": "%3E", "*": "%2A", "?": "%3F", "|": "%7C", '"': "%22"}
_FORBIDDEN_COMMON = set("/\\#%")
_FORBIDDEN_MARKDOWN = set(':*?"<>|')

_FIELDS = {
    "clients": ("key", "title"),
    "documents": ("key", "client", "title"),
    "reports": ("id", "client", "document", "status", "title", "variant"),
}
_REQUIRED = {
    "clients": {"key", "title"},
    "documents": {"key", "client", "title"},
    "reports": {"id", "client", "status"},
}


class CatalogError(Exception):
    """Catalogo mal formado ou titulo invalido para o perfil de publicacao."""


@dataclass(frozen=True)
class Client:
    key: str
    title: str


@dataclass(frozen=True)
class Document:
    key: str
    client: str
    title: str


@dataclass(frozen=True)
class Report:
    id: str
    client: str
    status: str
    document: str | None = None
    title: str | None = None      # nome no portal -- so em variante
    variant: str | None = None    # o que difere do principal -- so em variante


@dataclass
class Catalog:
    clients: dict[str, Client]
    documents: dict[str, Document]
    reports: dict[str, Report]


# ---------------------------------------------------------------------------
# Titulo -> nome de arquivo
# ---------------------------------------------------------------------------

def title_to_filename(title: str, profile: str = "markdown") -> str:
    """Nome de arquivo (sem extensao) de um titulo. Erro em vez de corrigir em silencio.

    markdown: espaco vira '-'; proibidos os caracteres que quebram em algum sistema de arquivos.
    azure-devops-wiki: espaco vira '-', e o hifen literal vira '%2D' (e ':' '*' '?' etc. tambem sao
    codificados), como a Wiki de codigo do Azure DevOps espera.
    """
    if profile not in PROFILES:
        raise CatalogError(f"perfil desconhecido: {profile!r}; use {PROFILES}")
    if not title or title != title.strip():
        raise CatalogError(f"título vazio ou com espaço nas pontas: {title!r}")
    if title.startswith(".") or title.endswith("."):
        raise CatalogError(f"título não pode começar nem terminar com ponto: {title!r}")
    forbidden = _FORBIDDEN_COMMON | (_FORBIDDEN_MARKDOWN if profile == "markdown" else set())
    bad = sorted({c for c in title if c in forbidden or ord(c) < 32 or ord(c) == 127})
    if bad:
        raise CatalogError(f"caractere proibido {bad!r} no título {title!r} (perfil {profile})")
    if profile == "markdown":
        return title.replace(" ", "-")
    return "".join("-" if c == " " else _AZURE_ENCODE.get(c, c) for c in title)


# ---------------------------------------------------------------------------
# Leitura do catalogo
# ---------------------------------------------------------------------------

def _scalar(raw: str, lineno: int) -> str:
    raw = raw.strip()
    if raw.startswith('"'):
        end = raw.find('"', 1)
        if end == -1:
            raise CatalogError(f"linha {lineno}: aspas sem fechamento")
        rest = raw[end + 1:].strip()
        if rest and not rest.startswith("#"):
            raise CatalogError(f"linha {lineno}: texto depois das aspas")
        return raw[1:end]
    value = re.split(r"\s+#", raw, maxsplit=1)[0].strip()
    if not value:
        raise CatalogError(f"linha {lineno}: valor vazio")
    if ": " in value or value.endswith(":"):
        raise CatalogError(f'linha {lineno}: valor com ":" precisa de aspas duplas')
    return value


def parse_catalog(text: str) -> Catalog:
    raw: dict[str, list[dict]] = {k: [] for k in _FIELDS}
    section: str | None = None
    current: dict | None = None
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.fullmatch(r"(\w+):\s*(#.*)?", line)
        if m:
            if m.group(1) not in _FIELDS:
                raise CatalogError(f"linha {lineno}: seção desconhecida '{m.group(1)}'")
            section, current = m.group(1), None
            continue
        m = re.fullmatch(r"  (- |  )(\w+): (.+)", line)
        if not m or section is None:
            raise CatalogError(f"linha {lineno}: formato não reconhecido: {line!r}")
        lead, field, value = m.groups()
        if field not in _FIELDS[section]:
            raise CatalogError(f"linha {lineno}: campo '{field}' não existe em {section}")
        if lead == "- ":
            current = {"_line": lineno}
            raw[section].append(current)
        elif current is None:
            raise CatalogError(f"linha {lineno}: campo fora de item")
        if field in current:
            raise CatalogError(f"linha {lineno}: campo '{field}' repetido no item")
        current[field] = _scalar(value, lineno)

    for sec, items in raw.items():
        for item in items:
            missing = _REQUIRED[sec] - set(item)
            if missing:
                raise CatalogError(f"linha {item['_line']}: {sec} sem {sorted(missing)}")

    def index(sec, key_field, build):
        out = {}
        for item in raw[sec]:
            key = item[key_field]
            if key in out:
                raise CatalogError(f"linha {item['_line']}: {sec} '{key}' repetido")
            out[key] = build(item)
        return out

    for item in raw["reports"]:
        if item["status"] not in STATUSES:
            raise CatalogError(f"linha {item['_line']}: status '{item['status']}' inválido; use {STATUSES}")
    return Catalog(
        clients=index("clients", "key", lambda i: Client(i["key"], i["title"])),
        documents=index("documents", "key", lambda i: Document(i["key"], i["client"], i["title"])),
        reports=index("reports", "id", lambda i: Report(i["id"], i["client"], i["status"], i.get("document"),
                                                      i.get("title"), i.get("variant"))),
    )


def load_catalog(path: Path) -> Catalog:
    return parse_catalog(Path(path).read_text(encoding="utf-8-sig"))


# ---------------------------------------------------------------------------
# Caminhos
# ---------------------------------------------------------------------------

def document_path(cat: Catalog, doc_key: str, docs_root: Path, profile: str = "markdown") -> Path:
    """<docs_root>/<pasta do cliente>/<titulo do documento>.md"""
    doc = cat.documents[doc_key]
    folder = title_to_filename(cat.clients[doc.client].title, profile)
    return Path(docs_root) / folder / f"{title_to_filename(doc.title, profile)}.md"


def document_for_path(cat: Catalog, path: Path, docs_root: Path, profile: str = "markdown") -> Document | None:
    target = Path(path).resolve()
    for key, doc in cat.documents.items():
        try:
            if document_path(cat, key, docs_root, profile).resolve() == target:
                return doc
        except (CatalogError, KeyError):
            continue
    return None


def stage_path(stage: str, report_id: str, catalog_dir: Path) -> Path:
    folder, pattern = STAGE_FILES[stage]
    return Path(catalog_dir) / folder / pattern.format(id=report_id)


def discover_items(root: Path, suffix: str, exclude_top: tuple[str, ...] = ()) -> dict[str, Path]:
    """Pastas '<id><suffix>' sob `root`, sem descer dentro delas. Id repetido e erro.

    Pastas ocultas e as de topo em `exclude_top` (ex.: homologacao) sao ignoradas.
    """
    root = Path(root)
    found: dict[str, Path] = {}
    for dirpath, dirnames, _ in os.walk(root):
        here = Path(dirpath)
        if here == root:
            dirnames[:] = [d for d in dirnames if d not in exclude_top and not d.startswith(".")]
        for name in list(dirnames):
            if name.endswith(".Report") or name.endswith(".SemanticModel"):
                dirnames.remove(name)
                if name.endswith(suffix):
                    item_id = name[: -len(suffix)]
                    if item_id in found:
                        raise CatalogError(f"id repetido: {item_id}")
                    found[item_id] = here / name
    return found


# ---------------------------------------------------------------------------
# Git: datas de revisao e de mudanca do painel
# ---------------------------------------------------------------------------

def git_out(repo_dir: Path, *args: str) -> tuple[int, str]:
    """(codigo de saida, stdout) de `git -C <repo_dir> ...`; (127, "") sem git."""
    try:
        r = subprocess.run(["git", "-C", str(repo_dir), "-c", "core.quotepath=off", *args],
                           capture_output=True, text=True, encoding="utf-8", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return 127, ""
    return r.returncode, r.stdout


def doc_revision_time(doc_path: Path) -> int:
    """Ultima revisao de conteudo do documento (epoch), 0 se desconhecida.

    Segue renomeacao e ignora commits com o trailer `Doc-Revision: none` (commit que so move ou
    ajusta forma). O filtro e feito aqui, em Python: pedir ao git para descartar esses commits
    junto com o acompanhamento de renomeacao faz o git perder o rename quando o commit do rename
    e justamente o descartado.
    """
    key, value = (s.strip() for s in NO_REVISION_TRAILER.split(":", 1))
    doc_path = Path(doc_path)
    code, out = git_out(doc_path.parent, "log", "--follow",
                        f"--format=%ct%x09%(trailers:key={key},valueonly,separator=%x2C)",
                        "--", str(doc_path))
    if code != 0:
        return 0
    for line in out.splitlines():
        stamp, _, trailer = line.partition("\t")
        if stamp.isdigit() and trailer.strip().lower() != value.lower():
            return int(stamp)
    return 0


def doc_is_dirty(doc_path: Path) -> bool:
    """Documento com mudanca ainda nao commitada (esta sendo revisado agora)."""
    doc_path = Path(doc_path)
    code, out = git_out(doc_path.parent, "status", "--porcelain", "--", str(doc_path))
    return code == 0 and bool(out.strip())


def item_commit_time(item_dir: Path, branch: str | None = "main") -> int:
    """Ultimo commit na `branch` de entrega que tocou a pasta (.Report ou .SemanticModel).

    Le a branch de entrega, nao o HEAD: o clone pode estar numa branch de trabalho sem que isso
    mude o painel que o cliente ve. Sem a branch no repositorio, cai para o HEAD.
    """
    item_dir = Path(item_dir)
    refs = [branch, None] if branch else [None]
    for ref in refs:
        args = ["log", "-1", "--format=%ct"] + ([ref] if ref else []) + ["--", str(item_dir)]
        code, out = git_out(item_dir.parent, *args)
        if code == 0:
            out = out.strip()
            return int(out) if out.isdigit() else 0
    return 0


def current_branch(repo_dir: Path) -> str:
    code, out = git_out(repo_dir, "rev-parse", "--abbrev-ref", "HEAD")
    return out.strip() if code == 0 else ""


# ---------------------------------------------------------------------------
# Documento: H1
# ---------------------------------------------------------------------------

def parse_h1(doc_path: Path) -> tuple[str, str] | None:
    """('Painel X', 'Area, Contexto') do H1 '# Painel X (Area, Contexto)'.

    Aceita um prefixo 'Documentação – ' antes do titulo. Sem parenteses, o segundo item e '—'.
    """
    for line in Path(doc_path).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("# "):
            title = re.sub(r"^Documenta[cç][aã]o\s+[–-]\s+", "", line[2:].strip())
            m = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", title)
            return (m.group(1).strip(), m.group(2).strip()) if m else (title, "—")
    return None


# ---------------------------------------------------------------------------
# Integridade
# ---------------------------------------------------------------------------

def check_integrity(cat: Catalog, reports: dict[str, Path], docs_root: Path,
                    profile: str = "markdown") -> list[str]:
    errors: list[str] = []

    for rid in sorted(set(reports) - set(cat.reports)):
        errors.append(f"relatório encontrado sem linha no catálogo: {rid}")
    for rid in sorted(set(cat.reports) - set(reports)):
        errors.append(f"linha do catálogo sem relatório: {rid}")

    for r in cat.reports.values():
        if r.client not in cat.clients:
            errors.append(f"relatório {r.id}: cliente '{r.client}' não existe em clients")
        if r.status == "nao_documentar":
            if r.document:
                errors.append(f"relatório {r.id}: nao_documentar não aponta para documento")
        elif not r.document:
            errors.append(f"relatório {r.id}: status {r.status} exige document")
        elif r.document not in cat.documents:
            errors.append(f"relatório {r.id}: documento '{r.document}' não existe em documents")
        is_variant = bool(r.document) and r.document != r.id
        if is_variant and not (r.title and r.variant):
            errors.append(f"relatório {r.id}: aponta para o documento de outro ({r.document}) e "
                          f"precisa de title (nome no portal) e variant (o que difere)")
        if not is_variant and (r.title or r.variant):
            errors.append(f"relatório {r.id}: title/variant só existem em variante — "
                          f"o principal (ou nao_documentar) usa o título do documento")

    for d in cat.documents.values():
        if d.client not in cat.clients:
            errors.append(f"documento {d.key}: cliente '{d.client}' não existe em clients")
        principal = cat.reports.get(d.key)
        if principal is None or principal.document != d.key or principal.status == "nao_documentar":
            errors.append(f"documento {d.key}: a chave tem que ser o id do relatório principal "
                          f"(que aponta para ele e não é nao_documentar)")

    seen_doc: dict[tuple[str, str], str] = {}
    doc_paths: dict[str, Path] = {}
    for d in cat.documents.values():
        if d.client not in cat.clients:
            continue
        try:
            name = title_to_filename(d.title, profile)
            slot = (d.client, name.casefold())
            if slot in seen_doc:
                errors.append(f"título repetido na pasta {d.client}: {d.title} ({seen_doc[slot]} e {d.key})")
            seen_doc[slot] = d.key
            doc_paths[d.key] = document_path(cat, d.key, docs_root, profile)
        except CatalogError as e:
            errors.append(f"documento {d.key}: {e}")

    for r in cat.reports.values():
        if r.status == "documentado" and r.document in doc_paths and not doc_paths[r.document].exists():
            errors.append(f"relatório {r.id}: documentado, mas o arquivo do documento não existe")

    for key, path in doc_paths.items():
        if not path.exists():
            continue
        h1 = parse_h1(path)
        if h1 is None:
            errors.append(f"documento {key}: H1 ausente (a linha tem que começar com '# ')")
        elif h1[0] != cat.documents[key].title:
            errors.append(f"documento {key}: H1 '{h1[0]}' difere do título do catálogo "
                          f"'{cat.documents[key].title}'")
    return errors


# ---------------------------------------------------------------------------
# Escrita de status
# ---------------------------------------------------------------------------

def set_status(report_ids: set[str], new_status: str, path: Path) -> list[str]:
    """Troca o status das linhas indicadas, preservando comentarios, ordem e fim de linha.

    Devolve os ids alterados. So reescreve a linha `status:` dos ids alvo.
    """
    if new_status not in STATUSES:
        raise CatalogError(f"status inválido: {new_status}")
    with open(path, encoding="utf-8", newline="") as fh:
        lines = fh.read().splitlines(keepends=True)
    changed: list[str] = []
    current: str | None = None
    for i, line in enumerate(lines):
        m = re.match(r"  - id: (\S+)", line)
        if m:
            current = m.group(1)
            continue
        if line.startswith("  - ") or re.match(r"\w", line):
            current = None
            continue
        body = line.rstrip("\r\n")
        m = re.fullmatch(r"(    status: )(\w+)(.*)", body)
        if m and current in report_ids and m.group(2) != new_status:
            lines[i] = f"{m.group(1)}{new_status}{m.group(3)}{line[len(body):]}"
            changed.append(current)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("".join(lines))
    return changed


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _show(label: str, p: Path) -> None:
    print(f"{label}: {p} ({'existe' if p.exists() else 'ausente'})")


def cmd_list(cat: Catalog, args) -> int:
    rows = [r for r in cat.reports.values() if not args.status or r.status == args.status]
    for r in sorted(rows, key=lambda r: r.id):
        doc = ""
        if r.document and r.document != r.id:
            doc = f"variante de {r.document}"
        elif r.document:
            doc = cat.documents[r.document].title if r.document in cat.documents else "(documento não cadastrado)"
        print(f"{r.id}\t{r.client}\t{r.status}\t{doc}")
    return 0


def cmd_where(cat: Catalog, args) -> int:
    entry = cat.reports.get(args.id)
    if entry is None:
        print(f"'{args.id}' não está no catálogo")
        return 1
    catalog_dir = Path(args.catalog).resolve().parent
    root = Path(args.root) if args.root else catalog_dir
    client = cat.clients.get(entry.client)
    print(f"status: {entry.status}")
    print(f"cliente: {entry.client} ({client.title if client else '?'})")
    if entry.status == "nao_documentar":
        return 0
    is_variant = bool(entry.document) and entry.document != args.id
    if is_variant:
        print(f"variante_de: {entry.document}")
        print(f"diferenca: {entry.variant}")
    report_dir = discover_items(root, ".Report", tuple(args.exclude or ())).get(args.id)
    if report_dir is None:
        print(f"relatorio: não encontrado sob {root}")
        return 1
    model_dir = pbip_model.resolve_model(report_dir)
    print(f"relatorio: {report_dir}")
    print(f"modelo: {model_dir.name.removesuffix('.SemanticModel') if model_dir else 'não resolvido'}")
    _show("contexto", stage_path("contexto", args.id, catalog_dir))
    if not is_variant:       # variante nao passa pelas etapas de inventario e enriquecimento
        _show("inventario", stage_path("inventario", args.id, catalog_dir))
        _show("enriquecido", stage_path("enriquecido", args.id, catalog_dir))
    if entry.document:
        try:
            _show("documento", document_path(cat, entry.document, args.docs_root or catalog_dir, args.profile))
        except KeyError:
            print("documento: não cadastrado em documents (cadastrar com o título comercial antes de salvar)")
        except CatalogError as e:
            print(f"documento: título inválido no catálogo — {e}")
    return 0


def cmd_set_status(cat: Catalog, args) -> int:
    if args.status == "documentado":
        print("[ERRO] 'documentado' só é escrito pelo validador (validate_doc.py --catalog), "
              "quando a validação completa passa")
        return 1
    unknown = [i for i in args.ids if i not in cat.reports]
    if unknown:
        print(f"[ERRO] ids fora do catálogo: {', '.join(unknown)}")
        return 1
    changed = set_status(set(args.ids), args.status, Path(args.catalog))
    for rid in changed:
        print(f"{rid} -> {args.status}")
    return 0


def cmd_check(cat: Catalog, args) -> int:
    catalog_dir = Path(args.catalog).resolve().parent
    root = Path(args.root) if args.root else catalog_dir
    reports = discover_items(root, ".Report", tuple(args.exclude or ()))
    errors = check_integrity(cat, reports, args.docs_root or catalog_dir, args.profile)
    for e in errors:
        print(f"[ERRO] {e}")
    print(f"{len(cat.clients)} clientes, {len(cat.documents)} documentos, {len(cat.reports)} relatórios — "
          f"{'OK' if not errors else f'{len(errors)} erro(s)'}")
    return 1 if errors else 0


def cmd_freshness(cat: Catalog, args) -> int:
    from datetime import datetime
    entry = cat.reports.get(args.id)
    if entry is None or not entry.document:
        print(f"'{args.id}' não está no catálogo ou não tem documento")
        return 1
    catalog_dir = Path(args.catalog).resolve().parent
    root = Path(args.root) if args.root else catalog_dir
    report_dir = discover_items(root, ".Report", tuple(args.exclude or ())).get(args.id)
    if report_dir is None:
        print(f"relatorio: não encontrado sob {root}")
        return 1
    doc = document_path(cat, entry.document, args.docs_root or catalog_dir, args.profile)
    if not doc.exists():
        print("documento: ausente — nada a comparar")
        return 1
    model_dir = pbip_model.resolve_model(report_dir)
    panel = max(item_commit_time(report_dir, args.branch), item_commit_time(model_dir, args.branch) if model_dir else 0)
    revised = int(datetime.now().timestamp()) if doc_is_dirty(doc) else doc_revision_time(doc)
    branch_now = current_branch(report_dir.parent)
    if branch_now and branch_now != args.branch:
        print(f"[aviso] o clone está na branch '{branch_now}', não na '{args.branch}': as datas vêm da "
              f"'{args.branch}', mas pastas e .pbir são lidos do disco desta branch")
    fmt = lambda t: datetime.fromtimestamp(t).strftime("%Y-%m-%d") if t else "—"
    print(f"revisao_doc: {fmt(revised)}")
    print(f"mudanca_painel: {fmt(panel)}")
    behind = bool(panel) and revised < panel
    print("frescor: " + ("DOC ATRÁS DO PAINEL — revisar" if behind else "em dia"))
    return 1 if behind else 0


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(prog="catalog.py", description="Catálogo de documentação de um trabalho.")
    ap.add_argument("--catalog", required=True, help="caminho do catalog.yml do trabalho")
    ap.add_argument("--profile", choices=PROFILES, default="markdown", help="regra de nome de arquivo")
    ap.add_argument("--docs-root", help="pasta dos documentos (padrão: a pasta do catálogo)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list")
    p.add_argument("--status", choices=STATUSES)
    for name in ("where", "check", "freshness"):
        p = sub.add_parser(name)
        if name != "check":
            p.add_argument("id")
        p.add_argument("--root", help="pasta onde estão os projetos (padrão: a pasta do catálogo)")
        p.add_argument("--exclude", action="append", help="pasta de topo a ignorar (repetível)")
        if name == "freshness":
            p.add_argument("--branch", default="main", help="branch de entrega do repositório dos relatórios")
    p = sub.add_parser("set-status")
    p.add_argument("status", choices=("documentar", "nao_documentar", "documentado"))
    p.add_argument("ids", nargs="+")

    args = ap.parse_args(argv)
    try:
        cat = load_catalog(Path(args.catalog))
    except (CatalogError, OSError) as e:
        print(f"[ERRO] catálogo: {e}")
        return 1
    handler = {"list": cmd_list, "where": cmd_where, "set-status": cmd_set_status,
               "check": cmd_check, "freshness": cmd_freshness}[args.cmd]
    try:
        return handler(cat, args)
    except CatalogError as e:
        print(f"[ERRO] {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
