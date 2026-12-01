#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificador de convenções de modelo, Power Query, DAX, nomenclatura, encoding, tema e logicalId
de projetos PBIP. Lê os arquivos crus; não altera nada.

Uso:
  python -I audit_model.py <pbip-ou-raiz> --out <saida.json> [--config <json>]

  <pbip-ou-raiz>  um arquivo .pbip (vale a pasta dele) ou a pasta raiz a varrer (recursivo).
  --out           JSON de saída: {reports, models, dup_logical_ids, bom, ctrl}. Cada modelo traz
                  `checks` (rótulo -> ocorrências) e `severity` (rótulo -> "error"|"warn").
  --config        JSON mesclado sobre o audit-config.default.json (tipicamente em clients/<nome>/).

O que vem da configuração (nada da casa fica no código): `measure_regex`, `tooltip_regex`,
`table_prefixes`, `measures_table`, `rls_role` (null = não confere o nome da role),
`singular_folders`, `exclude_dirs` (primeira pasta, relativa à raiz, que fica fora da varredura;
o `logicalId` duplicado olha a raiz inteira), `period_columns_regex`, `project_name_regex` e
`rules` (id -> "error" | "warn" | "off").

Limitações: heurísticas em categoria geográfica, pasta no singular e coluna DAX sem tabela; sem
KEEPFILTERS; parser de TMDL por indentação, não um parser completo.

Apenas biblioteca padrão.
"""
import argparse
import json
import pathlib
import re
import sys
import unicodedata
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SCRIPT_DIR = pathlib.Path(__file__).resolve().parent
DEFAULT_CONFIG = SCRIPT_DIR / "audit-config.default.json"

GEO = {"city": "City", "state": "StateOrProvince", "uf": "StateOrProvince", "country": "Country",
       "latitude": "Latitude", "longitude": "Longitude", "lat": "Latitude", "lon": "Longitude",
       "lng": "Longitude"}

# Regra de fato (estrutura que quebra o Desktop ou o vínculo): nível fixo em "error".
FACT_RULES = {"query_group_undeclared"}


def load_json_file(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8-sig"))


def load_config(extra=None):
    cfg = load_json_file(DEFAULT_CONFIG)
    if extra:
        for k, v in load_json_file(extra).items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k] = {**cfg[k], **v}
            else:
                cfg[k] = v
    return cfg


class Resultado:
    """Acumula achados por rótulo, respeitando o nível de cada regra (off = não grava)."""

    def __init__(self, cfg):
        self.regras = cfg.get("rules", {})
        self.checks = defaultdict(list)
        self.severity = {}

    def add(self, regra, rotulo, item):
        nivel = "error" if regra in FACT_RULES else self.regras.get(regra, "warn")
        if nivel == "off":
            return
        self.checks[rotulo].append(item)
        self.severity[rotulo] = nivel


def unq(name):
    name = name.strip()
    if name.startswith("'") and name.endswith("'"):
        return name[1:-1].replace("''", "'")
    return name


def read_text(path):
    return path.read_text(encoding="utf-8-sig", errors="replace")


def parse_table(path):
    """Devolve dict com nome, colunas, medidas, partições (texto), flags."""
    raw = read_text(path)
    t = {"name": None, "columns": [], "measures": [], "partitions": [], "calc_table": False,
         "is_param": False, "auto_date": False}
    cur = None
    for ln in raw.splitlines():
        if not ln.strip():
            if cur is not None and cur.get("_body") is not None:
                cur["_body"].append("")
            continue
        ind = len(ln) - len(ln.lstrip("\t"))
        s = ln.strip()
        if ind == 0 and s.startswith("table "):
            t["name"] = unq(s[6:])
            continue
        if ind == 1:
            cur = None
            m = re.match(r"(column|measure|partition|hierarchy|annotation|extendedProperty|"
                         r"calculationGroup)\s+(.*)$", s)
            if not m:
                if s.startswith("showAsVariationsOnly") or s.startswith("isPrivate"):
                    t["auto_date"] = True
                continue
            kind, rest = m.groups()
            if kind == "annotation" and rest.startswith("__PBI_TemplateDateTable"):
                t["auto_date"] = True
            if kind == "extendedProperty" and "ParameterMetadata" in rest:
                t["is_param"] = True
            if kind in ("column", "measure", "partition"):
                nm, expr = rest.split("=", 1) if "=" in rest else (rest, "")
                cur = {"kind": kind, "name": unq(nm), "props": {}, "_body": [expr.strip()]}
                if kind == "column":
                    cur["calculated"] = "=" in rest
                    t["columns"].append(cur)
                elif kind == "measure":
                    t["measures"].append(cur)
                else:
                    cur["type"] = expr.strip()
                    t["partitions"].append(cur)
            continue
        if cur is not None and ind >= 2:
            pm = re.match(r"^([A-Za-z]+)\s*:\s*(.*)$", s) if ind == 2 else None
            if pm:
                k, v = pm.groups()
                cur["props"][k] = v
                if k == "source":
                    cur["_body"].append(v)
            elif ind == 2 and s == "isHidden":
                cur["props"]["isHidden"] = "true"
            elif ind == 2 and s.startswith("source ="):
                cur["_body"].append(s[len("source ="):])
            else:
                cur["_body"].append(s)
    for coll in (t["columns"], t["measures"], t["partitions"]):
        for c in coll:
            c["body"] = "\n".join(c.pop("_body"))
            if any(p["type"].startswith("calculated") for p in t["partitions"]):
                t["calc_table"] = True
    # field parameter / what-if: colunas geradas pelo Desktop (ParameterMetadata em qualquer nível)
    if "ParameterMetadata" in raw:
        t["is_param"] = True
    if t["name"] and (t["name"].startswith("LocalDateTable_")
                      or t["name"].startswith("DateTableTemplate_")):
        t["auto_date"] = True
    return t


def strip_dax_comments_strings(expr):
    """Remove strings e comentários sem cortar identificador entre colchetes que contenha `--`."""
    out, i, n = [], 0, len(expr)
    while i < n:
        ch = expr[i]
        if ch == '"':
            j = i + 1
            while j < n:
                if expr[j] == '"' and j + 1 < n and expr[j + 1] == '"':
                    j += 2
                    continue
                if expr[j] == '"':
                    break
                j += 1
            out.append('""')
            i = j + 1
            continue
        if ch == "[":
            j = expr.find("]", i)
            if j == -1:
                out.append(expr[i:])
                break
            out.append(expr[i:j + 1])
            i = j + 1
            continue
        if ch == "'":
            j = expr.find("'", i + 1)
            if j == -1:
                out.append(expr[i:])
                break
            out.append(expr[i:j + 1])
            i = j + 1
            continue
        if expr.startswith("/*", i):
            j = expr.find("*/", i + 2)
            i = n if j == -1 else j + 2
            out.append(" ")
            continue
        if expr.startswith("//", i) or expr.startswith("--", i):
            j = expr.find("\n", i)
            i = n if j == -1 else j
            out.append(" ")
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def check_model(sm, cfg):
    d = sm / "definition"
    res = Resultado(cfg)
    if not d.is_dir():
        res.add("structure", "estrutura: modelo sem definition/ (TMSL?)", sm.name)
        return res
    measure_re = re.compile(cfg["measure_regex"])
    tooltip_re = re.compile(cfg["tooltip_regex"]) if cfg.get("tooltip_regex") else None
    prefixes = tuple(cfg["table_prefixes"])
    measures_table = cfg["measures_table"]
    singular = {s.lower() for s in cfg["singular_folders"]}
    calc_folder = cfg.get("calculated_columns_folder")
    tables = [parse_table(p) for p in sorted((d / "tables").glob("*.tmdl"))]
    model_txt = read_text(d / "model.tmdl") if (d / "model.tmdl").exists() else ""
    declared_qg = {unq(x) for x in re.findall(r"^queryGroup\s+(.+)$", model_txt, flags=re.M)}
    exprs_txt = read_text(d / "expressions.tmdl") if (d / "expressions.tmdl").exists() else ""
    measure_names = {m["name"] for t in tables for m in t["measures"]}

    for t in (t for t in tables if not t["auto_date"]):
        tn = t["name"]
        has_measures = bool(t["measures"])
        only_measures = has_measures and not [c for c in t["columns"]
                                              if not c["name"].startswith("Column")]
        if tn != measures_table and prefixes and not tn.startswith(prefixes):
            res.add("table_prefix", "N-tab prefixo de tabela (%s)" % "/".join(prefixes), tn)
        if has_measures and tn != measures_table:
            res.add("measure_outside_table", "N-med medida fora da tabela `%s`" % measures_table,
                    "%s (%d)" % (tn, len(t["measures"])))
        if only_measures and not t["partitions"]:
            res.add("measures_only_table", "M5 tabela só de medidas sem partição", tn)
        for p in t["partitions"]:
            qg = p["props"].get("queryGroup")
            if qg and unq(qg) not in declared_qg:
                res.add("query_group_undeclared", "M6 queryGroup citado e não declarado",
                        "%s: %s" % (tn, unq(qg)))
            check_m(p["body"], tn, res, cfg)
        for c in t["columns"]:
            cn = c["name"]
            low = cn.lower()
            if t["is_param"]:
                continue
            if c["props"].get("isHidden") is not None:
                res.add("column_hidden", "M1 isHidden em coluna", "%s[%s]" % (tn, cn))
            toks = re.split(r"[_\s]+", low)
            geo = next((GEO[k] for k in toks if k in GEO), None)
            if (geo and "dataCategory" not in c["props"]
                    and c["props"].get("dataType", "string") in ("string", "double", "decimal")
                    and not any(x in toks for x in ("sk", "nk", "id", "count", "qty"))):
                res.add("geo_category", "M2 coluna geográfica sem dataCategory",
                        "%s[%s] (esperado %s)" % (tn, cn, geo))
            if re.search(r"(_sk|_nk|_order)$", low):
                sb = c["props"].get("summarizeBy")
                if sb is not None and sb != "none":
                    res.add("key_summarize", "M4 chave/ordem sem summarizeBy: none",
                            "%s[%s] = %s" % (tn, cn, sb))
            if (calc_folder and c.get("calculated")
                    and c["props"].get("displayFolder", "").split("\\")[0] != calc_folder):
                res.add("calculated_column_folder",
                        "N-cc coluna calculada fora de `%s`" % calc_folder, "%s[%s]" % (tn, cn))
        for m in t["measures"]:
            mn = m["name"]
            folder = m["props"].get("displayFolder")
            if not folder:
                res.add("measure_folder", "N-pasta medida sem pasta (displayFolder)", mn)
            else:
                for part in unq(folder).split("\\"):
                    if part.lower() in singular:
                        res.add("measure_folder_plural", "N-plural pasta de medida no singular",
                                unq(folder))
                        break
            if not (measure_re.match(mn) or (tooltip_re and tooltip_re.match(mn))):
                res.add("measure_name", "N-nome de medida fora do padrão (measure_regex)", mn)
            dax = strip_dax_comments_strings(m["body"])
            if re.search(r"(?<![A-Za-z0-9_'\]])'?%s'?\s*\[" % re.escape(measures_table), dax):
                res.add("measure_table_prefix", "D-pref medida prefixada com o nome da tabela", mn)
            for ref in re.finditer(r"(?<![A-Za-z0-9_'\]])\[([^\]]+)\]", dax):
                nm = ref.group(1)
                if nm not in measure_names and not nm.startswith("_") and not nm.startswith("Value"):
                    res.add("dax_column_without_table", "D-col coluna referenciada sem a tabela",
                            "%s → [%s]" % (mn, nm))
                    break
    if exprs_txt:
        check_m(exprs_txt, "expressions.tmdl", res, cfg)
    rd = d / "roles"
    if rd.is_dir():
        for rf in rd.glob("*.tmdl"):
            first = read_text(rf).splitlines()[0].strip()
            rn = unq(first[5:]) if first.startswith("role ") else first
            if cfg.get("rls_role") and rn != cfg["rls_role"]:
                res.add("role_name", "M3 role com nome diferente de `%s`" % cfg["rls_role"], rn)
            if rf.stem != rn:
                res.add("role_name", "M3 arquivo da role com nome/caixa diferente da role",
                        "%s ≠ %s" % (rf.name, rn))
    rel = d / "relationships.tmdl"
    if rel.exists():
        for b in re.split(r"\n(?=relationship )", read_text(rel)):
            hm = re.match(r"relationship\s+(\S+)", b.strip())
            if not hm:
                continue
            rid = hm.group(1)
            fc = re.search(r"fromColumn:\s*(.+)", b)
            tc = re.search(r"toColumn:\s*(.+)", b)
            desc = "%s → %s" % (fc.group(1).strip() if fc else "?", tc.group(1).strip() if tc else "?")
            if "crossFilteringBehavior: bothDirections" in b:
                if rid.startswith("AutoDetected_"):
                    res.add("relationship_bidirectional", "M7 bidirecional auto-detectado", desc)
                else:
                    res.add("relationship_bidirectional",
                            "M7 bidirecional (exige decisão registrada)", desc)
            if "isActive: false" in b:
                res.add("relationship_inactive",
                        "M7 relacionamento inativo (conferir se foi decidido)", desc)
    autos = sum(1 for t in tables if t["auto_date"])
    if autos:
        res.add("info", "info: auto date/time ligado (LocalDateTable_*)", str(autos))
    return res


def check_m(body, where, res, cfg):
    for call in re.finditer(r"MySQL\.Database\(([^)]*)\)", body):
        args = call.group(1).replace(" ", "")
        if "ReturnSingleDatabase=true" not in args:
            res.add("mysql_options", "PQ2 MySQL.Database sem [ReturnSingleDatabase=true]", where)
        if "CreateNavigationProperties=false" in args:
            res.add("mysql_options",
                    "PQ2? CreateNavigationProperties=false (regra a reconfirmar)", where)
    if "Table.NestedJoin" in body and "Table.IsEmpty" in body:
        res.add("nested_join_is_empty", "PQ3B NestedJoin + IsEmpty por linha", where)
    padrao = "|".join(cfg.get("period_columns_regex") or [])
    if padrao and re.search(r"List\.Contains\(\s*\{[\d\s,]+\}\s*,\s*\[\s*[^\]]*(?:%s)" % padrao,
                            body, flags=re.I):
        res.add("fixed_period_list", "PQ4 lista fixa de período no M", where)


def check_text_files(proj_dirs, root):
    bom, ctrl = [], []
    exts = (".json", ".tmdl", ".pbir", ".pbism", ".platform", ".svg", ".pbip", "")
    for d in proj_dirs:
        for f in d.rglob("*"):
            if not f.is_file() or f.suffix.lower() not in exts:
                continue
            b = f.read_bytes()
            if b.startswith(b"\xef\xbb\xbf"):
                bom.append(f.relative_to(root).as_posix())
            if any(c < 0x20 and c not in (9, 10, 13) for c in b[:2_000_000]):
                ctrl.append(f.relative_to(root).as_posix())
    return bom, ctrl


def has_accent_or_space(s):
    return " " in s or any(unicodedata.category(ch) == "Mn"
                           for ch in unicodedata.normalize("NFD", s))


def naming(rel, cfg):
    """rel: caminho relativo do .Report/.SemanticModel sem extensão. Devolve lista de problemas."""
    name = rel.split("/")[-1]
    issues = []
    rules = cfg.get("rules", {})
    if rules.get("project_name_chars", "warn") != "off":
        if has_accent_or_space(name) or name != name.lower():
            issues.append("nome com maiúscula, acento ou espaço")
        for folder in rel.split("/")[:-1]:
            if has_accent_or_space(folder) or folder != folder.lower():
                issues.append("pasta `%s` com maiúscula/acento/espaço" % folder)
    rx = cfg.get("project_name_regex")
    if rx and rules.get("project_name_regex", "warn") != "off" and not re.match(rx, name):
        issues.append("nome fora de project_name_regex (%s)" % rx)
    return issues


def theme_of(rep):
    rj = rep / "definition" / "report.json"
    if not rj.exists():
        return {"theme": "?"}
    j = load_json_file(rj)
    tc = j.get("themeCollection", {})
    ct = tc.get("customTheme", {})
    bt = tc.get("baseTheme", {})
    info = {"base": bt.get("name"), "custom": ct.get("name"), "custom_type": ct.get("type")}
    if ct.get("name"):
        for f in rep.rglob(ct["name"]):
            try:
                info["custom_internal"] = load_json_file(f).get("name")
            except Exception as e:
                info["custom_internal"] = "erro: %s" % e
            break
        else:
            info["custom_internal"] = None
    return info


def logical_ids(root):
    ids = defaultdict(list)
    for p in root.rglob(".platform"):
        try:
            j = load_json_file(p)
            ids[j["config"]["logicalId"]].append(p.parent.relative_to(root).as_posix())
        except Exception as e:
            ids["ERRO %s" % e].append(str(p))
    return {k: v for k, v in ids.items() if len(v) > 1}


def audit(root, cfg):
    exclude = set(cfg.get("exclude_dirs") or [])
    out = {"reports": {}, "models": {}, "dup_logical_ids": logical_ids(root)}
    proj_dirs = []
    for rep in sorted(root.rglob("*.Report")):
        rel = rep.relative_to(root).as_posix()
        if rel.split("/")[0] in exclude:
            continue
        proj_dirs.append(rep)
        name = rep.name[:-len(".Report")]
        pbir = rep / "definition.pbir"
        mref = re.search(r'"path"\s*:\s*"([^"]+)"', read_text(pbir)) if pbir.exists() else None
        out["reports"][name] = {
            "path": rel[:-len(".Report")],
            "model": (pathlib.PurePosixPath(mref.group(1)).name[:-len(".SemanticModel")]
                      if mref else None),
            "has_pbip": (rep.parent / ("%s.pbip" % name)).exists(),
            "naming": naming(rel[:-len(".Report")], cfg),
            "theme": theme_of(rep),
        }
    for sm in sorted(root.rglob("*.SemanticModel")):
        rel = sm.relative_to(root).as_posix()
        if rel.split("/")[0] in exclude:
            continue
        proj_dirs.append(sm)
        r = check_model(sm, cfg)
        out["models"][sm.name[:-len(".SemanticModel")]] = {
            "path": rel, "checks": dict(r.checks), "severity": r.severity}
    out["bom"], out["ctrl"] = check_text_files(proj_dirs, root)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Verificador de convenções de modelo, PQ e projeto PBIP.")
    ap.add_argument("root", help="arquivo .pbip ou pasta raiz a varrer")
    ap.add_argument("--out", required=True, help="JSON de saída")
    ap.add_argument("--config", help="JSON mesclado sobre o audit-config.default.json")
    args = ap.parse_args(argv)
    root = pathlib.Path(args.root).resolve()
    if root.is_file():
        root = root.parent
    if not root.is_dir():
        raise SystemExit("Pasta não encontrada: %s" % root)
    out = audit(root, load_config(args.config))
    pathlib.Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n",
                                      encoding="utf-8")
    print("%d relatório(s), %d modelo(s) -> %s" % (len(out["reports"]), len(out["models"]), args.out))


if __name__ == "__main__":
    main()
