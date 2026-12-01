#!/usr/bin/env python3
"""validate_doc.py -- Etapa 4 do pipeline: valida a documentacao de um painel em 3 camadas.

Uso:
    python -I validate_doc.py <doc.md> --pbip <pbip> [--glossary <glossario.md>]
        [--catalog <catalog.yml>] [--layer 1,2,3] [--profile markdown|azure-devops-wiki]
        [--docs-root <pasta>] [--wiki-root <pasta>]

Camadas:
    1 SINTATICA   secoes 1-4 e de pagina, separadores, sumario (ancoras), bullets, backticks
    2 ESTRUTURAL  documento x relatorio real (lido de `--pbip` pelo pbip_model.py): paginas,
                  ordem, visibilidade, tooltip, slicers, sincronizacao, titulos e ordem dos
                  visuais, e visuais do painel que faltam no documento
    3 CONTEUDO    campos `Regra` (e `[TODO]` restantes) e glossario do trabalho (`--glossary`)

`<pbip>` e o arquivo `.pbip`, a pasta do projeto ou a pasta `.Report`. Sem `--pbip`, a camada 2 e
pulada com aviso. O glossario e uma tabela Markdown: a primeira coluna lista os termos canonicos.

Saida 0 sem erro, 1 com erro. Com `--catalog`, a validacao COMPLETA (sem `--layer`) sem erro
promove o relatorio principal do documento e as variantes a `documentado` no catalogo --
`documentado` so e escrito aqui.
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog as cat_mod  # noqa: E402
import pbip_model as pm  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
else:  # pragma: no cover
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

RE_HEADING = re.compile(r"^(#{1,4})\s+(.+)$", re.MULTILINE)
RE_SECTION_NUM = re.compile(r"^##\s+(\d+)\.\s+(.+)$", re.MULTILINE)
RE_SEPARATOR = re.compile(r"^---\s*$", re.MULTILINE)
RE_MEASURE_FIELD = re.compile(r"^\s+- Medidas?:\s+(.+)$", re.MULTILINE)
RE_REGRA_FIELD = re.compile(r"^\s+- `Regra`:\s*(.*)$", re.MULTILINE)
RE_SUMARIO_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
RE_PAGINA_HEADING = re.compile(r"^##\s+\d+\.\s+Página:\s+(.+)$", re.MULTILINE)
RE_TABLE_MD = re.compile(r"^\|.+\|[ \t]*\n\|[ \t:|-]+\|[ \t]*$", re.MULTILINE)
RE_HIDDEN_NOTE = re.compile(r">\s*🔒\s*\*\*Página acessível")
RE_FIELD_BRACKET = re.compile(r"`([A-Za-z_][A-Za-z0-9_ ]*)\[([^\]`]+)\]`")
RE_DOC_VISUAL_NAME = re.compile(r"^-\s+\*\*([^*]+)\*\*", re.MULTILINE)
RE_ANCHOR_UNCONFIRMED = re.compile(r"[^\w\s.:-]")
FIELD_NAMES = {"Regra", "Informativo (i)", "Medida", "Medidas", "Informativo", "(sem título)"}
DECORATIVE = {"basicShape", "image", "shape", "actionButton", "pageNavigator", ""}
SKIP_ORDER = DECORATIVE | {"slicer", "advancedSlicerVisual", "listSlicer", "textSlicer"}
REQUIRED_SECTIONS = {
    "1": "Objetivo do Documento",
    "2": "Informações de Acesso e Configuração",
    "3": "Glossário",
    "4": "Visão geral do painel",
}


def azure_anchor(title: str) -> str:
    """Ancora que a Wiki de codigo do Azure DevOps gera: minuscula, espaco -> '-', pontuacao e acento mantidos."""
    return re.sub(r"\s+", "-", title.strip().lower())


def markdown_anchor(title: str) -> str:
    """Ancora estilo GitHub: minuscula, sem pontuacao (letras acentuadas ficam), espaco -> '-'."""
    return re.sub(r"[^\w\- ]", "", title.strip().lower()).replace(" ", "-")


def anchor_for(title: str, profile: str) -> str:
    return azure_anchor(title) if profile == "azure-devops-wiki" else markdown_anchor(title)


def wiki_page_url(path: Path, wiki_root: Path) -> str:
    """Caminho da pagina na Wiki para usar em link (`/Pasta/Pagina`); cada segmento codificado."""
    rel = Path(path).resolve().relative_to(Path(wiki_root).resolve()).as_posix()
    rel = rel[:-3] if rel.endswith(".md") else rel
    return "/" + "/".join(quote(seg, safe="") for seg in rel.split("/"))


# ---------------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------------

class ValidationResult:
    LABELS = {
        "SINTÁTICA": "Camada 1 — Sintática",
        "ESTRUTURAL": "Camada 2 — Estrutural (vs. relatório)",
        "CONTEÚDO": "Camada 3 — Conteúdo e Glossário",
    }

    def __init__(self):
        self.layers: dict[str, list] = {k: [] for k in self.LABELS}

    def _add(self, layer, kind, category, message):
        self.layers[layer].append((kind, category, message))

    def error(self, layer, category, message):
        self._add(layer, "error", category, message)

    def warning(self, layer, category, message):
        self._add(layer, "warning", category, message)

    def ok(self, layer, category, message):
        self._add(layer, "ok", category, message)

    def count(self, kind: str) -> int:
        return sum(1 for items in self.layers.values() for k, _, _ in items if k == kind)

    def messages(self, kind: str) -> list[str]:
        return [m for items in self.layers.values() for k, _, m in items if k == kind]

    def print_report(self) -> bool:
        print("\n" + "=" * 60 + "\nRELATÓRIO DE VALIDAÇÃO\n" + "=" * 60)
        for key, label in self.LABELS.items():
            items = self.layers[key]
            if not items:
                continue
            kinds = {k for k, _, _ in items}
            print(f"\n{'❌' if 'error' in kinds else '⚠️ ' if 'warning' in kinds else '✅'} {label}\n" + "-" * 55)
            for kind, icon in (("error", "❌"), ("warning", "⚠️ "), ("ok", "✅")):
                for k, cat, msg in items:
                    if k == kind:
                        print(f"  {icon} [{cat}] {msg}")
        print(f"\n{'=' * 60}")
        print(f"Resumo: {self.count('error')} erro(s), {self.count('warning')} aviso(s), "
              f"{self.count('ok')} verificação(ões) OK")
        return self.count("error") == 0


# ---------------------------------------------------------------------------
# Resumo do relatorio para a camada 2 (tudo vem de pbip_model)
# ---------------------------------------------------------------------------

def summarize_report(report: pm.Report) -> dict:
    """Visao do relatorio que a camada 2 compara com o documento."""
    pages_ordered = [{"name": p.display_name, "hidden": p.hidden, "is_tooltip": p.is_tooltip, "folder": p.folder}
                     for p in report.pages]
    slicers: dict[str, list] = {}
    titles: dict[str, set] = {}
    chart_titles: dict[str, set] = {}
    order: dict[str, list] = {}
    for page in report.pages:
        name = page.display_name
        visuals = report.visuals_of(page.folder)
        section_of: dict[str, str] = {}
        for v in visuals:
            if v.visual_type == "textbox" and v.parent_group:
                text = pm.visual_title(v) or pm.textbox_text(v)
                if text:
                    section_of[v.parent_group] = text.lower()
        for v in visuals:
            title = pm.visual_title(v)
            if title and v.visual_type not in DECORATIVE:
                titles.setdefault(name, set()).add(title)
            cls, _ = pm.classify_visual(v)
            if cls == "Filtro":
                cols = pm.query_fields(v)[1]
                # slicer sem titulo, ou com "titulo" igual ao tipo, e embutido: nao e filtro de pagina
                if title and title.lower() not in ("slicer", "advancedslicervisual"):
                    slicers.setdefault(name, []).append(
                        {"header": title, "field": cols[0] if cols else "", "sync_group": pm.sync_group(v)})
            elif cls in ("Indicador", "Tabela", "Gráfico") and title:
                chart_titles.setdefault(name, set()).add(title)
        ordered = pm.reading_order([v for v in visuals if v.visual_type not in SKIP_ORDER and pm.visual_title(v)])
        order[name] = [{"title": pm.visual_title(v), "section": section_of.get(v.parent_group) or None}
                       for v in ordered]
    return {"pages_ordered": pages_ordered, "slicers_by_page": slicers, "titles_by_page": titles,
            "chart_titles_by_page": chart_titles, "visual_order_by_page": order}


# ---------------------------------------------------------------------------
# Camada 1 -- sintatica
# ---------------------------------------------------------------------------

def validate_sintatica(content: str, result: ValidationResult, page_url: str | None = None,
                       profile: str = "markdown"):
    L = "SINTÁTICA"
    sections = RE_SECTION_NUM.findall(content)
    names = {num: name for num, name in sections}

    for num, expected in REQUIRED_SECTIONS.items():
        if num in names:
            result.ok(L, "ESTRUTURA", f"Seção {num} presente: {names[num]}")
        else:
            result.error(L, "ESTRUTURA", f"Seção {num} ({expected}) ausente")

    pages = [s for s in sections if int(s[0]) >= 5 and "Página:" in s[1]]
    if pages:
        result.ok(L, "ESTRUTURA", f"{len(pages)} página(s) documentada(s)")
    else:
        result.error(L, "ESTRUTURA", "Nenhuma seção de página encontrada (seção 5+)")

    positions = [m.start() for m in RE_SECTION_NUM.finditer(content)]
    missing = sum(1 for i in range(1, len(positions))
                  if not RE_SEPARATOR.search(content[positions[i - 1]:positions[i]]))
    if missing:
        result.warning(L, "ESTRUTURA", f"{missing} seção(ões) sem separador --- antes")
    else:
        result.ok(L, "ESTRUTURA", "Todos os separadores --- presentes")

    summary = re.search(r"## Sumário\n(.*?)(?=\n## \d)", content, re.DOTALL)
    if summary:
        links = RE_SUMARIO_LINK.findall(summary.group(1))
        linked = {text.strip("* ") for text, _ in links}
        anchors: set[str] = set()
        unconfirmed: list[str] = []
        for m in RE_HEADING.finditer(content):
            title = m.group(2).strip()
            anchors.add(anchor_for(title, profile))
            if profile == "azure-devops-wiki" and title in linked and RE_ANCHOR_UNCONFIRMED.search(title):
                unconfirmed.append(title)
        absolute = wrong_form = wrong_page = orphans = 0
        for _text, target in links:
            if re.match(r"https?://", target):
                absolute += 1
                continue
            path, sep, anchor = target.partition("#")
            if not sep:
                wrong_form += 1
                continue
            if profile == "azure-devops-wiki":
                if not path.startswith("/"):
                    wrong_form += 1
                    continue
                if page_url is not None and unquote(path) != unquote(page_url):
                    wrong_page += 1
            if unquote(anchor) not in anchors:
                orphans += 1
        expected = (f"{page_url or '/<Pasta>/<Página>'}#<âncora>" if profile == "azure-devops-wiki" else "#<âncora>")
        if absolute:
            result.warning(L, "SUMÁRIO", f"{absolute} link(s) do sumário com URL absoluta — usar {expected}")
        if wrong_form:
            result.warning(L, "SUMÁRIO", f"{wrong_form} link(s) do sumário sem a forma esperada — usar {expected}")
        if wrong_page:
            result.warning(L, "SUMÁRIO", f"{wrong_page} link(s) do sumário apontando para outra página — usar {expected}")
        if not links:
            result.warning(L, "SUMÁRIO", "Sumário sem nenhum link — nada foi verificado")
        elif orphans:
            result.warning(L, "SUMÁRIO", f"{orphans} link(s) no sumário sem heading correspondente")
        elif not (absolute or wrong_form or wrong_page):
            result.ok(L, "SUMÁRIO", "Sumário consistente com headings do documento")
        for title in unconfirmed:
            result.warning(L, "SUMÁRIO", f"Heading com caractere sem regra de âncora confirmada na Wiki: {title}")
    else:
        result.error(L, "SUMÁRIO", "Seção Sumário não encontrada")

    first = re.search(r"^## 1\.", content, re.MULTILINE)
    fifth = re.search(r"^## 5\.", content, re.MULTILINE)
    if first:
        block = content[first.start():fifth.start() if fifth else len(content)]
        if RE_TABLE_MD.search(block):
            result.error(L, "FORMATO", "Seções 1–4 contêm tabelas Markdown (devem usar bullets)")
        else:
            result.ok(L, "FORMATO", "Seções 1–4 sem tabelas Markdown")

    fields = RE_MEASURE_FIELD.findall(content)
    bad = sum(1 for f in fields if f.strip() and "`" not in f)
    if bad:
        result.error(L, "FORMATO", f"{bad} campo(s) 'Medida:' sem backticks")
    elif fields:
        result.ok(L, "FORMATO", f"{len(fields)} campo(s) 'Medida:' com backticks corretos")


# ---------------------------------------------------------------------------
# Camada 2 -- estrutural
# ---------------------------------------------------------------------------

def _page_section(content: str, page_name: str) -> str | None:
    start = re.search(rf"^##\s+\d+\.\s+Página:\s+{re.escape(page_name)}\s*$", content, re.MULTILINE)
    if not start:
        return None
    nxt = re.search(r"^##\s+\d+\.", content[start.start() + 1:], re.MULTILINE)
    return content[start.start():start.start() + 1 + nxt.start()] if nxt else content[start.start():]


def _normalize(s: str) -> str:
    return re.sub(r"\s*\*?\(.*\)\*?\s*$", "", s).strip().lower()


def _words_match(a: str, b: str) -> bool:
    wa = set(_normalize(a).split())
    return len(wa & set(_normalize(b).split())) >= max(1, len(wa) // 2)


def validate_estrutural(content: str, ctx: dict, result: ValidationResult):
    L = "ESTRUTURAL"
    ctx_pages = ctx["pages_ordered"]
    ctx_names = [p["name"] for p in ctx_pages]
    doc_names = RE_PAGINA_HEADING.findall(content)

    extra = [n for n in doc_names if n not in ctx_names]
    absent = [n for n in ctx_names if n not in doc_names]
    for n in extra:
        result.error(L, "PÁGINAS", f"Página '{n}' documentada não existe no Power BI (verifique displayName)")
    for n in absent:
        result.error(L, "PÁGINAS", f"Página '{n}' existe no Power BI mas não está documentada")
    if not extra and not absent:
        result.ok(L, "PÁGINAS", f"{len(ctx_names)} página(s) — todas presentes e com nomes corretos")

    common_ctx = [n for n in ctx_names if n in doc_names]
    common_doc = [n for n in doc_names if n in ctx_names]
    if common_ctx and common_ctx != common_doc:
        result.error(L, "ORDEM PÁGINAS",
                     f"Ordem das páginas diverge. Power BI: {common_ctx}. Documento: {common_doc}")
    elif common_ctx:
        result.ok(L, "ORDEM PÁGINAS", "Ordem das páginas no documento bate com o Power BI")

    hidden = [p for p in ctx_pages if p["hidden"]]
    hidden_err = 0
    for p in hidden:
        section = _page_section(content, p["name"])
        if section is not None and not RE_HIDDEN_NOTE.search(section):
            hidden_err += 1
            result.error(L, "VISIBILIDADE", f"Página '{p['name']}' é oculta (HiddenInViewMode) mas falta nota 🔒")
    for p in ctx_pages:
        section = _page_section(content, p["name"])
        if not p["hidden"] and section is not None and RE_HIDDEN_NOTE.search(section):
            result.warning(L, "VISIBILIDADE", f"Página '{p['name']}' é visível mas tem nota 🔒 (deveria ser removida)")
    if hidden and hidden_err == 0:
        result.ok(L, "VISIBILIDADE", f"{len(hidden)} página(s) oculta(s) — todas com nota 🔒 correta")
    elif not hidden:
        result.ok(L, "VISIBILIDADE", "Nenhuma página oculta — sem notas 🔒 necessárias")

    tooltips = [p for p in ctx_pages if p["is_tooltip"]]
    tip_err = 0
    for p in tooltips:
        section = _page_section(content, p["name"])
        if section is None:
            continue
        which = [w for w in ("Filtros", "Indicadores") if re.search(rf"###\s+\d+\.\d+\s+{w}", section)]
        if which:
            tip_err += 1
            result.error(L, "TOOLTIP", f"Página de tooltip '{p['name']}' não deve ter seção de {'/'.join(which)}")
    if tooltips and tip_err == 0:
        result.ok(L, "TOOLTIP", f"{len(tooltips)} página(s) de tooltip — estrutura correta (sem Filtros/Indicadores)")
    elif not tooltips:
        result.ok(L, "TOOLTIP", "Nenhuma página de tooltip")

    _validate_filters(content, ctx, result)
    _validate_titles(content, ctx, result)
    _validate_missing_visuals(content, ctx, result)
    _validate_order(content, ctx, result)


def _validate_filters(content: str, ctx: dict, result: ValidationResult):
    L = "ESTRUTURAL"
    slicers_by_page = ctx["slicers_by_page"]
    if not slicers_by_page:
        result.ok(L, "FILTROS", "Sem slicers no relatório para comparar")
        return
    errors = warnings = oks = 0
    for page_name, slicers in slicers_by_page.items():
        section = _page_section(content, page_name)
        if section is None:
            continue
        doc_fields = {f"{e}[{p}]" for e, p in RE_FIELD_BRACKET.findall(section)}
        for s in slicers:
            field, header = s["field"], s["header"]
            if not field:
                continue
            if field in doc_fields:
                oks += 1
            elif any(field.split("[")[0] in f for f in doc_fields):
                warnings += 1
                result.warning(L, "FILTROS", f"[{page_name}] Slicer '{header}' — campo esperado `{field}` não encontrado exato (verificar formato)")
            else:
                errors += 1
                result.error(L, "FILTROS", f"[{page_name}] Slicer '{header}' (`{field}`) não documentado ou com campo incorreto")
    total = sum(len(s) for s in slicers_by_page.values())
    if errors == 0 and warnings == 0 and oks > 0:
        result.ok(L, "FILTROS", f"{oks}/{total} slicer(s) verificados — campos corretos")
    elif oks > 0:
        result.ok(L, "FILTROS", f"{oks} slicer(s) com campos corretos (ver erros/avisos acima)")

    # Sincronizacao: so e real se mais de uma pagina compartilha o mesmo grupo.
    pages_by_group: dict[str, set] = {}
    for page_name, slicers in slicers_by_page.items():
        for s in slicers:
            if s["sync_group"]:
                pages_by_group.setdefault(s["sync_group"], set()).add(page_name)
    sync_err = sync_ok = 0
    for page_name, slicers in slicers_by_page.items():
        section = _page_section(content, page_name)
        if section is None:
            continue
        doc_sync: dict[str, bool] = {}
        for line in section.splitlines():
            if not line.startswith("|"):
                continue
            cells = [c.strip() for c in line.split("|") if c.strip()]
            if len(cells) < 3:
                continue
            is_yes = "✅" in cells[2] or "Sim" in cells[2]
            is_no = "❌" in cells[2] or "Não" in cells[2]
            if not (is_yes or is_no):
                continue
            for e, p in RE_FIELD_BRACKET.findall(cells[1]):
                doc_sync[f"{e}[{p}]"] = is_yes
        for s in slicers:
            field, header, group = s["field"], s["header"], s["sync_group"]
            if field not in doc_sync:
                continue
            real = bool(group) and len(pages_by_group.get(group, ())) > 1
            if real == doc_sync[field]:
                sync_ok += 1
            elif real:
                sync_err += 1
                result.error(L, "SINCRONIZAÇÃO", f"[{page_name}] Filtro '{header}' (`{field}`) está sincronizado no painel mas documentado como ❌ Não")
            else:
                sync_err += 1
                why = f"está sozinho no syncGroup '{group}'" if group else "não tem syncGroup no painel"
                result.error(L, "SINCRONIZAÇÃO", f"[{page_name}] Filtro '{header}' (`{field}`) documentado como ✅ Sim mas {why}")
    if sync_err == 0 and sync_ok > 0:
        result.ok(L, "SINCRONIZAÇÃO", f"{sync_ok} filtro(s) verificados — sincronização correta")
    elif sync_ok or sync_err:
        result.ok(L, "SINCRONIZAÇÃO", f"{sync_ok} filtro(s) OK (ver erros acima)")


def _validate_titles(content: str, ctx: dict, result: ValidationResult):
    L = "ESTRUTURAL"
    checked = ok = bad = 0
    for page in ctx["pages_ordered"]:
        real = ctx["titles_by_page"].get(page["name"], set())
        section = _page_section(content, page["name"])
        if not real or section is None:
            continue
        doc = set(RE_DOC_VISUAL_NAME.findall(section)) - FIELD_NAMES
        if not doc:
            continue
        checked += 1
        real_norm = {_normalize(t) for t in real}
        wrong = []
        for name in sorted(doc):
            if _normalize(name) in real_norm or any(_words_match(name, t) for t in real):
                ok += 1
            else:
                bad += 1
                wrong.append(name)
        if wrong:
            result.warning(L, "TÍTULOS VISUAIS",
                           f"[{page['name']}] Nome(s) documentado(s) sem correspondência nos títulos reais: "
                           + ", ".join(f"'{n}'" for n in wrong[:5]) + (" e outros" if len(wrong) > 5 else "")
                           + f"  ← títulos reais: {sorted(real)[:5]}")
    if checked and bad == 0:
        result.ok(L, "TÍTULOS VISUAIS", f"{ok} nome(s) de visuais documentados — todos com correspondência no Power BI")
    elif checked:
        result.ok(L, "TÍTULOS VISUAIS", f"{ok} nome(s) com correspondência (ver avisos acima)")
    else:
        result.ok(L, "TÍTULOS VISUAIS", "Títulos de visuais não verificáveis neste documento")


def _validate_missing_visuals(content: str, ctx: dict, result: ValidationResult):
    """Visual com titulo no painel (indicador, tabela, grafico) que nao aparece no documento."""
    L = "ESTRUTURAL"
    missing_total = 0
    for page in ctx["pages_ordered"]:
        if page["is_tooltip"]:
            continue
        titles = ctx["chart_titles_by_page"].get(page["name"], set())
        section = _page_section(content, page["name"])
        if not titles or section is None:
            continue
        doc = set(RE_DOC_VISUAL_NAME.findall(section)) - FIELD_NAMES
        doc_norm = {_normalize(n) for n in doc}
        for title in sorted(titles):
            if _normalize(title) in doc_norm or any(_words_match(title, n) for n in doc):
                continue
            missing_total += 1
            result.error(L, "VISUAIS AUSENTES", f"[{page['name']}] Visual '{title}' existe no painel mas não está documentado")
    if missing_total == 0:
        result.ok(L, "VISUAIS AUSENTES", "Todo visual com título do painel aparece no documento")


def _validate_order(content: str, ctx: dict, result: ValidationResult):
    L = "ESTRUTURAL"

    def norm_order(s: str) -> str:
        return re.sub(r"\s*\*?\(.*?\)\*?\s*$", "", s).strip().lower()

    def norm_qualified(s: str) -> str:
        base = re.sub(r"\s*\(.*?\)\s*$", "", s).strip().lower()
        m = re.search(r"seção\s+([^\)—*\n,]+)", s, re.IGNORECASE)
        return f"{m.group(1).strip().lower()} > {base}" if m else base

    ok = errors = skipped = 0
    for page in ctx["pages_ordered"]:
        name = page["name"]
        real = ctx["visual_order_by_page"].get(name)
        section = _page_section(content, name)
        if not real or section is None:
            continue
        raw = [n for n in RE_DOC_VISUAL_NAME.findall(section) if n not in FIELD_NAMES]
        if not raw:
            continue
        real_n = [norm_order(t["title"]) for t in real]
        doc_n = [norm_order(n) for n in raw]
        common = set(real_n) & set(doc_n)
        if not common:
            continue
        real_c = [t for t in real_n if t in common]
        if len(real_c) != len(set(real_c)):   # titulos repetidos: desambiguar pela secao
            doc_q = [norm_qualified(n) for n in raw]
            real_q = [f"{t['section']} > {norm_order(t['title'])}" if t.get("section") else norm_order(t["title"])
                      for t in real]
            common_q = set(real_q) & set(doc_q)
            real_cq = [t for t in real_q if t in common_q]
            if not common_q or len(real_cq) != len(set(real_cq)):
                skipped += 1
                continue
            doc_cq = [t for t in doc_q if t in common_q]
            if real_cq == doc_cq:
                ok += 1
            else:
                errors += 1
                _warn_order(result, name, doc_cq, real_cq, doc_q, raw)
            continue
        doc_c = [t for t in doc_n if t in common]
        if real_c == doc_c:
            ok += 1
        else:
            errors += 1
            _warn_order(result, name, doc_c, real_c, doc_n, raw)
    if ok + errors:
        result.ok(L, "ORDEM VISUAIS",
                  f"{ok} página(s) com ordem de visuais correta" if errors == 0
                  else f"{ok} página(s) OK, {errors} com divergência (ver avisos acima)")
    elif skipped:
        result.ok(L, "ORDEM VISUAIS", f"Verificação ignorada — títulos duplicados em {skipped} página(s)")
    else:
        result.ok(L, "ORDEM VISUAIS", "Nenhum visual com título para verificar ordem")


def _warn_order(result, page_name, doc_common, real_common, doc_all, raw):
    pos = {t: i for i, t in enumerate(real_common)}
    for i in range(len(doc_common) - 1):
        a, b = doc_common[i], doc_common[i + 1]
        if pos.get(a, -1) > pos.get(b, -1):
            a_o = raw[doc_all.index(a)] if a in doc_all else a
            b_o = raw[doc_all.index(b)] if b in doc_all else b
            result.warning("ESTRUTURAL", "ORDEM VISUAIS",
                           f"[{page_name}] '{a_o}' documentado antes de '{b_o}', mas no painel '{b_o}' aparece primeiro")
            return


# ---------------------------------------------------------------------------
# Camada 3 -- conteudo e glossario
# ---------------------------------------------------------------------------

def parse_glossary_terms(glossary_text: str) -> list[str]:
    """Termos canonicos: primeira coluna de cada tabela Markdown, sem cabecalho nem separador."""
    terms: list[str] = []
    lines = glossary_text.splitlines()
    for i, line in enumerate(lines):
        if not line.strip().startswith("|"):
            continue
        cell = [c.strip() for c in line.strip().strip("|").split("|")][0]
        if not cell or re.fullmatch(r"[:\- ]+", cell):
            continue
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if re.fullmatch(r"\|[\s:|-]+\|?", nxt):   # linha logo acima do separador e o cabecalho
            continue
        terms.append(cell.strip("*` "))
    return terms


def validate_conteudo(content: str, result: ValidationResult, glossary: Path | None = None):
    L = "CONTEÚDO"
    rules = RE_REGRA_FIELD.findall(content)
    if rules:
        result.ok(L, "REGRA", f"{len(rules)} campo(s) `Regra` encontrado(s) no documento")
    else:
        result.warning(L, "REGRA", "Nenhum campo `Regra` encontrado — verifique se o template foi aplicado")
    todo = len(re.findall(r"\[TODO\]", content))
    if todo:
        result.warning(L, "PENDÊNCIAS", f"{todo} marca(s) [TODO] ainda no documento (campos humanos a preencher)")
    if "⚠️" in content and "fora do estilo da casa" in content:
        result.ok(L, "AVISO", "Aviso de relatório fora do estilo da casa presente (⚠️)")

    if glossary is None:
        result.ok(L, "GLOSSÁRIO", "Nenhum glossário informado (--glossary) — verificação ignorada")
        return
    if not Path(glossary).is_file():
        result.warning(L, "GLOSSÁRIO", f"Glossário '{Path(glossary).name}' não encontrado")
        return
    canonical = parse_glossary_terms(Path(glossary).read_text(encoding="utf-8-sig"))
    if not canonical:
        result.warning(L, "GLOSSÁRIO", "Glossário sem nenhuma tabela de termos — nada foi verificado")
        return
    sec3 = re.search(r"## 3\. Glossário\n(.*?)(?=\n---|\n## 4)", content, re.DOTALL)
    if not sec3:
        result.warning(L, "GLOSSÁRIO", "Seção 3 (Glossário) não encontrada para verificação")
        return
    defined = [t.strip() for t in re.findall(r"^-\s+\*\*([^*]+)\*\*", sec3.group(1), re.MULTILINE)]
    if not defined:
        result.warning(L, "GLOSSÁRIO", "Seção 3 (Glossário) presente mas sem termos definidos")
        return
    result.ok(L, "GLOSSÁRIO", f"Glossário local com {len(defined)} termo(s) definido(s)")
    outside = content.replace(sec3.group(1), "")
    defined_cf = {d.casefold() for d in defined}
    missing = [t for t in canonical
               if t.casefold() not in defined_cf
               and re.search(rf"(?<!\w){re.escape(t)}(?!\w)", outside, re.IGNORECASE)]
    if missing:
        result.warning(L, "GLOSSÁRIO",
                       "Termo(s) canônico(s) usados no doc mas não definidos no glossário local: "
                       + ", ".join(missing[:3]) + (" e outros" if len(missing) > 3 else ""))


# ---------------------------------------------------------------------------
# Orquestracao
# ---------------------------------------------------------------------------

def validate_doc(doc: Path, pbip: Path | None = None, glossary: Path | None = None,
                 layers: set[int] | None = None, profile: str = "markdown",
                 wiki_root: Path | None = None) -> ValidationResult:
    layers = layers or {1, 2, 3}
    result = ValidationResult()
    content = Path(doc).read_text(encoding="utf-8-sig")
    if 1 in layers:
        page_url = wiki_page_url(doc, wiki_root) if (wiki_root and profile == "azure-devops-wiki") else None
        validate_sintatica(content, result, page_url, profile)
    if 2 in layers:
        if pbip is None:
            result.warning("ESTRUTURAL", "RELATÓRIO", "--pbip não informado — validação estrutural ignorada")
        else:
            try:
                report = pm.load_report(pm.find_report_dir(pbip))
            except (FileNotFoundError, ValueError) as e:
                result.error("ESTRUTURAL", "RELATÓRIO", f"não consegui ler o relatório: {e}")
            else:
                validate_estrutural(content, summarize_report(report), result)
    if 3 in layers:
        validate_conteudo(content, result, glossary)
    return result


def promote_documented(doc: Path, catalog_path: Path, docs_root: Path, profile: str) -> list[str]:
    """Validacao completa sem erro: marca o principal e as variantes do documento como `documentado`."""
    cat = cat_mod.load_catalog(catalog_path)
    entry = cat_mod.document_for_path(cat, doc, docs_root, profile)
    if entry is None:
        print("catálogo: o documento não está listado em documents — status não alterado")
        return []
    ids = {r.id for r in cat.reports.values() if r.document == entry.key and r.status == "documentar"}
    changed = cat_mod.set_status(ids, "documentado", catalog_path)
    for rid in changed:
        print(f"catálogo: {rid} -> documentado")
    return changed


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="validate_doc.py", description=__doc__.split("\n\n")[0])
    ap.add_argument("doc", help="documento .md a validar")
    ap.add_argument("--pbip", help=".pbip, pasta do projeto ou pasta .Report (camada 2)")
    ap.add_argument("--glossary", help="glossário do trabalho (tabela Markdown; camada 3)")
    ap.add_argument("--catalog", help="catalog.yml: a validação completa sem erro promove a `documentado`")
    ap.add_argument("--layer", help="camadas a rodar, ex.: 2 ou 1,3 (padrão: todas)")
    ap.add_argument("--profile", choices=cat_mod.PROFILES, default="markdown")
    ap.add_argument("--docs-root", help="pasta dos documentos (padrão: a pasta do catálogo)")
    ap.add_argument("--wiki-root", help="raiz da wiki, para conferir o caminho nos links do sumário (azure-devops-wiki)")
    args = ap.parse_args(argv)

    layers = None
    if args.layer:
        try:
            layers = {int(n) for n in args.layer.split(",")}
        except ValueError:
            print("Erro: --layer espera números separados por vírgula (ex.: --layer 1,2)")
            return 1
        if layers - {1, 2, 3}:
            print(f"Erro: camada(s) inválida(s): {sorted(layers - {1, 2, 3})}. Use 1, 2 ou 3.")
            return 1
    doc = Path(args.doc)
    if not doc.is_file():
        print(f"Erro: arquivo '{doc}' não encontrado")
        return 1
    if layers:
        names = {1: "Sintática", 2: "Estrutural", 3: "Conteúdo"}
        print(f"Executando camada(s) {','.join(map(str, sorted(layers)))}: {' + '.join(names[n] for n in sorted(layers))}")
    print(f"\n{'=' * 60}\nValidando: {doc}")
    result = validate_doc(doc, Path(args.pbip) if args.pbip else None,
                          Path(args.glossary) if args.glossary else None, layers, args.profile,
                          Path(args.wiki_root) if args.wiki_root else None)
    ok = result.print_report()
    if ok and layers is None and args.catalog:
        catalog_path = Path(args.catalog)
        promote_documented(doc, catalog_path, Path(args.docs_root) if args.docs_root else catalog_path.resolve().parent,
                           args.profile)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
