# -*- coding: utf-8 -*-
"""Escreve os arquivos de projeto da galeria que não dependem dos visuais.

Gera `visual_gallery.pbip`, os `.platform`, `definition.pbir`, `report.json`
(registro do tema e dos SVGs/ícones), `version.json` e os bookmarks.
O tema (`default_theme.json`) e o tema base (`CY26SU05.json`) são copiados
de `plugins/pbi-forge/` quando faltam. Os `logicalId` são determinísticos
(uuid5), então regerar não muda o vínculo.

Idempotente: não sobrescreve o que existe (`--force` regera).
"""
import json
import shutil
import sys
import uuid

from gallery_config import PAGES, REPO, REPORT, SEMANTIC, SHOWCASE

NAME = "visual_gallery"
NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "pbi-forge/visual_gallery/logical-id")
PLUGIN = REPO / "plugins" / "pbi-forge"
BLANK = PLUGIN / "templates" / "blank-report" / "blank_report.Report"

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
VERSIONS = {"visual": "2.9.0", "report": "3.3.0", "page": "2.3.1"}
ICONS = ["icon_list.svg", "icon_arrow.svg", "icon_clock.svg", "icon_check.svg",
         "icon_x.svg", "gallery_placeholder_image.svg"]

# bookmarks da página Alternância de visões
ALT_PAGE = "d89ae5f125fcb326ad9c"
GROUP_REGION = "2b6b8e086d377824245d"
GROUP_CATEGORY = "c2ca3ba1ed4e32c62851"
BOOKMARKS = [
    ("f1e9e334d2c40e073319", "Por Região", False),
    ("bf7de2ddd99553ec9031", "Por Categoria", True),
]
BOOKMARK_GROUP = "d7e9767005f949a11103"


def dump(path, data, force):
    if path.exists() and not force:
        print("mantido (já existe):", path.relative_to(SHOWCASE))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
    print("gerado:", path.relative_to(SHOWCASE))


def copy(src, dest, force):
    if dest.exists() and not force:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)
    print("copiado:", dest.relative_to(SHOWCASE))


def platform(kind):
    return {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": kind, "displayName": NAME},
        "config": {"version": "2.0",
                   "logicalId": str(uuid.uuid5(NAMESPACE, kind))},
    }


def literal(value):
    return {"expr": {"Literal": {"Value": value}}}


def report_json():
    at_import = dict(VERSIONS)
    items = [{"name": "default_theme.json", "path": "default_theme.json",
              "type": "CustomTheme"}]
    items += [{"name": p["svg"], "path": p["svg"], "type": "Image"}
              for p in PAGES if p.get("svg")]
    items += [{"name": n, "path": n, "type": "Image"} for n in ICONS]
    return {
        "$schema": f"{SCHEMA}/item/report/definition/report/3.3.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY26SU05", "reportVersionAtImport": at_import,
                          "type": "SharedResources"},
            "customTheme": {"name": "default_theme.json",
                            "reportVersionAtImport": at_import,
                            "type": "RegisteredResources"},
        },
        "objects": {"section": [{"properties": {
            "verticalAlignment": literal("'Top'")}}]},
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY26SU05", "path": "BaseThemes/CY26SU05.json",
                        "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": items},
        ],
        "settings": {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": "AllowSummarized",
            "defaultDrillFilterOtherVisuals": True,
            "allowChangeFilterTypes": True,
            "useEnhancedTooltips": True,
            "useDefaultAggregateDisplayName": True,
        },
    }


def bookmark(name, display, hide_region):
    return {
        "$schema": f"{SCHEMA}/item/report/definition/bookmark/2.1.0/schema.json",
        "displayName": display,
        "name": name,
        "options": {
            "applyOnlyToTargetVisuals": True,
            "targetVisualNames": [GROUP_REGION, GROUP_CATEGORY],
            "suppressActiveSection": True,
            "suppressData": True,
        },
        "explorationState": {
            "version": "1.11",
            "activeSection": ALT_PAGE,
            "sections": {ALT_PAGE: {
                "visualContainers": {},  # propriedade obrigatória, mesmo vazia
                "visualContainerGroups": {
                    GROUP_REGION: {"isHidden": hide_region},
                    GROUP_CATEGORY: {"isHidden": not hide_region},
                },
            }},
        },
    }


def main():
    force = "--force" in sys.argv
    dump(SHOWCASE / f"{NAME}.pbip", {
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }, force)
    dump(REPORT / ".platform", platform("Report"), force)
    dump(SEMANTIC / ".platform", platform("SemanticModel"), force)
    dump(REPORT / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
    }, force)
    dump(REPORT / "definition" / "report.json", report_json(), force)
    dump(REPORT / "definition" / "version.json", {
        "$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
        "version": "2.0.0",
    }, force)
    bookmarks = REPORT / "definition" / "bookmarks"
    dump(bookmarks / "bookmarks.json", {
        "$schema": f"{SCHEMA}/item/report/definition/bookmarksMetadata/1.0.0/schema.json",
        "items": [{"name": BOOKMARK_GROUP, "displayName": "visões",
                   "children": [b[0] for b in BOOKMARKS]}],
    }, force)
    for name, display, hide_region in BOOKMARKS:
        dump(bookmarks / f"{name}.bookmark.json",
             bookmark(name, display, hide_region), force)
    resources = REPORT / "StaticResources"
    copy(PLUGIN / "themes" / "default_theme.json",
         resources / "RegisteredResources" / "default_theme.json", force)
    copy(BLANK / "StaticResources" / "SharedResources" / "BaseThemes" / "CY26SU05.json",
         resources / "SharedResources" / "BaseThemes" / "CY26SU05.json", force)


if __name__ == "__main__":
    main()
