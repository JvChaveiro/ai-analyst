#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Confere um relatório PBIP/PBIR contra as convenções do plugin pbi-forge, de forma
DETERMINÍSTICA (sem LLM). Lê os arquivos crus; não altera nada.

Uso:
  python audit_conventions.py <.Report> [--page <id|nome>] [--config <json>] [--max N]
  python audit_conventions.py --theme [<tema.json> <schema.json>]

Cada achado cita a seção de conventions/pbip-conventions.md que o define.

Níveis (a chave `rules` do audit-config.default.json decide, regra a regra):
  ERRO   viola regra objetiva (ou quebra o render); o script sai com código 1
  AVISO  estilo ou julgamento humano: pode ser a exceção prevista pela regra
  off    a regra não roda

Regra de FATO (hoje, `orphan_interaction`) fica sempre como ERRO: a configuração não a desliga.
Regra de ESTILO vem como "warn" e é sobreponível por `--config <json>`, que tipicamente fica em
clients/<nome>/ (o arquivo é mesclado sobre o audit-config.default.json).

O que NÃO dá para conferir aqui, e por quê:
  - Se a barra de pesquisa desligada é a exceção de "poucas opções" (§18.B): depende da
    cardinalidade do campo, que não está no arquivo.
  - Se um grupo é composto ou estrutural (§17.C): a heurística olha a composição do grupo,
    mas a intenção é de quem constrói.
  - Se o tema está aplicado como esperado: isso só o Desktop responde.

Apenas biblioteca padrão. O tema padrão de --theme vem de themes/ do plugin (via __file__).
"""
import argparse
import glob
import json
import os
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SCRIPT_DIR = Path(__file__).resolve().parent
PLUGIN_ROOT = SCRIPT_DIR.parents[2]          # skills/report-inspector/scripts -> raiz do plugin
DEFAULT_CONFIG = SCRIPT_DIR / "audit-config.default.json"

# Regras de fato: nível fixo em "error", a configuração não muda.
FACT_RULES = {"orphan_interaction"}

# Visuais que não carregam dado (controle ou decoração): usado na heurística de grupo.
CONTROLE = {
    "slicer", "listSlicer", "advancedSlicerVisual", "actionButton",
    "pageNavigator", "bookmarkNavigator", "image", "textbox", "shape",
}


# ------------------------------------------------------------------ configuração


def load_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_config(extra=None):
    """audit-config.default.json mesclado com o arquivo de --config (se houver)."""
    cfg = load_json(DEFAULT_CONFIG)
    if extra:
        for k, v in load_json(extra).items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k] = {**cfg[k], **v}
            else:
                cfg[k] = v
    return cfg


class Achados:
    def __init__(self, maximo, cfg):
        self.itens = []
        self.maximo = maximo
        self.regras = cfg.get("rules", {})

    def nivel(self, regra):
        if regra in FACT_RULES:
            return "ERRO"
        return {"error": "ERRO", "warn": "AVISO"}.get(self.regras.get(regra, "warn"))

    def add(self, regra, secao, pagina, msg):
        nivel = self.nivel(regra)
        if nivel is None:          # "off"
            return
        self.itens.append((nivel, secao, pagina, msg))

    def add_fixo(self, nivel, secao, pagina, msg):
        self.itens.append((nivel, secao, pagina, msg))

    def imprime(self):
        if not self.itens:
            print("Nenhum desvio encontrado.")
            return 0
        erros = [i for i in self.itens if i[0] == "ERRO"]
        avisos = [i for i in self.itens if i[0] == "AVISO"]
        for nivel, lote in (("ERRO", erros), ("AVISO", avisos)):
            if not lote:
                continue
            print("\n=== %s (%d) ===" % (nivel, len(lote)))
            por_secao = {}
            for _, secao, pagina, msg in lote:
                por_secao.setdefault(secao, []).append((pagina, msg))
            for secao in sorted(por_secao):
                linhas = por_secao[secao]
                print("\n  %s  (%d)" % (secao, len(linhas)))
                for pagina, msg in linhas[: self.maximo]:
                    print("    [%s] %s" % (pagina, msg))
                if len(linhas) > self.maximo:
                    print("    ... e %d ocorrência(s) não listada(s) (use --max)"
                          % (len(linhas) - self.maximo))
        print("\n%d erro(s), %d aviso(s)." % (len(erros), len(avisos)))
        return 1 if erros else 0


# ---------------------------------------------------------------- leitura do PBIR


def find_report_root(arg):
    arg = os.path.abspath(arg)
    if os.path.isdir(os.path.join(arg, "definition", "pages")):
        return arg
    for h in glob.glob(os.path.join(arg, "*.Report")):
        if os.path.isdir(os.path.join(h, "definition", "pages")):
            return h
    raise SystemExit("Não encontrei 'definition/pages' em: %s" % arg)


_NUM = re.compile(r"^-?\d+(?:\.\d+)?[LD]$")


def lit(node, default=None):
    """Extrai o valor literal de uma propriedade do PBIR."""
    if isinstance(node, dict):
        if "expr" in node:
            return lit(node["expr"], default)
        if "Literal" in node:
            v = node["Literal"].get("Value", default)
            if isinstance(v, str):
                v = v.strip("'") if v.startswith("'") else v
                return v[:-1] if _NUM.match(v) else v
            return v
    return default


def prop(visual, escopo, obj, chave):
    """Primeiro valor de visual.<escopo>.<obj>[].properties.<chave>."""
    for e in visual.get(escopo, {}).get(obj, []) or []:
        if chave in e.get("properties", {}):
            return lit(e["properties"][chave])
    return None


def titulo_registrado(visual):
    return prop(visual, "visualContainerObjects", "title", "text")


def tipo(node):
    if "visualGroup" in node:
        return "GRUPO"
    return node.get("visual", {}).get("visualType", "?")


def campos(visual):
    out = []
    for well, val in (visual.get("query", {}).get("queryState", {}) or {}).items():
        for p in val.get("projections", []):
            f = p.get("field", {})
            for kind in ("Column", "Measure", "Aggregation"):
                if kind in f:
                    n = f[kind]
                    ent = n.get("Expression", {}).get("SourceRef", {}).get("Entity", "?")
                    out.append("%s[%s]" % (ent, n.get("Property", "?")))
    return out


def carrega_visuais(page_path):
    nodes = {}
    for f in glob.glob(os.path.join(page_path, "visuals", "*", "visual.json")):
        try:
            j = load_json(f)
        except Exception as e:
            print("  [erro lendo %s: %s]" % (f, e))
            continue
        nodes[j.get("name", os.path.basename(os.path.dirname(f)))] = j
    return nodes


def rect(n):
    p = n.get("position", {})
    return (p.get("x", 0), p.get("y", 0), p.get("width", 0), p.get("height", 0))


def aninhados(a, b):
    """True se os retângulos são iguais ou um contém o outro (sobreposição, sem ordem visual)."""
    def contem(o, i):
        return (o[0] <= i[0] and o[1] <= i[1]
                and o[0] + o[2] >= i[0] + i[2] and o[1] + o[3] >= i[1] + i[3])
    return contem(a, b) or contem(b, a)


def retangulos_distintos(nos):
    """Reduz uma lista de nós a um por 'região': quem está dentro de outro (ou igual) é sobreposição."""
    rs = []
    for n in nos:
        r = rect(n)
        if not any(aninhados(r, o) for o in rs):
            rs.append(r)
    return rs


# ---------------------------------------------------------------------- tema


def tema_padrao_path(cfg):
    if cfg.get("theme_path"):
        return Path(cfg["theme_path"])
    p = PLUGIN_ROOT / "themes" / "default_theme.json"
    return p if p.is_file() else None


def titulo_desligado_pelo_tema(tema, vtype):
    """True/False conforme o tema, ou None quando o tema não diz."""
    estilos = (tema or {}).get("visualStyles", {})
    for chave in (vtype, "*"):
        arr = ((estilos.get(chave, {}) or {}).get("*", {}) or {}).get("title")
        if arr and "show" in arr[0]:
            return arr[0]["show"] is False
    return None


def titulo_desligado(visual, tema):
    """Estado do título: show da instância; senão o do tema; senão visível."""
    show = prop(visual, "visualContainerObjects", "title", "show")
    if show is not None:
        return str(show).lower() == "false"
    return bool(titulo_desligado_pelo_tema(tema, visual.get("visualType")))


# --------------------------------------------------------------- checagens


def check_outspace(root, ach):
    rj = os.path.join(root, "definition", "report.json")
    if not os.path.isfile(rj):
        return
    pane = load_json(rj).get("objects", {}).get("outspacePane", [])
    visivel = None
    for e in pane:
        v = e.get("properties", {}).get("visible")
        if v is not None:
            visivel = lit(v)
    if str(visivel).lower() != "false":
        ach.add("outspace_pane", "§14 painel de filtros nativo", "report.json",
                "outspacePane sem 'visible: false' (está %s) — o painel nativo fica exposto"
                % ("ausente" if visivel is None else repr(visivel)))


def check_pagina(pid, pj, nodes, ach, cfg, tema):
    pagina = pj.get("displayName", pid)
    prefixo = cfg["group_prefix"]
    periodo = [re.compile(p, re.I) for p in cfg["period_columns_regex"]]

    # §12: interação órfã quebra o render de TODA a página (regra de fato)
    for e in pj.get("visualInteractions", []) or []:
        for lado in ("source", "target"):
            alvo = e.get(lado)
            if alvo and alvo not in nodes:
                ach.add("orphan_interaction", "§12 interações entre visuais", pagina,
                        "visualInteractions com %s órfão: %s (visual não existe) — "
                        "referência órfã faz a página inteira falhar" % (lado, alvo))

    # §17.A: título registrado, decidido pelo ESTADO do título (desligado), não pelo tipo
    for name, n in nodes.items():
        if "visualGroup" in n:
            continue
        v = n.get("visual", {})
        if not titulo_registrado(v) and titulo_desligado(v, tema):
            ach.add("registered_title", "§17.A título registrado", pagina,
                    "%s %s com título desligado e sem title.text — no painel de seleção aparece "
                    "pelos campos (%s)" % (tipo(n), name[:8], ", ".join(campos(v)[:3]) or "sem campos"))

    # §17.B: z crescente na ordem (y, x), dentro de cada pai; irmãos de mesmo retângulo
    # (ou um contendo o outro) não têm ordem visual e não são comparados
    por_pai = {}
    for name, n in nodes.items():
        por_pai.setdefault(n.get("parentGroupName"), []).append((name, n))
    for pai, filhos in por_pai.items():
        if len(filhos) < 2:
            continue
        ordenados = sorted(filhos, key=lambda kv: (rect(kv[1])[1], rect(kv[1])[0]))
        for i, (name, n) in enumerate(ordenados):
            z = n.get("position", {}).get("z", 0)
            anterior = None
            for nome_a, na in reversed(ordenados[:i]):
                if not aninhados(rect(n), rect(na)):
                    anterior = (nome_a, na)
                    break
            if anterior is None:
                continue
            za = anterior[1].get("position", {}).get("z", 0)
            if z < za:
                onde = "grupo %s" % pai[:8] if pai else "raiz da página"
                ach.add("z_order", "§17.B ordem do painel de seleção", pagina,
                        "em %s: %s %s vem DEPOIS de %s na ordem visual (mais abaixo/à direita), "
                        "mas tem z MENOR (%s < %s) — o z deve crescer junto com (y, x), senão os "
                        "header icons do de baixo ficam inalcançáveis"
                        % (onde, tipo(n), name[:8], anterior[0][:8], z, za))

    # §17.C: nome de grupo
    filhos_de = {}
    for name, n in nodes.items():
        if n.get("parentGroupName"):
            filhos_de.setdefault(n["parentGroupName"], []).append(n)
    for name, n in nodes.items():
        if "visualGroup" not in n:
            continue
        nome = n["visualGroup"].get("displayName", "")
        filhos = filhos_de.get(name, [])
        dados_nos = [f for f in filhos if tipo(f) not in CONTROLE and tipo(f) != "GRUPO"]
        controles = [tipo(f) for f in filhos if tipo(f) in CONTROLE]
        # sobreposição não conta como segundo visual de dado
        dados = retangulos_distintos(dados_nos)
        composto = len(dados) == 1 and len(controles) >= 1
        tem_prefixo = nome.startswith(prefixo)
        if composto and not tem_prefixo:
            ach.add("group_name", "§17.C nome de grupo", pagina,
                    "grupo '%s' parece composto (%s + %s) mas não usa o prefixo '%s'"
                    % (nome, tipo(dados_nos[0]), "/".join(controles), prefixo))
        elif tem_prefixo and not composto:
            ach.add("group_name", "§17.C nome de grupo", pagina,
                    "grupo '%s' usa '%s' mas contém %d visual(is) de dado distinto(s) — "
                    "faixa estrutural leva nome pelado" % (nome, prefixo, len(dados)))
        elif not composto and not tem_prefixo and " - " in nome:
            ach.add("group_name", "§17.C nome de grupo", pagina,
                    "grupo '%s' não segue nem '%s<título>' nem o nome pelado" % (nome, prefixo))

    # §18.A / §18.B: slicers
    for name, n in nodes.items():
        if tipo(n) not in ("slicer", "listSlicer"):
            continue
        vis = n.get("visual", {})
        cps = campos(vis)
        rotulo = titulo_registrado(vis) or (cps[0] if cps else name[:8])
        if any(rx.search(c) for c in cps for rx in periodo):
            srt = vis.get("query", {}).get("sortDefinition", {}).get("sort", [])
            direcao = srt[0].get("direction") if srt else None
            if direcao != "Descending":
                ach.add("period_desc", "§18.A período decrescente", pagina,
                        "slicer de período '%s' com direction=%s — o período mais recente não "
                        "vem primeiro" % (rotulo, direcao or "ausente"))
        if str(prop(vis, "objects", "general", "selfFilterEnabled")).lower() != "true":
            ach.add("search_bar", "§18.B barra de pesquisa", pagina,
                    "slicer '%s' sem selfFilterEnabled — confirme se é o caso de poucas opções"
                    % rotulo)

    check_faixa_slicers(nodes, pagina, ach, cfg)


def check_faixa_slicers(nodes, pagina, ach, cfg):
    """§18.C: numa faixa horizontal de slicers colados, o lado interno vai ao `between` e a borda
    externa fica com o `edge` do tema. Faixa = mesmo pai, mesmo y, mesma altura, x contíguos."""
    edge = float(cfg["slicer_padding"]["edge"])
    between = float(cfg["slicer_padding"]["between"])
    faixas = {}
    for name, n in nodes.items():
        if tipo(n) not in ("slicer", "listSlicer"):
            continue
        p = n.get("position", {})
        faixas.setdefault((n.get("parentGroupName"), p.get("y"), p.get("height")), []).append(
            (p.get("x", 0), p.get("width", 0), name, n))

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None

    for itens in faixas.values():
        if len(itens) < 3:
            continue
        itens.sort(key=lambda t: (t[0], t[1]))
        contiguo = all(abs(itens[k + 1][0] - (itens[k][0] + itens[k][1])) <= 2
                       for k in range(len(itens) - 1))
        if not contiguo:
            continue
        for idx, (_, _, name, n) in enumerate(itens):
            vis = n.get("visual", {})
            rotulo = titulo_registrado(vis) or name[:8]
            atuais = {"left": prop(vis, "visualContainerObjects", "padding", "left"),
                      "right": prop(vis, "visualContainerObjects", "padding", "right")}
            externo = {"left": idx == 0, "right": idx == len(itens) - 1}
            for lado in ("left", "right"):
                atual = num(atuais[lado])
                if externo[lado]:
                    if atual is not None and atual != edge:
                        ach.add("slicer_strip_padding", "§18.C faixa de slicers", pagina,
                                "slicer '%s' é a borda %s da faixa e sobrescreve %s=%s — a borda "
                                "externa deve ficar com o %g do tema"
                                % (rotulo, "esquerda" if lado == "left" else "direita",
                                   lado, atuais[lado], edge))
                elif atual != between:
                    ach.add("slicer_strip_padding", "§18.C faixa de slicers", pagina,
                            "slicer '%s' com %s=%s dentro de faixa de %d — o lado interno deve "
                            "ser %g (vão entre vizinhos %g+%g = borda %g)"
                            % (rotulo, lado, "do tema" if atuais[lado] is None else atuais[lado],
                               len(itens), between, between, between, edge))


def audita_relatorio(root, only, ach, cfg):
    pdir = os.path.join(root, "definition", "pages")
    tp = tema_padrao_path(cfg)
    tema = load_json(tp) if tp and Path(tp).is_file() else None
    check_outspace(root, ach)
    for pid in load_json(os.path.join(pdir, "pages.json")).get("pageOrder", []):
        pj = load_json(os.path.join(pdir, pid, "page.json"))
        if only and only.lower() not in (pid + " " + str(pj.get("displayName", ""))).lower():
            continue
        check_pagina(pid, pj, carrega_visuais(os.path.join(pdir, pid)), ach, cfg, tema)


# ------------------------------------------------------------ auditoria do tema


def props_do_schema(defs, chave):
    d = defs.get(chave)
    out = {}
    if not d:
        return out
    blocos = list(d.get("allOf", [])) + [d]
    for b in blocos:
        for k, v in (b.get("properties", {}) or {}).items():
            out.setdefault(k, set()).update(
                (v.get("items", {}) or {}).get("properties", {}).keys())
    return out


def audita_tema(tema_path, schema_path, ach):
    """Tema contra o schema: regra de fato, sempre ligada."""
    tema = load_json(tema_path)
    schema = load_json(schema_path)
    defs = schema.get("definitions", {})
    comuns = props_do_schema(defs, "commonCards")
    print("tema: %s (%s)" % (os.path.basename(tema_path), tema.get("name")))
    print("schema: %s\n" % os.path.basename(schema_path))
    for vt, estilos in (tema.get("visualStyles", {}) or {}).items():
        if vt in ("*", "page"):
            continue
        proprias = props_do_schema(defs, "visual-" + vt)
        if not proprias:
            ach.add_fixo("AVISO", "tema x schema", "visualStyles",
                         "'%s' não tem definição 'visual-%s' no schema" % (vt, vt))
            continue
        for obj, arr in (estilos.get("*", {}) or {}).items():
            validas = set(proprias.get(obj, set())) | set(comuns.get(obj, set()))
            if obj not in proprias and obj not in comuns:
                ach.add_fixo("ERRO", "tema x schema", "visualStyles",
                             "%s.%s: objeto não definido no schema" % (vt, obj))
                continue
            if not validas:
                continue
            for e in arr:
                for k in e:
                    if k != "$id" and k not in validas:
                        ach.add_fixo("ERRO", "tema x schema", "visualStyles",
                                     "%s.%s.%s: propriedade não definida no schema" % (vt, obj, k))


def caminhos_tema_padrao():
    """themes/ do plugin, relativo a este script (skills/report-inspector/scripts/)."""
    base = PLUGIN_ROOT / "themes"
    tema = base / "default_theme.json"
    schemas = sorted(base.glob("reportThemeSchema-*.json"))
    if not tema.is_file() or not schemas:
        raise SystemExit("Não achei themes/ em %s — passe os caminhos explicitamente." % base)
    return str(tema), str(schemas[-1])


def main():
    ap = argparse.ArgumentParser(
        description="Confere um relatório PBIP/PBIR (ou o tema) contra as convenções do plugin.")
    ap.add_argument("report", nargs="?", help="caminho da pasta *.Report (ou que a contenha)")
    ap.add_argument("--page", "--only", dest="page", help="limita a uma página (id ou parte do nome)")
    ap.add_argument("--config", help="JSON mesclado sobre o audit-config.default.json")
    ap.add_argument("--max", type=int, default=15,
                    help="máximo de ocorrências listadas por seção (default 15)")
    ap.add_argument("--theme", nargs="*", metavar=("TEMA", "SCHEMA"),
                    help="audita o tema contra o schema; sem argumentos usa o themes/ do plugin")
    args = ap.parse_args()

    cfg = load_config(args.config)
    ach = Achados(args.max, cfg)
    if args.theme is not None:
        if len(args.theme) == 2:
            audita_tema(args.theme[0], args.theme[1], ach)
        elif not args.theme:
            audita_tema(*caminhos_tema_padrao(), ach=ach)
        else:
            raise SystemExit("--theme aceita 0 ou 2 caminhos (tema e schema).")
    else:
        if not args.report:
            raise SystemExit("Informe o caminho do .Report, ou use --theme.")
        audita_relatorio(find_report_root(args.report), args.page, ach, cfg)
    sys.exit(ach.imprime())


if __name__ == "__main__":
    main()
