# -*- coding: utf-8 -*-
"""Desenho esquematico de cada tipo de visual do Power BI, para o mockup (nunca vai para o fundo).

Cada funcao recebe (c, x, y, w, h, b): a tela, a caixa do bloco e o bloco da spec. Tudo passa pela
classe Canvas, que guarda a caixa do que foi desenhado: e com ela que o check_mockup.py sabe se o
conteudo coube no bloco. Sem dado na spec, o desenho usa valores sinteticos fixos.
"""
import json
import math
import os
import sys
from xml.sax.saxutils import escape

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "padrao.json"), encoding="utf-8") as _f:
    STD = json.load(_f)                 # medidas e cores do padrao visual da casa


def _override():
    """--padrao <arquivo> (cliente): sobrepoe so as chaves presentes. E lido aqui, e retirado de
    sys.argv, porque as medidas viram constantes ja na importacao dos scripts."""
    for i, arg in enumerate(sys.argv):
        if arg == "--padrao" or arg.startswith("--padrao="):
            n = 1 if "=" in arg else 2
            got = sys.argv[i:i + n]
            if len(got) < n:
                raise SystemExit("--padrao: falta o arquivo")
            del sys.argv[i:i + n]
            with open(got[-1].replace("--padrao=", "", 1), encoding="utf-8") as f:
                new = json.load(f)
            unknown = (set(new) - set(STD)) | (set(new.get("cores", {})) - set(STD["cores"]))
            if unknown:
                raise SystemExit("--padrao: chave desconhecida: %s" % ", ".join(sorted(unknown)))
            STD["cores"].update(new.pop("cores", {}))
            STD.update(new)
            return


_override()
_C = STD["cores"]
INK, MUTED, GRID, BORDER = _C["texto_forte"], _C["texto"], _C["grade"], _C["borda"]
DATA, TAB_ON = _C["dados"], _C["aba_ativa_fundo"]
if len(DATA) < 6:
    raise SystemExit("padrao.json: 'cores.dados' precisa de pelo menos 6 cores")
FONT = STD["fonte"]
PAD = 16                  # respiro interno do bloco
SLICER_H = STD["slicer_altura_minima"]   # piso do dropdown (cabecalho 28 + seletor 32 + padding 8/8)
MIN_PLOT = 40             # area de desenho minima de um grafico, em px
VALUES = [92, 78, 66, 55, 47, 38, 30, 24, 19, 15, 12, 9]
SERIES = ["Série A", "Série B", "Série C", "Série D"]


def text_w(s, size, weight=400):
    """Largura aproximada do texto (Segoe UI), com folga."""
    return len(str(s)) * size * (0.58 if weight >= 600 else 0.54)


def on(color):
    """Cor do texto sobre um preenchimento: escura, ou branca se o preenchimento for escuro."""
    r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return "white" if 0.2126 * r ** 2.2 + 0.7152 * g ** 2.2 + 0.0722 * b ** 2.2 < 0.18 else INK


class Canvas:
    def __init__(self):
        self.out, self.box, self.small = [], None, False

    def _grow(self, x0, y0, x1, y1):
        b = self.box
        self.box = (x0, y0, x1, y1) if b is None else (
            min(b[0], x0), min(b[1], y0), max(b[2], x1), max(b[3], y1))

    def need(self, ok):
        """Marca o bloco como pequeno demais para o visual: o check_mockup reprova."""
        if not ok:
            self.small = True

    def rect(self, x, y, w, h, fill="none", stroke=None, rx=0, dash=None):
        self.need(w >= 0 and h >= 0)
        w, h = max(w, 0), max(h, 0)
        s = ' stroke="%s"' % stroke if stroke else ""
        s += ' stroke-dasharray="%s"' % dash if dash else ""
        self.out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%s" fill="%s"%s/>'
                        % (x, y, w, h, rx, fill, s))
        self._grow(x, y, x + w, y + h)

    def text(self, x, y, s, size=12, color=MUTED, weight=400, anchor="start", max_w=None):
        s = str(s)
        if max_w is not None and text_w(s, size, weight) > max_w:
            n = max(1, int(max_w / text_w("x", size, weight)) - 1)
            s = s[:n].rstrip() + "…"
        w = text_w(s, size, weight)
        x0 = x - {"start": 0, "middle": w / 2, "end": w}[anchor]
        self.out.append('<text x="%.1f" y="%.1f" font-family="%s" font-size="%s" font-weight="%d" '
                        'fill="%s" text-anchor="%s">%s</text>'
                        % (x, y, FONT, size, weight, color, anchor, escape(s)))
        self._grow(x0, y - size * 0.8, x0 + w, y + size * 0.25)

    def line(self, x1, y1, x2, y2, color=GRID, width=1, dash=None):
        self.out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
                        % (x1, y1, x2, y2, color, width, ' stroke-dasharray="%s"' % dash if dash else ""))
        self._grow(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))

    def poly(self, pts, stroke=None, fill="none", opacity=1, closed=False):
        self.out.append('<%s points="%s" fill="%s" fill-opacity="%s"%s/>' % (
            "polygon" if closed else "polyline", " ".join("%.1f,%.1f" % p for p in pts), fill, opacity,
            ' stroke="%s" stroke-width="2.5"' % stroke if stroke else ""))
        self._grow(min(p[0] for p in pts), min(p[1] for p in pts),
                   max(p[0] for p in pts), max(p[1] for p in pts))

    def circle(self, cx, cy, r, fill, opacity=1):
        self.out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" fill-opacity="%s"/>'
                        % (cx, cy, r, fill, opacity))
        self._grow(cx - r, cy - r, cx + r, cy + r)

    def path(self, d, box, stroke, width=1):
        self.out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (d, stroke, width))
        self._grow(*box)


# ---------------------------------------------------------------- pecas comuns

def title(c, x, y, w, b):
    c.text(x + PAD, y + 27, b.get("titulo", ""), 14, MUTED, 600, max_w=w - 2 * PAD)


def legend(c, x, y, w, names, colors):
    """Legenda centralizada em y; so os nomes que cabem na largura."""
    items, used = [], 0
    for n, col in zip(names, colors):
        iw = 28 + text_w(n, 11)
        if used + iw > w:
            break
        items.append((n, col, iw))
        used += iw
    cx = x + (w - used) / 2
    for n, col, iw in items:
        c.circle(cx + 4, y - 4, 4, col)
        c.text(cx + 12, y, n, 11)
        cx += iw


def cats(b, n, prefix="Item"):
    got = b.get("categorias")
    return list(got) if got else ["%s %d" % (prefix, i + 1) for i in range(n)]


def matrix(b, n_cat, stacked):
    """Valores por serie: [[serie1...], [serie2...]]. 'dados' aceita lista simples ou de listas."""
    series = b.get("series") or (SERIES[:3] if stacked else None)
    d = b.get("dados")
    if d and isinstance(d[0], (list, tuple)):
        return [list(r) for r in d], series or SERIES[:len(d)]
    base = list(d) if d else [VALUES[i % len(VALUES)] for i in range(n_cat)]
    if not series:
        return [base], None
    share = [0.5, 0.3, 0.2, 0.12, 0.08, 0.05]
    return [[v * share[k % 6] for v in base] for k in range(len(series))], series


def fmt(v):
    return "%d" % round(v) if abs(v) >= 10 or v == int(v) else ("%.1f" % v).replace(".", ",")


# ---------------------------------------------------------------- graficos

def _columns(c, x, y, w, h, b, mode, combo=False):
    title(c, x, y, w, b)
    n = len(b.get("categorias") or []) or max(4, min(12, int(w / 110)))
    m, series = matrix(b, n, mode in ("stack", "full"))
    n = len(m[0])
    names = cats(b, n)
    has_leg = bool(series) or combo
    px, py, pw, ph = x + PAD + 30, y + 48, w - 2 * PAD - 30, h - 48 - (58 if has_leg else 34)
    c.need(ph >= MIN_PLOT and pw >= MIN_PLOT)
    tot = [sum(r[i] for r in m) for i in range(n)]
    top = 100 if mode == "full" else 1.12 * max(tot if mode == "stack" else [v for r in m for v in r])
    for g in range(5):
        gy = py + ph * g / 4
        c.line(px, gy, px + pw, gy)
        c.text(px - 6, gy + 4, fmt(top * (4 - g) / 4), 10, BORDER, anchor="end")
    slot = pw / n
    for i in range(n):
        bx, bw, acc = px + slot * (i + 0.2), slot * 0.6, 0
        for k, r in enumerate(m):
            v = r[i] * 100 / tot[i] if mode == "full" else r[i]
            bh = ph * v / top
            if mode == "cluster":
                sw = bw / len(m)
                c.rect(bx + sw * k, py + ph - bh, sw, bh, DATA[k])
                if sw >= 20 and bh >= 16:
                    c.text(bx + sw * (k + 0.5), py + ph - bh / 2 + 4, fmt(v), 10, on(DATA[k]), anchor="middle")
            else:
                c.rect(bx, py + ph - (acc + v) * ph / top, bw, bh, DATA[k])
                if bh >= 16 and bw >= 20:
                    c.text(bx + bw / 2, py + ph - (acc + v / 2) * ph / top + 4, fmt(v), 10, on(DATA[k]),
                           anchor="middle")
                acc += v
        c.text(bx + bw / 2, py + ph + 17, names[i], 11, anchor="middle", max_w=slot - 4)
    if combo:
        line = b.get("linha")        # valores em escala propria (eixo secundario)
        c.need(not line or len(line) == n)
        rel = [v / max(line) for v in line] if line else [0.65 - 0.25 * math.sin(i * 1.3) for i in range(n)]
        pts = [(px + slot * (i + 0.5), py + ph * (1 - 0.95 * r)) for i, r in enumerate(rel[:n])]
        c.poly(pts, stroke=DATA[5])
        for p in pts:
            c.circle(p[0], p[1], 3.5, DATA[5])
    if has_leg:
        nm = list(series or ["Valor"])
        colors = DATA[:len(nm)]
        if combo:
            nm, colors = nm + [b.get("linha_nome", "Linha")], colors + [DATA[5]]
        legend(c, px, y + h - 14, pw, nm, colors)


def _bars(c, x, y, w, h, b, mode):
    title(c, x, y, w, b)
    n = len(b.get("categorias") or []) or max(3, min(8, int((h - 90) / 40)))
    m, series = matrix(b, n, mode in ("stack", "full"))
    n = len(m[0])
    names = cats(b, n)
    lab = min(150, max(60, max(text_w(s, 12) for s in names) + 8), w * 0.35)
    px, py, pw, ph = x + PAD + lab, y + 46, w - 2 * PAD - lab - 8, h - 46 - (36 if series else 14)
    c.need(ph >= MIN_PLOT and pw >= 2 * MIN_PLOT)
    tot = [sum(r[i] for r in m) for i in range(n)]
    top = 100 if mode == "full" else max(tot if mode == "stack" else [v for r in m for v in r])
    use = pw if mode != "cluster" else pw - 34        # rotulo na ponta da barra
    slot = ph / n
    for g in range(5):
        c.line(px + use * g / 4, py, px + use * g / 4, py + ph)
    for i in range(n):
        by, bh, acc = py + slot * (i + 0.19), slot * 0.62, 0
        c.text(px - 8, by + bh / 2 + 4, names[i], 12, anchor="end", max_w=lab - 8)
        for k, r in enumerate(m):
            v = r[i] * 100 / tot[i] if mode == "full" else r[i]
            bw = use * v / top
            if mode == "cluster":
                sh = bh / len(m)
                c.rect(px, by + sh * k, bw, sh, DATA[k])
                c.text(px + bw + 5, by + sh * (k + 0.5) + 4, fmt(v), 10, INK)
            else:
                c.rect(px + acc, by, bw, bh, DATA[k])
                if bw >= 24 and bh >= 12:
                    c.text(px + acc + bw / 2, by + bh / 2 + 4, fmt(v), 10, on(DATA[k]), anchor="middle")
                acc += bw
    if series:
        legend(c, px, y + h - 14, pw, series, DATA)


def _lines(c, x, y, w, h, b, area):
    title(c, x, y, w, b)
    n = len(b.get("categorias") or []) or max(5, min(12, int(w / 100)))
    series, d = b.get("series") or SERIES[:2], b.get("dados")
    if d and not isinstance(d[0], (list, tuple)):
        d, series = [d], b.get("series") or SERIES[:1]
    if not d:
        d = [[60 - 14 * k + 18 * math.sin(i * 0.8 + k) for i in range(n)] for k in range(len(series))]
    n = len(d[0])
    names = cats(b, n, "Mês")
    px, py, pw, ph = x + PAD + 30, y + 48, w - 2 * PAD - 40, h - 48 - 58
    c.need(ph >= MIN_PLOT and pw >= MIN_PLOT)
    top = max(v for r in d for v in r) * 1.15
    for g in range(5):
        gy = py + ph * g / 4
        c.line(px, gy, px + pw, gy)
        c.text(px - 6, gy + 4, fmt(top * (4 - g) / 4), 10, BORDER, anchor="end")
    step = pw / max(1, n - 1)
    for k, r in enumerate(d):
        pts = [(px + step * i, py + ph * (1 - v / top)) for i, v in enumerate(r)]
        if area:
            c.poly(pts + [(px + pw, py + ph), (px, py + ph)], fill=DATA[k], opacity=0.25, closed=True)
        c.poly(pts, stroke=DATA[k])
    for i in range(n):
        an = "start" if i == 0 else "end" if i == n - 1 else "middle"
        c.text(px + step * i, py + ph + 17, names[i], 11, anchor=an, max_w=step - 4)
    if b.get("referencia") is not None:
        ry = py + ph * (1 - b["referencia"] / top)
        c.line(px, ry, px + pw, ry, DATA[2], 2, "6 4")
    legend(c, px, y + h - 14, pw, series, DATA)


def _pie(c, x, y, w, h, b, hole):
    title(c, x, y, w, b)
    d = b.get("dados") or [59, 25, 16]
    names = cats(b, len(d), "Grupo")
    cx, cy, r = x + w / 2, y + 42 + (h - 80) / 2, min(w * 0.32, (h - 100) / 2)
    c.need(r >= 24)               # menos que isso nao ha circulo legivel
    if r < 24:
        return
    tot, a = sum(d), -90.0
    thick = r * 0.26 if hole else r
    rr = r - thick / 2
    for i, v in enumerate(d):
        sw = min(360.0 * v / tot, 359.9)
        a0, a1, am = math.radians(a), math.radians(a + sw), math.radians(a + sw / 2)
        a += sw
        p = "M%.1f %.1fA%.1f %.1f 0 %d 1 %.1f %.1f" % (
            cx + rr * math.cos(a0), cy + rr * math.sin(a0), rr, rr, sw > 180,
            cx + rr * math.cos(a1), cy + rr * math.sin(a1))
        c.path(p, (cx - r, cy - r, cx + r, cy + r), DATA[i % len(DATA)], "%.1f" % thick)
        c.text(cx + (r + 12) * math.cos(am), cy + (r + 12) * math.sin(am) + 4,
               "%d%%" % round(100.0 * v / tot), 11, anchor="start" if math.cos(am) >= 0 else "end")
    legend(c, x + PAD, y + h - 14, w - 2 * PAD, names, DATA)


def scatter(c, x, y, w, h, b):
    title(c, x, y, w, b)
    px, py, pw, ph = x + PAD + 30, y + 48, w - 2 * PAD - 30, h - 48 - 40
    c.need(ph >= MIN_PLOT and pw >= MIN_PLOT)
    for g in range(5):
        c.line(px, py + ph * g / 4, px + pw, py + ph * g / 4)
    for i in range(26):
        t = (i * 0.381) % 1
        c.circle(px + pw * (0.06 + 0.88 * t), py + ph * (0.9 - 0.75 * t + 0.07 * math.sin(i * 2.1)), 5,
                 DATA[i % 3], 0.75)
    legend(c, px, y + h - 14, pw, b.get("series") or SERIES[:3], DATA)


def funnel(c, x, y, w, h, b):
    title(c, x, y, w, b)
    d = b.get("dados") or [100, 72, 48, 26]
    names = cats(b, len(d), "Etapa")
    lab = 110
    slot, area = (h - 60) / len(d), w - 2 * PAD - lab
    c.need(slot >= 16 and area >= 2 * MIN_PLOT)
    for i, v in enumerate(d):
        bw, yy = area * v / max(d), y + 46 + slot * i
        c.text(x + PAD + lab - 10, yy + slot * 0.4 + 4, names[i], 12, anchor="end", max_w=lab - 10)
        c.rect(x + PAD + lab + (area - bw) / 2, yy, bw, slot * 0.8, DATA[0])
        c.text(x + PAD + lab + area / 2, yy + slot * 0.4 + 4, fmt(v), 11, on(DATA[0]), anchor="middle")


def treemap(c, x, y, w, h, b):
    title(c, x, y, w, b)
    d = b.get("dados") or [40, 25, 18, 10, 7]
    names = cats(b, len(d), "Grupo")
    bx, by, bw, bh, rest = x + PAD, y + 44, w - 2 * PAD, h - 60, float(sum(d))
    c.need(bh >= MIN_PLOT and bw >= MIN_PLOT)
    for i, v in enumerate(d):
        wide = bw >= bh
        cw, ch = (bw * v / rest, bh) if wide else (bw, bh * v / rest)
        c.rect(bx, by, cw - 2 if wide else cw, ch if wide else ch - 2, DATA[i % len(DATA)])
        if cw >= 40 and ch >= 22:
            c.text(bx + 8, by + 18, names[i], 11, on(DATA[i % len(DATA)]), max_w=cw - 12)
        if wide:
            bx, bw = bx + cw, bw - cw
        else:
            by, bh = by + ch, bh - ch
        rest -= v


def azure_map(c, x, y, w, h, b):
    c.rect(x, y, w, h, "#DCE8F2", rx=8)
    for k in range(1, 6):         # malha so para ler como mapa
        c.line(x + w * k / 6, y, x + w * k / 6, y + h, "#CBDCEA")
        if k < 4:
            c.line(x, y + h * k / 4, x + w, y + h * k / 4, "#CBDCEA")
    for i in range(36):
        a, r = i * 2.399, 0.06 * math.sqrt(i)
        c.circle(x + w * 0.5 + w * r * math.cos(a) * 0.8, y + h * 0.5 + h * r * math.sin(a), 6,
                 DATA[i % 4], 0.8)
    t = b.get("titulo", "")
    if t:
        c.rect(x + 12, y + 12, text_w(t, 13, 600) + 20, 28, "white", rx=6)
        c.text(x + 22, y + 31, t, 13, MUTED, 600)


# ---------------------------------------------------------------- cartoes, tabelas, filtros

def card(c, x, y, w, h, b):
    sub = b.get("apoio", "")
    c.need(h >= (80 if sub else 56))              # abaixo disso titulo, valor e apoio se sobrepoem
    c.text(x + w / 2, y + 24, b.get("titulo", ""), 13, MUTED, 400, "middle", w - 16)
    c.text(x + w / 2, y + (h + 24) / 2 + (2 if sub else 10), b.get("valor", "1.234"), 24, MUTED, 700,
           "middle", w - 16)
    if sub:
        c.text(x + w / 2, y + h - 10, sub, 12, BORDER, 400, "middle", w - 16)


def table(c, x, y, w, h, b):
    title(c, x, y, w, b)
    cols = b.get("colunas") or ["Coluna %d" % (i + 1) for i in range(max(3, min(10, int(w / 130))))]
    rows, rh, top = b.get("registros"), 30, y + 44
    if not rows:                                  # preenche so as linhas que cabem
        rows = [["%s %d" % ("Texto" if j else "Registro", i + 1) for j in range(len(cols))]
                for i in range(max(1, int((h - 44 - 12) // rh) - 1))]
    cw = (w - 2 * PAD) / len(cols)
    for j, t in enumerate(cols):
        c.text(x + PAD + 6 + cw * j, top + 20, t, 12, MUTED, 600, max_w=cw - 10)
    c.line(x + PAD, top + rh, x + w - PAD, top + rh, BORDER, 2)
    for i, r in enumerate(rows):
        ry = top + rh * (i + 1)
        for j, v in enumerate(r):
            c.text(x + PAD + 6 + cw * j, ry + 20, v, 12, max_w=cw - 10)
        c.line(x + PAD, ry + rh, x + w - PAD, ry + rh)


def slicer_fields(b):
    """Campos normalizados: [{'nome', 'lista': bool, 'h': altura}]."""
    out = []
    for f in b.get("campos") or [b.get("titulo") or "Filtro"]:
        f = {"nome": f} if isinstance(f, str) else dict(f)
        f["lista"] = bool(f.get("lista"))
        f["h"] = f.get("h") or (160 if f["lista"] else SLICER_H)
        out.append(f)
    return out


def _slicer(c, x, y, w, h, f):
    c.text(x + 12, y + 20, f["nome"], 12, MUTED, max_w=w - 24)
    if not f["lista"]:
        c.rect(x + 12, y + 32, w - 24, 32, "white", BORDER, 8)
        c.text(x + 24, y + 52, f.get("valor", "Todos"), 13, INK, max_w=w - 70)
        ax, ay = x + w - 34, y + 46
        c.path("M%.1f %.1fl5 5l5-5" % (ax, ay), (ax, ay, ax + 10, ay + 5), INK, 1.5)
        return
    c.rect(x + 12, y + 32, w - 24, h - 40, "white", GRID, 8)
    for i in range(max(1, int((h - 52) // 26))):
        c.rect(x + 24, y + 42 + 26 * i, 14, 14, "white", BORDER, 3)
        c.text(x + 46, y + 54 + 26 * i, "Opção %d" % (i + 1), 12, INK, max_w=w - 80)


def slicers(c, x, y, w, h, b):
    """Faixa: campos lado a lado, 'por_linha' por fileira. Coluna (vertical): um sob o outro."""
    fs = slicer_fields(b)
    if b.get("vertical"):
        yy = y + 8
        for f in fs:
            _slicer(c, x + 4, yy, w - 8, f["h"], f)
            yy += f["h"]
        return
    per = b.get("por_linha") or len(fs)
    rows = math.ceil(len(fs) / per)
    for i, f in enumerate(fs):
        _slicer(c, x + w / per * (i % per), y + h / rows * (i // per), w / per, h / rows, f)


def textbox(c, x, y, w, h, b):
    c.text(x + w / 2, y + h / 2 + 5, b.get("titulo", ""), 14, INK, 600, "middle", w - 2 * PAD)


def placeholder(c, x, y, w, h, b):
    """Bloco composto (varios visuais no mesmo fundo branco): so a area e o nome do que entra."""
    items = b.get("itens") or ["conteúdo composto"]
    title(c, x, y, w, b)
    c.rect(x + PAD, y + 42, w - 2 * PAD, h - 42 - PAD, "none", BORDER, 8, "6 4")
    mid = y + 42 + (h - 42 - PAD) / 2 + 4
    for i, t in enumerate(items):
        c.text(x + w / 2, mid + (i - (len(items) - 1) / 2) * 20, t, 12, anchor="middle", max_w=w - 4 * PAD)


def header(c, x, y, w, h, b):
    c.text(x + PAD, y + h / 2 + 5, b.get("titulo", ""), 16, INK, 700, max_w=w * 0.45)
    pages = b.get("paginas") or []
    if not pages:
        return
    bw = min(150, (w * 0.5) / len(pages) - 8)
    bx = x + w - 12 - (bw + 8) * len(pages) + 8
    for p in pages:
        on = p == b.get("pagina")
        c.rect(bx, y + h / 2 - 16, bw, 32, TAB_ON if on else "white", DATA[0] if on else BORDER, 8)
        c.text(bx + bw / 2, y + h / 2 + 4, p, 13, INK, 600 if on else 400, "middle", bw - 10)
        bx += bw + 8


def _v(fn, *a, **k):
    return lambda c, x, y, w, h, b: fn(c, x, y, w, h, b, *a, **k)


# visualType do Power BI -> desenho. "cabecalho" e "composto" sao da spec, nao do Power BI.
DRAW = {
    "cabecalho": header, "composto": placeholder,
    "cardVisual": card, "slicer": slicers, "textbox": textbox,
    "tableEx": table, "pivotTable": table, "azureMap": azure_map,
    "clusteredColumnChart": _v(_columns, "cluster"), "columnChart": _v(_columns, "stack"),
    "hundredPercentStackedColumnChart": _v(_columns, "full"),
    "lineClusteredColumnComboChart": _v(_columns, "cluster", combo=True),
    "lineStackedColumnComboChart": _v(_columns, "stack", combo=True),
    "clusteredBarChart": _v(_bars, "cluster"), "barChart": _v(_bars, "stack"),
    "hundredPercentStackedBarChart": _v(_bars, "full"),
    "lineChart": _v(_lines, False), "areaChart": _v(_lines, True), "stackedAreaChart": _v(_lines, True),
    "donutChart": _v(_pie, True), "pieChart": _v(_pie, False),
    "scatterChart": scatter, "funnel": funnel, "treemap": treemap,
}
