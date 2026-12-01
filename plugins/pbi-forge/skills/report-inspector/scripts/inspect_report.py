#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Inspeciona o layout de um relatorio Power BI no formato PBIP/PBIR (pasta *.Report),
lendo os arquivos crus (pages.json, page.json, visual.json, report.json).

Uso:
  python inspect_report.py <caminho-.Report> [--page <id|nome>] [--find "<texto>"] [--checks]

Sem --page/--find/--checks: lista as paginas.
Com --page: imprime a arvore de visuais/grupos da pagina (posicao ABSOLUTA, tamanho,
            tipo, titulo, campos). Aceita id da pagina ou parte do displayName.
Com --find: procura visuais cujo titulo contem o texto, em todas as paginas.
Com --checks: roda verificacoes simples (visual fora da pagina, grupo sem filhos).

Apenas biblioteca padrao. Saida em UTF-8. Ver convencoes em
conventions/pbip-conventions.md do plugin pbi-forge
"""
import argparse
import glob
import json
import os
import sys

# Garante saida UTF-8 mesmo em console Windows.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def find_report_root(arg):
    """Aceita a pasta *.Report ou uma pasta que a contenha."""
    arg = os.path.abspath(arg)
    if os.path.isdir(os.path.join(arg, "definition", "pages")):
        return arg
    hits = glob.glob(os.path.join(arg, "*.Report"))
    for h in hits:
        if os.path.isdir(os.path.join(h, "definition", "pages")):
            return h
    raise SystemExit(f"Nao encontrei 'definition/pages' em: {arg}")


def pages_dir(root):
    return os.path.join(root, "definition", "pages")


def get_text(node, *path, default=""):
    cur = node
    for k in path:
        if not isinstance(cur, dict) or k not in cur:
            return default
        cur = cur[k]
    return cur


def title_of(visual):
    try:
        t = visual["visual"]["visualContainerObjects"]["title"][0]["properties"]["text"]["expr"]["Literal"]["Value"]
        return t.strip("'")
    except Exception:
        return ""


def bg_itemname(page):
    try:
        bg = page["objects"]["background"][0]["properties"]["image"]["image"]
        return bg["url"]["expr"]["ResourcePackageItem"]["ItemName"]
    except Exception:
        return None


def field_label(field):
    """Resumo curto de um campo: dim[col], measure[m] ou Agg(t[c])."""
    try:
        if "Column" in field:
            c = field["Column"]
            return "%s[%s]" % (c["Expression"]["SourceRef"]["Entity"], c["Property"])
        if "Measure" in field:
            m = field["Measure"]
            return "%s[%s]" % (m["Expression"]["SourceRef"]["Entity"], m["Property"])
        if "Aggregation" in field:
            a = field["Aggregation"]
            col = a["Expression"]["Column"]
            return "Agg%s(%s[%s])" % (
                a.get("Function", "?"),
                col["Expression"]["SourceRef"]["Entity"],
                col["Property"],
            )
    except Exception:
        pass
    return "?"


def fields_of(visual):
    """Lista (well, label, displayName) das projecoes da query."""
    out = []
    qs = get_text(visual, "visual", "query", "queryState", default={})
    if not isinstance(qs, dict):
        return out
    for well, val in qs.items():
        for p in val.get("projections", []):
            out.append((well, field_label(p.get("field", {})), p.get("displayName", "")))
    return out


def load_visuals(page_path):
    nodes = {}
    for f in glob.glob(os.path.join(page_path, "visuals", "*", "visual.json")):
        try:
            j = load_json(f)
        except Exception as e:
            print("  [erro lendo %s: %s]" % (f, e))
            continue
        nodes[j.get("name", os.path.basename(os.path.dirname(f)))] = j
    return nodes


def abs_pos(name, nodes):
    """Posicao absoluta somando offsets dos grupos pais."""
    j = nodes.get(name, {})
    p = j.get("position", {})
    x, y = p.get("x", 0), p.get("y", 0)
    parent = j.get("parentGroupName")
    seen = set()
    while parent and parent in nodes and parent not in seen:
        seen.add(parent)
        pp = nodes[parent].get("position", {})
        x += pp.get("x", 0)
        y += pp.get("y", 0)
        parent = nodes[parent].get("parentGroupName")
    return x, y


def kind_of(visual):
    if "visualGroup" in visual:
        return "GRUPO[%s]" % visual["visualGroup"].get("displayName", "")
    return visual.get("visual", {}).get("visualType", "?")


def list_pages(root):
    pdir = pages_dir(root)
    meta = load_json(os.path.join(pdir, "pages.json"))
    order = meta.get("pageOrder", [])
    active = meta.get("activePageName")
    print("Pagina ativa: %s\n" % active)
    print("%-22s %-16s %-11s %-13s %s" % ("id", "displayName", "tamanho", "displayOption", "fundo"))
    print("-" * 100)
    for pid in order:
        pj = load_json(os.path.join(pdir, pid, "page.json"))
        print("%-22s %-16s %-11s %-13s %s" % (
            pid,
            pj.get("displayName", ""),
            "%sx%s" % (pj.get("width"), pj.get("height")),
            pj.get("displayOption", ""),
            bg_itemname(pj) or "(sem fundo)",
        ))


def resolve_page(root, ref):
    pdir = pages_dir(root)
    if os.path.isdir(os.path.join(pdir, ref)):
        return ref
    for pid in load_json(os.path.join(pdir, "pages.json")).get("pageOrder", []):
        pj = load_json(os.path.join(pdir, pid, "page.json"))
        if ref.lower() in (pj.get("displayName", "").lower()):
            return pid
    raise SystemExit("Pagina nao encontrada: %s" % ref)


def print_tree(root, ref):
    pid = resolve_page(root, ref)
    pdir = pages_dir(root)
    pj = load_json(os.path.join(pdir, pid, "page.json"))
    print("Pagina: %s (%s)  %sx%s\n" % (pj.get("displayName"), pid, pj.get("width"), pj.get("height")))
    nodes = load_visuals(os.path.join(pdir, pid))
    children = {}
    for n in nodes.values():
        children.setdefault(n.get("parentGroupName"), []).append(n)

    def walk(parent, depth):
        items = sorted(children.get(parent, []), key=lambda n: (n.get("position", {}).get("y", 0),
                                                                n.get("position", {}).get("x", 0)))
        for n in items:
            name = n.get("name")
            p = n.get("position", {})
            ax, ay = abs_pos(name, nodes)
            ttl = title_of(n)
            line = "%s%-26s abs(%d,%d) %dx%d z%s %s" % (
                "  " * depth, kind_of(n), round(ax), round(ay),
                round(p.get("width", 0)), round(p.get("height", 0)),
                p.get("z", 0), ("'%s'" % ttl if ttl else ""),
            )
            print(line)
            for well, lbl, disp in fields_of(n):
                print("%s    - %s: %s%s" % ("  " * depth, well, lbl, ("  ->'%s'" % disp if disp else "")))
            walk(name, depth + 1)

    walk(None, 0)
    print("\nTotal de visuais/grupos: %d" % len(nodes))


def find_title(root, text):
    pdir = pages_dir(root)
    text = text.lower()
    found = 0
    for pid in load_json(os.path.join(pdir, "pages.json")).get("pageOrder", []):
        pj = load_json(os.path.join(pdir, pid, "page.json"))
        nodes = load_visuals(os.path.join(pdir, pid))
        for name, n in nodes.items():
            ttl = title_of(n)
            if ttl and text in ttl.lower():
                ax, ay = abs_pos(name, nodes)
                print("[%s] %s | %s | abs(%d,%d) | '%s'" % (
                    pj.get("displayName"), name, kind_of(n), round(ax), round(ay), ttl))
                found += 1
    if not found:
        print("Nenhum visual com titulo contendo '%s'." % text)


def checks(root):
    pdir = pages_dir(root)
    problems = 0
    for pid in load_json(os.path.join(pdir, "pages.json")).get("pageOrder", []):
        pj = load_json(os.path.join(pdir, pid, "page.json"))
        W, H = pj.get("width", 0), pj.get("height", 0)
        nodes = load_visuals(os.path.join(pdir, pid))
        used_as_parent = {n.get("parentGroupName") for n in nodes.values()}
        for name, n in nodes.items():
            p = n.get("position", {})
            ax, ay = abs_pos(name, nodes)
            w, h = p.get("width", 0), p.get("height", 0)
            if ax < -1 or ay < -1 or ax + w > W + 1 or ay + h > H + 1:
                print("[%s] fora da pagina: %s %s abs(%d,%d) %dx%d (pagina %sx%s)" % (
                    pj.get("displayName"), kind_of(n), name, round(ax), round(ay), round(w), round(h), W, H))
                problems += 1
            if "visualGroup" in n and name not in used_as_parent:
                print("[%s] grupo sem filhos: %s %s" % (pj.get("displayName"), kind_of(n), name))
                problems += 1
    print("\n%d problema(s) encontrado(s)." % problems if problems else "Nenhum problema simples encontrado.")


def main():
    ap = argparse.ArgumentParser(description="Inspeciona o layout de um relatorio PBIP/PBIR.")
    ap.add_argument("report", help="caminho da pasta *.Report (ou que a contenha)")
    ap.add_argument("--page", help="id ou parte do nome de uma pagina: imprime a arvore")
    ap.add_argument("--find", help="procura visuais cujo titulo contem o texto")
    ap.add_argument("--checks", action="store_true", help="verificacoes simples de layout")
    args = ap.parse_args()
    root = find_report_root(args.report)
    if args.find:
        find_title(root, args.find)
    elif args.checks:
        checks(root)
    elif args.page:
        print_tree(root, args.page)
    else:
        list_pages(root)


if __name__ == "__main__":
    main()
