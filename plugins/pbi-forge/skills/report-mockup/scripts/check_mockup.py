#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Confere o fundo gerado contra a spec. O generate_mockup.py ja chama; sozinho serve para conferir
um fundo que foi editado depois.

Uso:
  python check_mockup.py <pagina>.spec.json <id>.fundo.svg [<id>.mockup.svg] [--padrao <arquivo>]

Regras (codigo de saida 1 se alguma reprovar):
  1. os blocos lidos do fundo pelo extract_svg_blocks.py sao os da spec, na mesma posicao;
  2. todo bloco tem um visual conhecido e nome unico;
  3. cada slicer tem pelo menos 76 px de altura;
  4. os 32 px do topo estao livres (cartao de ultima atualizacao);
  5. o conteudo desenhado cabe no bloco, e o bloco nao e pequeno demais para o visual;
  6. vao de pelo menos 8 px entre blocos e nada fora da margem;
  7. fundo com menos de 20 KB, mockup com menos de 100 KB, sem texto no fundo alem do que a spec
     pede em 'no_fundo'.
Apenas biblioteca padrao.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from extract_svg_blocks import read_blocks  # noqa: E402
from generate_mockup import GAP, MARGIN, PAGE_W, TOP, SpecError, build, render  # noqa: E402
from mockup_visuals import DRAW, SLICER_H, slicer_fields  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MAX_BACK, MAX_MOCK = 20 * 1024, 100 * 1024


def check(spec, back_path, mock_path=None):
    """Lista de problemas (vazia = aprovado)."""
    bad = []
    blocks, height = build(spec)
    boxes = render(spec, blocks, height)[2]

    r = read_blocks(back_path)
    want = {(b["x"], b["y"], b["w"], b["h"]): b["nome"] for b in blocks}
    if len(r["blocks"]) != len(blocks):
        bad.append("o fundo tem %d blocos e a spec %d visuais" % (len(r["blocks"]), len(blocks)))
    for k in sorted(set(want) - set(r["blocks"])):
        bad.append("bloco %r da spec nao esta no fundo em %s" % (want[k], k))
    for k in sorted(set(r["blocks"]) - set(want)):
        bad.append("bloco do fundo em %s nao existe na spec" % (k,))
    if r["page"] != (PAGE_W, height):
        bad.append("pagina do fundo %s, esperado %s" % (r["page"], (PAGE_W, height)))
    if any(y < TOP for _, y, _, _ in r["blocks"]):
        bad.append("ha bloco nos %d px livres do topo" % TOP)

    seen = set()
    for b in blocks:
        n, x, y, w, h = b["nome"], b["x"], b["y"], b["w"], b["h"]
        if n in seen:
            bad.append("nome de bloco repetido: %r" % n)
            continue
        seen.add(n)
        if b["visual"] not in DRAW:
            bad.append("%s: visual %r desconhecido (aceitos: %s)" % (n, b["visual"], ", ".join(sorted(DRAW))))
            continue
        if x < MARGIN or x + w > PAGE_W - MARGIN or w <= 0 or h <= 0:
            bad.append("%s: fora da margem ou sem tamanho (x=%d, largura=%d, altura=%d)" % (n, x, w, h))
        if b["visual"] == "slicer":
            fs = slicer_fields(b["spec"])
            if b["spec"].get("vertical"):
                low = [f["nome"] for f in fs if f["h"] < SLICER_H]
                if low:
                    bad.append("%s: slicer abaixo de %d px: %s" % (n, SLICER_H, ", ".join(low)))
            else:
                rows = -(-len(fs) // (b["spec"].get("por_linha") or len(fs)))
                if h / rows < SLICER_H:
                    bad.append("%s: %d px por fileira de slicer, o minimo e %d (bloco de %d px)"
                               % (n, h / rows, SLICER_H, SLICER_H * rows))
        c, small = boxes.get(n) or (None, False)
        if small:
            bad.append("%s: %dx%d e pequeno demais para um %s" % (n, w, h, b["visual"]))
        elif c:
            over = {"esquerda": x - c[0], "topo": y - c[1], "direita": c[2] - x - w, "base": c[3] - y - h}
            over = ["%s %d px" % (k, round(v)) for k, v in over.items() if v > 0.5]
            if over:
                bad.append("%s: conteudo nao cabe no bloco (%s)" % (n, ", ".join(over)))
    for i, a in enumerate(blocks):
        for b in blocks[i + 1:]:
            if a["x"] < b["x"] + b["w"] + GAP and b["x"] < a["x"] + a["w"] + GAP \
                    and a["y"] < b["y"] + b["h"] + GAP and b["y"] < a["y"] + a["h"] + GAP:
                bad.append("%s e %s: menos de %d px entre eles" % (a["nome"], b["nome"], GAP))

    extras = spec.get("no_fundo") or []
    for e in extras:
        top = e["y"] - e.get("tamanho", 14) if e["tipo"] == "texto" else min(e["y1"], e["y2"])
        if top < TOP:
            bad.append("'no_fundo' invade os %d px livres do topo" % TOP)
    with open(back_path, encoding="utf-8") as f:
        texts = f.read().count("<text")
    asked = sum(e["tipo"] == "texto" for e in extras)
    if texts != asked:
        bad.append("fundo com %d textos, a spec pede %d" % (texts, asked))
    for path, limit in ((back_path, MAX_BACK), (mock_path, MAX_MOCK)):
        if path and os.path.getsize(path) >= limit:
            bad.append("%s com %d KB, o teto e %d" % (
                os.path.basename(path), os.path.getsize(path) // 1024, limit // 1024))
    return bad


def report(bad):
    for b in bad:
        print("REPROVADO: %s" % b)
    print("Verificacao: %s" % ("%d problema(s)" % len(bad) if bad else "aprovada"))
    return 1 if bad else 0


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        spec = json.load(f)
    try:
        sys.exit(report(check(spec, *sys.argv[2:])))
    except SpecError as e:
        sys.exit("ERRO na spec: %s" % e)


if __name__ == "__main__":
    main()
