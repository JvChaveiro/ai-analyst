#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gera o fundo de pagina e o mockup esquematico de uma pagina de relatorio a partir de um spec.json.

Uso:
  python generate_mockup.py <pagina>.spec.json [--out <pasta>] [--png] [--padrao <arquivo>]

Saida, na pasta da spec (ou em --out), com o "id" da spec no nome:
  <id>.fundo.svg    tela + blocos brancos: e o arquivo que vai para o Power BI
  <id>.mockup.svg   o mesmo fundo com os visuais desenhados: serve para aprovar o layout
  <id>.blocos.json  nome, tipo e x/y/width/height de cada bloco: a 'position' de cada visual
  <id>.mockup.png   so com --png (usa o Edge ou o Chrome instalado)

Roda o check_mockup.py no fim: codigo de saida 1 se algo reprovar (os arquivos sao gravados mesmo
assim, para olhar o problema). Formato da spec: references/spec.md. Apenas biblioteca padrao.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mockup_visuals import DRAW, FONT, GRID, INK, SLICER_H, STD, Canvas  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

CANVAS = STD["cores"]["tela"]
PAGE_W, MARGIN, GAP, RADIUS = STD["pagina_largura"], STD["margem"], STD["vao"], STD["raio"]
TOP, HEADER_H = STD["topo_livre"], STD["cabecalho_altura"]   # topo livre: cartao de ultima atualizacao


class SpecError(Exception):
    pass


def row_widths(row, total, where):
    """Larguras dos blocos da linha, em px, a partir de 'iguais', 'cols' ou 'w'."""
    given = [k for k in ("iguais", "cols", "w") if k in row]
    if len(given) != 1:
        raise SpecError("%s: informe exatamente um de 'iguais', 'cols' ou 'w'" % where)
    if given[0] == "iguais":
        n = row["iguais"]
        return [(total - GAP * (n - 1)) / n] * n
    if given[0] == "cols":
        if sum(row["cols"]) != 12:
            raise SpecError("%s: 'cols' soma %s, precisa somar 12" % (where, sum(row["cols"])))
        col = (total - 11 * GAP) / 12
        return [s * col + (s - 1) * GAP for s in row["cols"]]
    used = sum(row["w"]) + GAP * (len(row["w"]) - 1)
    if abs(used - total) > 0.5:
        raise SpecError("%s: 'w' com os vaos soma %s, a area tem %s" % (where, used, total))
    return row["w"]


def build(spec):
    """Spec -> (blocos, altura da pagina). Bloco = {nome, visual, x, y, w, h, spec}, em px inteiro.

    Arredonda a borda, nao a largura: o bloco cai em pixel cheio e o vao continua exato."""
    blocks = []

    def add(b, x, y, w, h, default):
        if not h:
            raise SpecError("bloco %r sem altura ('h')" % (b.get("nome") or default))
        x0, x1, y0, y1 = round(x), round(x + w), round(y), round(y + h)
        blocks.append({"nome": b.get("nome") or default, "visual": b.get("visual"),
                       "x": x0, "y": y0, "w": x1 - x0, "h": y1 - y0, "spec": b})

    full = PAGE_W - 2 * MARGIN
    add({"visual": "cabecalho", "titulo": spec.get("titulo", ""), "pagina": spec.get("pagina"),
         "paginas": spec.get("paginas")}, MARGIN, TOP, full, HEADER_H, "cabecalho")
    y = TOP + HEADER_H + GAP

    f = spec.get("filtros")
    if f:
        n = len(f.get("campos") or []) or 1
        rows = -(-n // (f.get("por_linha") or n))
        add(dict(f, visual="slicer"), MARGIN, y, full, f.get("h") or SLICER_H * rows, "filtros")
        y += blocks[-1]["h"] + GAP

    top, x, area, side = y, MARGIN, full, spec.get("lateral")
    right = bool(side) and side.get("lado") == "direita"
    if side:
        area = full - side["w"] - GAP
        if not right:
            x += side["w"] + GAP

    for i, row in enumerate(spec.get("linhas") or [], 1):
        where = "linha %d" % i
        ws, bs = row_widths(row, area, where), row.get("blocos") or []
        if len(ws) != len(bs):
            raise SpecError("%s: %d larguras para %d blocos" % (where, len(ws), len(bs)))
        h = row.get("h")
        if h is None and all(b.get("visual") == "slicer" for b in bs):
            h = SLICER_H
        bx = x
        for j, (w, b) in enumerate(zip(ws, bs), 1):
            add(b, bx, y, w, h, "l%d-c%d" % (i, j))
            bx += w + GAP
        y += h + GAP
    bottom = y - GAP

    if side:
        b = dict(side["bloco"], vertical=True)
        h = side.get("h") or bottom - top
        add(b, x + area + GAP if right else MARGIN, top, side["w"], h, "lateral")
        bottom = max(bottom, top + h)
        blocks.sort(key=lambda k: (k["y"], k["x"]))
    return blocks, round(bottom + MARGIN)


def extras_svg(spec):
    """Excecao: texto ou linha que o solicitante pediu para ficar no fundo."""
    out = []
    for e in spec.get("no_fundo") or []:
        if e.get("tipo") == "texto":
            out.append('<text x="%s" y="%s" font-family="%s" font-size="%s" font-weight="%s" fill="%s">%s</text>'
                       % (e["x"], e["y"], FONT, e.get("tamanho", 14), e.get("peso", 600),
                          e.get("cor", INK), escape(e["texto"])))
        elif e.get("tipo") == "linha":
            out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>'
                       % (e["x1"], e["y1"], e["x2"], e["y2"], e.get("cor", GRID), e.get("espessura", 1)))
        else:
            raise SpecError("'no_fundo' aceita tipo 'texto' ou 'linha', veio %r" % e.get("tipo"))
    return out


def render(spec, blocks, height):
    """Devolve (fundo, mockup, {nome do bloco: (caixa do desenho, pequeno demais?)})."""
    head = ['<svg width="%d" height="%d" viewBox="0 0 %d %d" fill="none" xmlns="http://www.w3.org/2000/svg">'
            % (PAGE_W, height, PAGE_W, height),
            '<rect width="%d" height="%d" fill="%s"/>' % (PAGE_W, height, CANVAS)]
    back, mock, boxes = list(head), list(head), {}
    for b in blocks:
        r = '<rect x="%d" y="%d" width="%d" height="%d" rx="%d" fill="white"/>' % (
            b["x"], b["y"], b["w"], b["h"], RADIUS)
        back.append(r)
        mock.append(r)
        fn = DRAW.get(b["visual"])
        if fn:
            c = Canvas()
            fn(c, b["x"], b["y"], b["w"], b["h"], b["spec"])
            boxes[b["nome"]] = (c.box, c.small)
            mock += ['<g id="visual-%s">' % escape(b["nome"], {'"': "&quot;"})] + c.out + ["</g>"]
    tail = extras_svg(spec) + ["</svg>", ""]
    return "\n".join(back + tail), "\n".join(mock + tail), boxes


def find_browser():
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        if shutil.which(name):
            return shutil.which(name)
    for base in filter(None, (os.environ.get(k) for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA"))):
        for rel in ("Microsoft/Edge/Application/msedge.exe", "Google/Chrome/Application/chrome.exe"):
            if os.path.isfile(os.path.join(base, rel)):
                return os.path.join(base, rel)
    return None


def to_png(svg, png, height):
    exe = find_browser()
    if not exe:
        raise SpecError("PNG: nao achei Edge nem Chrome nesta maquina")
    if os.path.exists(png):
        os.remove(png)
    # perfil proprio: nao mexe no navegador que o usuario tem aberto
    prof = tempfile.mkdtemp(prefix="mockup_png_")
    try:
        subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        "--user-data-dir=" + prof, "--window-size=%d,%d" % (PAGE_W, height),
                        "--screenshot=" + os.path.abspath(png),
                        "file:///" + os.path.abspath(svg).replace("\\", "/").replace(" ", "%20")],
                       capture_output=True, timeout=90)
        # no Windows o processo chamado sai antes de o PNG existir: esperar o fim do arquivo (IEND)
        limit = time.time() + 60
        while not png_done(png):
            if time.time() > limit:
                raise SpecError("PNG: o navegador nao gravou %s" % png)
            time.sleep(0.3)
    finally:
        # o navegador ainda segura arquivos do perfil por alguns instantes depois do PNG
        for _ in range(40):
            shutil.rmtree(prof, ignore_errors=True)
            if not os.path.exists(prof):
                break
            time.sleep(0.25)


def png_done(path):
    try:
        with open(path, "rb") as f:
            return f.read()[-8:-4] == b"IEND"
    except OSError:
        return False


def main():
    ap = argparse.ArgumentParser(description="Gera fundo e mockup de uma pagina a partir da spec.")
    ap.add_argument("spec", help="arquivo .spec.json da pagina")
    ap.add_argument("--out", help="pasta de saida (padrao: a da spec)")
    ap.add_argument("--png", action="store_true", help="grava tambem o PNG do mockup")
    ap.add_argument("--padrao", help="medidas e cores do cliente, sobre o scripts/padrao.json")
    args = ap.parse_args()

    with open(args.spec, encoding="utf-8") as f:
        spec = json.load(f)
    out = args.out or os.path.dirname(os.path.abspath(args.spec))
    try:
        base = os.path.join(out, spec["id"])
        blocks, height = build(spec)
        back, mock, _ = render(spec, blocks, height)
    except SpecError as e:
        sys.exit("ERRO na spec: %s" % e)
    except KeyError as e:
        sys.exit("ERRO na spec: falta a chave %s" % e)
    pos = {"pagina": {"displayName": spec.get("pagina"), "width": PAGE_W, "height": height},
           "blocos": [{"nome": b["nome"], "visual": b["visual"], "titulo": b["spec"].get("titulo"),
                       "x": b["x"], "y": b["y"], "width": b["w"], "height": b["h"]} for b in blocks]}
    os.makedirs(out, exist_ok=True)
    for ext, body in (("fundo.svg", back), ("mockup.svg", mock),
                      ("blocos.json", json.dumps(pos, ensure_ascii=False, indent=1) + "\n")):
        with open("%s.%s" % (base, ext), "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    print("%s: pagina %dx%d, %d blocos, fundo %.1f KB, mockup %.1f KB" % (
        spec["id"], PAGE_W, height, len(blocks), len(back.encode()) / 1024, len(mock.encode()) / 1024))
    failed = 0
    if args.png:
        try:
            to_png(base + ".mockup.svg", base + ".mockup.png", height)
        except (SpecError, subprocess.TimeoutExpired) as e:
            print("ERRO: %s" % e, file=sys.stderr)
            failed = 1

    from check_mockup import check, report
    sys.exit(report(check(spec, base + ".fundo.svg", base + ".mockup.svg")) or failed)


if __name__ == "__main__":
    main()
