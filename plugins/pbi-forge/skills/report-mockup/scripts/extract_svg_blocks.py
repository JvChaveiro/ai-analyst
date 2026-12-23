#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Le um SVG de fundo de pagina e devolve os "blocos" (retangulos brancos, o fundo branco de
cada visual) prontos para usar como posicao/tamanho de visuais no PBIP.

Uso:
  python extract_svg_blocks.py <caminho-do-.svg> [--json]

Saida:
  - o tamanho da pagina (viewBox) = width/height que a page.json deve ter;
  - a lista de blocos (x, y, largura, altura), ordenados de cima para baixo / esquerda
    para a direita. Cada bloco branco vira a 'position' de um visual.

Observacoes:
  - le <rect> e tambem <path> em forma de retangulo (canto reto ou arredondado): o Figma exporta
    parte dos blocos como <path>;
  - <path> branco grande que NAO e retangulo (texto, icone) fica de fora e e avisado no stderr;
  - bloco desenhado dentro de outro (botao, celula) sai marcado na coluna "dentro de";
  - retangulos de fundo da tela (nao brancos, ex.: #DAE5F0) sao ignorados, assim como o que esta
    em <defs>, <clipPath> e <mask>;
  - blocos duplicados (versao 'fill' + versao 'stroke' do mesmo retangulo) sao unificados;
  - os primeiros blocos costumam ser cabecalho (y~32) e faixa de filtros (y~92).

Apenas biblioteca padrao.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

WHITE = {"white", "#fff", "#ffffff"}
SKIP_TAGS = {"defs", "clipPath", "mask", "symbol", "pattern", "filter"}
MIN_W, MIN_H = 60, 20      # <path> menor que isto e glifo ou icone, nao bloco
TOL = 0.75                 # folga (px) para dizer que um ponto esta na borda
ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}


def num(s, default=0.0):
    try:
        return float(str(s).replace("px", ""))
    except (TypeError, ValueError):
        return default


def parse_path(d):
    """Percorre o 'd' e devolve (pontos por onde o traco passa, segmentos retos, n. de subpaths)."""
    tok = re.findall(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", d)
    i, cmd, x, y, sx, sy, subs = 0, None, 0.0, 0.0, 0.0, 0.0, 0
    pts, segs = [], []
    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]
            i += 1
        if cmd is None or cmd.upper() not in ARGS:
            raise ValueError("comando de path nao suportado: %r" % cmd)
        up, rel, n = cmd.upper(), cmd.islower(), ARGS[cmd.upper()]
        if up == "Z":
            if (x, y) != (sx, sy):
                segs.append((x, y, sx, sy))
            x, y, cmd = sx, sy, None
            continue
        v = [float(t) for t in tok[i:i + n]]
        if len(v) < n:
            raise ValueError("path truncado")
        i += n
        px, py = x, y
        if up == "H":
            x = v[0] + (px if rel else 0)
        elif up == "V":
            y = v[0] + (py if rel else 0)
        else:
            x = v[-2] + (px if rel else 0)
            y = v[-1] + (py if rel else 0)
        if up == "M":
            subs += 1
            sx, sy = x, y
            cmd = "l" if rel else "L"     # pares seguintes ao M sao linhas
        elif up in "LHV":
            segs.append((px, py, x, y))
        pts.append((x, y))
    return pts, segs, subs


def rect_from_path(d):
    """(x, y, w, h, e_retangulo) do path. Retangulo = um subpath so, com todo ponto na borda da
    caixa e linha reta nos quatro lados (circulo e letra nao passam)."""
    pts, segs, subs = parse_path(d)
    x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
    y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)

    def near(a, b):
        return abs(a - b) <= TOL

    on_edge = all(near(x, x0) or near(x, x1) or near(y, y0) or near(y, y1) for x, y in pts)
    sides = set()
    for ax, ay, bx, by in segs:
        for side, edge in (("e", x0), ("d", x1)):
            if near(ax, edge) and near(bx, edge) and abs(ay - by) > TOL:
                sides.add(side)
        for side, edge in (("t", y0), ("b", y1)):
            if near(ay, edge) and near(by, edge) and abs(ax - bx) > TOL:
                sides.add(side)
    return x0, y0, x1 - x0, y1 - y0, subs == 1 and on_edge and len(sides) == 4


def translate_of(el):
    """Deslocamento do transform. So translate e suportado; outro transform devolve None."""
    t = (el.get("transform") or "").strip()
    if not t:
        return 0.0, 0.0
    m = re.fullmatch(r"translate\(\s*([-\d.eE]+)(?:[\s,]+([-\d.eE]+))?\s*\)", t)
    return (float(m.group(1)), num(m.group(2))) if m else None


def fill_of(el, inherited):
    m = re.search(r"(?:^|;)\s*fill\s*:\s*([^;]+)", el.get("style") or "")
    return (m.group(1) if m else el.get("fill") or inherited).strip().lower()


def read_blocks(path):
    """Devolve {'page': (w, h), 'blocks': [(x, y, w, h)...], 'skipped': [...]} do SVG."""
    root = ET.parse(path).getroot()
    vb = re.split(r"[\s,]+", (root.get("viewBox") or "").strip())
    if len(vb) == 4:
        page = (round(num(vb[2])), round(num(vb[3])))
    else:
        page = (round(num(root.get("width"))), round(num(root.get("height"))))
    found, skipped = [], []

    def walk(el, dx, dy, fill):
        tag = el.tag.split("}")[-1] if isinstance(el.tag, str) else ""
        if not tag or tag in SKIP_TAGS:
            return
        fill = fill_of(el, fill)
        t = translate_of(el)
        if t is None:
            skipped.append("<%s> com transform %r" % (tag, el.get("transform")))
            return
        dx, dy = dx + t[0], dy + t[1]
        if fill in WHITE and tag == "rect":
            found.append((num(el.get("x")) + dx, num(el.get("y")) + dy,
                          num(el.get("width")), num(el.get("height"))))
        elif fill in WHITE and tag == "path" and el.get("d"):
            try:
                x, y, w, h, is_rect = rect_from_path(el.get("d"))
            except (ValueError, IndexError) as e:
                skipped.append("<path> ilegivel (%s)" % e)
            else:
                if w >= MIN_W and h >= MIN_H:
                    if is_rect:
                        found.append((x + dx, y + dy, w, h))
                    else:
                        skipped.append("<path> branco em x=%d y=%d %dx%d nao e retangulo"
                                       % (x + dx, y + dy, w, h))
        for child in el:
            walk(child, dx, dy, fill)

    walk(root, 0.0, 0.0, "black")

    # unifica duplicatas (mesmo retangulo com fill e com stroke: difere em ate 1 px)
    blocks = []
    for b in sorted(found, key=lambda p: -p[2] * p[3]):
        if not any(all(abs(a - c) <= 1 for a, c in zip(b, o)) for o in blocks):
            blocks.append(b)
    blocks = sorted((tuple(round(v) for v in b) for b in blocks), key=lambda p: (p[1], p[0]))
    return {"page": page, "blocks": blocks, "skipped": skipped}


def parent_of(i, blocks):
    """Indice do menor bloco que contem o bloco i, ou None."""
    x, y, w, h = blocks[i]
    best = None
    for j, (a, b, c, d) in enumerate(blocks):
        if j != i and c * d > w * h and a - 1 <= x and b - 1 <= y \
                and x + w <= a + c + 1 and y + h <= b + d + 1:
            if best is None or c * d < blocks[best][2] * blocks[best][3]:
                best = j
    return best


def main():
    ap = argparse.ArgumentParser(description="Extrai blocos (retangulos brancos) de um SVG.")
    ap.add_argument("svg", help="caminho do arquivo .svg de fundo")
    ap.add_argument("--json", action="store_true", help="saida em JSON, para outro script ler")
    args = ap.parse_args()

    r = read_blocks(args.svg)
    blocks = r["blocks"]
    parents = [parent_of(i, blocks) for i in range(len(blocks))]
    for s in r["skipped"]:
        print("AVISO: ignorado: %s" % s, file=sys.stderr)

    if args.json:
        print(json.dumps({"page": r["page"], "blocks": [
            {"x": b[0], "y": b[1], "width": b[2], "height": b[3],
             "inside": None if p is None else p + 1} for b, p in zip(blocks, parents)]}, indent=1))
        return

    print("Pagina (viewBox): %s x %s" % r["page"])
    inner = sum(p is not None for p in parents)
    print("Blocos brancos: %d%s\n" % (
        len(blocks), " (%d dentro de outro bloco)" % inner if inner else ""))
    print("%-3s %-7s %-7s %-9s %-9s %s" % ("#", "x", "y", "largura", "altura", "dentro de"))
    print("-" * 52)
    for i, ((x, y, w, h), p) in enumerate(zip(blocks, parents), 1):
        print("%-3d %-7d %-7d %-9d %-9d %s" % (i, x, y, w, h, "" if p is None else "#%d" % (p + 1)))
    print("\nUse cada linha como position do visual: x, y, width=largura, height=altura.")


if __name__ == "__main__":
    main()
