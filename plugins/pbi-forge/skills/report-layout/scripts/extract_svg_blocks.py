#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lê um SVG de fundo de página e devolve os "blocos" (retângulos brancos, o fundo branco de cada
visual) prontos para usar como posição/tamanho de visuais no PBIP.

Uso:
  python extract_svg_blocks.py <caminho-do-.svg>

Saída:
  - o tamanho da página (viewBox) = width/height que a page.json deve ter;
  - a lista de blocos (x, y, largura, altura), ordenados de cima para baixo / esquerda para a
    direita. Cada bloco branco vira a 'position' de um visual.

O que entra como bloco:
  - <rect> com fill branco;
  - <path> com fill branco e comandos ABSOLUTOS (M L H V C S Q T A Z): o bloco é a caixa
    delimitadora (bbox) dos pontos do caminho. É assim que o Figma exporta os retângulos de canto
    arredondado.
  - <path> com comando RELATIVO (letra minúscula, fora o z) gera AVISO e é pulado: o bbox exigiria
    acumular a posição corrente, e um erro silencioso é pior que um bloco faltando. Converta o
    caminho para coordenadas absolutas ou posicione o visual à mão.

Observações:
  - retângulos de fundo da tela (não brancos) são ignorados;
  - blocos duplicados (versão 'fill' + versão 'stroke' do mesmo retângulo) são unificados;
  - o script não lê `transform` de <g> nem leva em conta `rx`; confira o resultado contra o SVG;
  - depois de extrair, conferir "nº de blocos = nº de visuais previstos".

Apenas biblioteca padrão.
"""
import argparse
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

WHITE = {"white", "#fff", "#ffffff"}
CMD_RE = re.compile(r"([A-Za-z])|(-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)")
# número de valores por comando absoluto, e quais pares/posições são coordenadas de ponto
ARGS = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7}


def parse_attrs(tag):
    return dict(re.findall(r"([\w:-]+)\s*=\s*\"([^\"]*)\"", tag))


def num(s, default=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


def is_white(attrs):
    return attrs.get("fill", "").strip().lower() in WHITE


def path_bbox(d):
    """bbox (x, y, largura, altura) de um caminho de comandos absolutos.

    Devolve None quando há comando relativo (ou um comando desconhecido) ou nenhum ponto.
    Usa os pontos finais e os de controle das curvas: em retângulo arredondado os de controle
    ficam dentro da caixa.
    """
    xs, ys = [], []
    cmd = None
    pend = []
    cx = cy = 0.0
    for letter, number in CMD_RE.findall(d):
        if letter:
            if letter in "zZ":
                cmd, pend = None, []
                continue
            if letter not in ARGS:
                return None          # relativo (minúscula) ou desconhecido
            cmd, pend = letter, []
            continue
        if cmd is None:
            return None
        pend.append(float(number))
        if len(pend) == ARGS[cmd]:
            if cmd == "H":
                cx = pend[0]
                xs.append(cx)
                ys.append(cy)
            elif cmd == "V":
                cy = pend[0]
                xs.append(cx)
                ys.append(cy)
            elif cmd == "A":
                cx, cy = pend[5], pend[6]
                xs.append(cx)
                ys.append(cy)
            else:
                for i in range(0, len(pend), 2):
                    xs.append(pend[i])
                    ys.append(pend[i + 1])
                cx, cy = pend[-2], pend[-1]
            pend = []
            if cmd == "M":
                cmd = "L"            # pares seguintes de um M são linhas
    if not xs:
        return None
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def extract(svg):
    """Devolve (largura, altura, blocos, avisos) de um texto SVG."""
    m = re.search(r'viewBox\s*=\s*"([\d.\s-]+)"', svg)
    if m:
        vb = m.group(1).split()
        page_w, page_h = round(num(vb[2])), round(num(vb[3]))
    else:
        sm = re.search(r"<svg\b[^>]*>", svg)
        a = parse_attrs(sm.group(0)) if sm else {}
        page_w, page_h = round(num(a.get("width"))), round(num(a.get("height")))

    blocks, avisos = [], []
    for tag in re.findall(r"<rect\b[^>]*?/?>", svg):
        a = parse_attrs(tag)
        if is_white(a):
            blocks.append((round(num(a.get("x"))), round(num(a.get("y"))),
                           round(num(a.get("width"))), round(num(a.get("height")))))
    for tag in re.findall(r"<path\b[^>]*?/?>", svg):
        a = parse_attrs(tag)
        if not is_white(a):
            continue
        d = a.get("d", "")
        bb = path_bbox(d)
        if bb is None:
            avisos.append("AVISO: <path> branco com comando relativo (ou ilegível) pulado: d=\"%s%s\""
                          % (d[:40], "..." if len(d) > 40 else ""))
            continue
        blocks.append(tuple(round(v) for v in bb))
    return page_w, page_h, sorted(set(blocks), key=lambda p: (p[1], p[0])), avisos


def main():
    ap = argparse.ArgumentParser(description="Extrai blocos (retângulos brancos) de um SVG.")
    ap.add_argument("svg", help="caminho do arquivo .svg de fundo")
    args = ap.parse_args()

    with open(args.svg, encoding="utf-8") as f:
        svg = f.read()
    page_w, page_h, blocks, avisos = extract(svg)

    print("Pagina (viewBox): %s x %s" % (page_w, page_h))
    print("Blocos brancos: %d\n" % len(blocks))
    print("%-3s %-7s %-7s %-9s %-9s" % ("#", "x", "y", "largura", "altura"))
    print("-" * 40)
    for i, (x, y, w, h) in enumerate(blocks, 1):
        print("%-3d %-7d %-7d %-9d %-9d" % (i, x, y, w, h))
    for av in avisos:
        print(av)
    print("\nUse cada linha como position do visual: x, y, width=largura, height=altura.")


if __name__ == "__main__":
    main()
