# -*- coding: utf-8 -*-
"""Cria page.json + pageNavigator das páginas da galeria e o pages.json.

Idempotente e conservador: NÃO sobrescreve page.json/visual.json que já
existem (o Desktop pode tê-los normalizado) — use --force para regenerar.
O pages.json (ordem + página ativa) é sempre reescrito a partir do config.
"""
import json
import sys

from gallery_config import PAGES, PAGES_DIR, PAGE_WIDTH, lit

PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.7.0/schema.json"
PAGES_META_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json"


def page_json(page):
    doc = {
        "$schema": PAGE_SCHEMA,
        "name": page["id"],
        "displayName": page["name"],
        "displayOption": "FitToWidth",
        "height": page["height"],
        "width": page.get("width", PAGE_WIDTH),
        "objects": {
            "displayArea": [{"properties": {"verticalAlignment": lit("'Top'")}}],
        },
    }
    if page.get("svg"):
        doc["objects"]["background"] = [
            {
                "properties": {
                    "color": {
                        "solid": {
                            "color": {
                                "expr": {"ThemeDataColor": {"ColorId": 0, "Percent": -0.1}}
                            }
                        }
                    },
                    "image": {
                        "image": {
                            "name": lit(f"'{page['svg']}'"),
                            "url": {
                                "expr": {
                                    "ResourcePackageItem": {
                                        "PackageName": "RegisteredResources",
                                        "PackageType": 1,
                                        "ItemName": page["svg"],
                                    }
                                }
                            },
                            "scaling": lit("'Fit'"),
                        }
                    },
                    "transparency": lit("0D"),
                }
            }
        ]
    if page.get("page_type") == "Tooltip":
        doc["type"] = "Tooltip"
        doc["displayOption"] = "ActualSize"
    if page.get("hidden"):
        doc["visibility"] = "HiddenInViewMode"
    return doc


def nav_json(nav_id):
    return {
        "$schema": VISUAL_SCHEMA,
        "name": nav_id,
        "position": {"x": 24, "y": 101, "z": 6000, "height": 56, "width": 1352, "tabOrder": 0},
        "visual": {"visualType": "pageNavigator", "drillFilterOtherVisuals": True},
        "howCreated": "InsertVisualButton",
    }


def dump(path, data, force):
    if path.exists() and not force:
        print("mantido (já existe):", path.relative_to(PAGES_DIR))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
    print("gerado:", path.relative_to(PAGES_DIR))


def main():
    force = "--force" in sys.argv
    for page in PAGES:
        dump(PAGES_DIR / page["id"] / "page.json", page_json(page), force)
        if page.get("nav"):
            dump(PAGES_DIR / page["id"] / "visuals" / page["nav"] / "visual.json",
                 nav_json(page["nav"]), force)
    meta = {
        "$schema": PAGES_META_SCHEMA,
        "pageOrder": [p["id"] for p in PAGES],
        "activePageName": PAGES[0]["id"],
    }
    (PAGES_DIR / "pages.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8", newline="\n")
    print("reescrito: pages.json")


if __name__ == "__main__":
    main()
