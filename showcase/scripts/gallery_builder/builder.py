# -*- coding: utf-8 -*-
"""Biblioteca do gerador de visuais da galeria.

Dois modos de construção a partir dos templates das da skill `report-visuals`
(fonte única do estilo da casa):

- **wells** (`build_wells`): para gráficos — troca posição/id, reconstrói
  `queryState`/`sortDefinition` com os campos do modelo sintético (medidas
  na tabela `measure`) e injeta título/subtítulo.
- **tokens** (`build_tokens`): para visuais dirigidos por token (cartões,
  slicers, botões, textbox, imagem) — substituição direta de `<TOKEN>`s no
  texto do template, com validação de parse e hook de pós-edição.

Saída sempre UTF-8 SEM BOM.
"""
import json
import re

from gallery_config import PAGES_DIR, REPO, lit

TEMPLATES = (REPO / "plugins" / "pbi-forge" / "skills" / "report-visuals"
             / "templates")
Y2_SENTINEL = "%%Y2_QR%%"


# --- campos -----------------------------------------------------------------

def col(entity, prop, display=None, active=False):
    p = {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}},
                             "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    if active:
        p["active"] = True
    return p


def meas(prop, display=None):
    p = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": "measure"}},
                              "Property": prop}},
        "queryRef": f"measure.{prop}",
        "nativeQueryRef": prop,
    }
    if display:
        p["displayName"] = display
    return p


def sort_by(projection, direction):
    return {"sort": [{"field": projection["field"], "direction": direction}],
            "isDefaultSort": True}


# --- templates ----------------------------------------------------------------

def template_path(skill, template="visual.json"):
    """`skill` é a pasta do visual em report-visuals/templates/ (ex.: `bar-chart`)."""
    return TEMPLATES / skill / template


def load_template(skill, template="visual.json", tokens=None):
    """Carrega template com tokens neutralizados (para o modo wells).

    `tokens` são substituídos ANTES da neutralização — para templates com
    literais próprios (ex.: zoom/centro do mapa) que o modo wells não cobre.
    """
    text = template_path(skill, template).read_text(encoding="utf-8-sig")
    for token, valor in (tokens or {}).items():
        text = text.replace(f"<{token}>", str(valor))
    text = text.replace("Sum(<ENTITY_NAME>.<Y2_PROPERTY>)", Y2_SENTINEL)
    text = re.sub(r"<(VISUAL_(X|Y|HEIGHT|WIDTH)|POSITION_(X|Y|Z|WIDTH|HEIGHT)|X|Y|Z|WIDTH|HEIGHT|TAB_ORDER)>", "0", text)
    text = re.sub(r"<[A-Z0-9_]+>", "T", text)
    doc = json.loads(text)
    if doc.get("parentGroupName") == "T":
        doc.pop("parentGroupName")
    return doc


def _replace_sentinel(node, value):
    if isinstance(node, dict):
        return {k: _replace_sentinel(v, value) for k, v in node.items()}
    if isinstance(node, list):
        return [_replace_sentinel(v, value) for v in node]
    return value if node == Y2_SENTINEL else node


def _write(page_id, visual_id, doc, force=False):
    dest = PAGES_DIR / page_id / "visuals" / visual_id / "visual.json"
    if dest.exists() and not force:
        print("mantido (já existe):", dest.relative_to(PAGES_DIR))
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
    print("gerado:", dest.relative_to(PAGES_DIR))
    return True


# --- modo wells (gráficos) ----------------------------------------------------

def build_wells(spec, force=False):
    doc = load_template(spec["skill"], spec.get("template", "visual.json"),
                        spec.get("tokens"))
    x, y, w, h = spec["pos"]
    doc["name"] = spec["id"]
    doc["position"] = {"x": x, "y": y, "z": spec.get("z", 1000),
                       "height": h, "width": w, "tabOrder": spec.get("tab", 0)}
    visual = doc["visual"]
    visual["query"]["queryState"] = {
        well: {"projections": projs}
        for well, projs in spec["wells"].items() if projs
    }
    if visual.get("visualType") == "tableEx":
        # Em tableEx a projeção não leva `active` (é chave de nível de drill): com ela o
        # Desktop trata as colunas como níveis e esconde os valores.
        # Ver report-visuals/references/table-visual.md.
        for w in visual["query"]["queryState"].values():
            for p in w["projections"]:
                p.pop("active", None)
    if spec.get("sort"):
        visual["query"]["sortDefinition"] = spec["sort"]
    else:
        visual["query"].pop("sortDefinition", None)

    vco = visual.setdefault("visualContainerObjects", {})
    if spec.get("title"):
        vco.setdefault("title", [{"properties": {}}])
        vco["title"][0]["properties"]["text"] = lit(f"'{spec['title']}'")
    if spec.get("subtitle"):
        vco.setdefault("subTitle", [{"properties": {}}])
        sub = vco["subTitle"][0]["properties"]
        sub["show"] = lit("true")
        sub["text"] = lit(f"'{spec['subtitle']}'")
    if spec.get("labels_off"):
        labels = visual.setdefault("objects", {}).setdefault(
            "labels", [{"properties": {}}])
        visual["objects"]["labels"][0]["properties"]["show"] = lit("false")
    if spec.get("y2"):
        doc = _replace_sentinel(doc, f"measure.{spec['y2']}")
    if spec.get("parent"):
        doc["parentGroupName"] = spec["parent"]
    if spec.get("post"):
        doc = spec["post"](doc) or doc

    return _write(spec["page"], spec["id"], doc, force)


# --- grupo de visuais -----------------------------------------------------------

VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"


def build_group(spec, force=False):
    """Cria um grupo de visuais (visualGroup) — filhos usam parent=<id>."""
    x, y, w, h = spec["pos"]
    doc = {
        "$schema": VISUAL_SCHEMA,
        "name": spec["id"],
        "position": {"x": x, "y": y, "z": spec.get("z", 1000),
                     "height": h, "width": w, "tabOrder": spec.get("tab", 0)},
        "visualGroup": {"displayName": spec["title"], "groupMode": "ScaleMode"},
    }
    if spec.get("hidden"):
        doc["isHidden"] = True
    return _write(spec["page"], spec["id"], doc, force)


# --- modo tokens (cartões, slicers, botões, textbox, imagem...) ----------------

def build_tokens(spec, force=False):
    text = template_path(spec["skill"], spec.get("template", "visual.json")).read_text(
        encoding="utf-8-sig")
    tokens = dict(spec["tokens"])
    tokens.setdefault("PARENT_GROUP_NAME", "__NO_GROUP__")
    for token, valor in tokens.items():
        text = text.replace(f"<{token}>", str(valor))
    restante = re.findall(r"<([A-Z0-9_]+)>", text)
    if restante:
        raise ValueError(f"{spec['id']}: tokens sem valor: {restante}")
    doc = json.loads(text)
    if doc.get("parentGroupName") == "__NO_GROUP__":
        doc.pop("parentGroupName")
    doc["name"] = spec["id"]
    if spec.get("post"):
        doc = spec["post"](doc) or doc
    return _write(spec["page"], spec["id"], doc, force)
