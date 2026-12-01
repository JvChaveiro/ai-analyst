# -*- coding: utf-8 -*-
"""Escreve as visualInteractions (NoFilter) das páginas Filtros e Alternância.

Regra (pbip-conventions.md §12): slicer que deve filtrar só um visual recebe
NoFilter para todos os demais visuais de dados da página; o mesmo vale para
field parameter, seletor de grupo de cálculo e bookmark navigator.

Idempotente: substitui a chave visualInteractions inteira do page.json.
"""
import json

from gallery_config import PAGES_DIR

FILTROS = "8dfe6bc80c17da1ccee7"
ALTERNANCIA = "d89ae5f125fcb326ad9c"

# página Filtros — cada slicer filtra só o gráfico da sua fileira
SL_DROP, SL_LIST = "222c44857d961259d253", "f2d89b9ffc34e9ef5926"
SL_ADV, SL_DATES = "19b6cc811cd6ab297a9c", "22f4d6c688be8bdf30be"
CH1, CH2, CH3 = "c1b8ce6c02f47f7b6079", "ac83412588a96ea0d20b", "b21cc14bae2dbe191bc8"
FILTROS_DATA = [SL_DROP, SL_LIST, SL_ADV, SL_DATES, CH1, CH2, CH3]
FILTROS_ALVOS = {SL_DROP: CH1, SL_LIST: CH1, SL_ADV: CH2, SL_DATES: CH3}

# página Alternância — cada seletor controla só o gráfico do seu grupo
FP_SLICER, FP_CHART = "c653ea7112ff3f69467e", "63f74c49ac797724cb6a"
CG_SLICER, CG_CHART = "ca192d250bee296bc67d", "b57d120eb0a65d9576e1"
BM_NAV = "a9febd91fcd072d1b738"
CH_A, CH_B = "517e1ef4fa13faa9ce22", "24d269cf0a1228941a8f"
ALT_DATA = [FP_SLICER, FP_CHART, CG_SLICER, CG_CHART, CH_A, CH_B, BM_NAV]
ALT_ALVOS = {FP_SLICER: FP_CHART, CG_SLICER: CG_CHART, BM_NAV: None}


def no_filter_matrix(visuais, alvos):
    inter = []
    for origem, alvo in alvos.items():
        for destino in visuais:
            if destino in (origem, alvo):
                continue
            inter.append({"source": origem, "target": destino, "type": "NoFilter"})
    return inter


def aplicar(page_id, interacoes):
    caminho = PAGES_DIR / page_id / "page.json"
    doc = json.loads(caminho.read_text(encoding="utf-8"))
    doc["visualInteractions"] = interacoes
    caminho.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n",
                       encoding="utf-8", newline="\n")
    print(f"{caminho.parent.name}: {len(interacoes)} interações NoFilter")


def main():
    aplicar(FILTROS, no_filter_matrix(FILTROS_DATA, FILTROS_ALVOS))
    aplicar(ALTERNANCIA, no_filter_matrix(ALT_DATA, ALT_ALVOS))


if __name__ == "__main__":
    main()
