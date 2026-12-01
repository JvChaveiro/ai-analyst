#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gera as tabelas de dados sintéticos do modelo do visual_gallery.

Escreve os arquivos TMDL das tabelas de dados (dim_date, dim_product,
dim_region, dim_location e fact_sales) do modelo semântico da galeria de visuais, com
partições M `#table(...)` de linhas literais — sem fonte externa, sem
credenciais e sem refresh. Os valores são determinísticos (mesma saída em
toda execução), com sazonalidade de varejo (pico out–dez e repique mar–mai)
e crescimento de ~16% em 2026 sobre 2025.

Uso:
    python generate_gallery_data.py

As tabelas `measure`, `product_selector`, `sup_dimension` e `relationships.tmdl`
são mantidas à mão — este script
não mexe nelas.
"""

import math
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]  # raiz do repositório
TABLES_DIR = (
    REPO_ROOT
    / "showcase"
    / "visual_gallery.SemanticModel"
    / "definition"
    / "tables"
)

NAMESPACE = uuid.uuid5(uuid.NAMESPACE_URL, "pbi-forge/visual_gallery")

MESES = ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun",
         "Jul", "Ago", "Set", "Out", "Nov", "Dez"]
ANOS = [2025, 2026]

# (nome, peso de quantidade, preço unitário)
CATEGORIAS = [
    ("Eletrônicos", 30, 1450.0),
    ("Alimentos", 22, 980.0),
    ("Vestuário", 18, 310.0),
    ("Casa e Jardim", 14, 4200.0),
    ("Esportes", 9, 1120.0),
    ("Brinquedos", 7, 2600.0),
]

# (nome, peso de quantidade)
REGIOES = [
    ("Centro-Oeste", 32),
    ("Sudeste", 24),
    ("Oeste", 20),
    ("Nordeste", 14),
    ("Sudoeste", 10),
]

# (cidade, estado, region_sk 1-based, latitude, longitude, peso de quantidade)
# Pesos por região somam o peso da região em REGIOES.
CIDADES = [
    ("Chicago", "IL", 1, 41.8781, -87.6298, 14),
    ("Kansas City", "MO", 1, 39.0997, -94.5786, 10),
    ("Minneapolis", "MN", 1, 44.9778, -93.2650, 8),
    ("Atlanta", "GA", 2, 33.7490, -84.3880, 9),
    ("Miami", "FL", 2, 25.7617, -80.1918, 8),
    ("Charlotte", "NC", 2, 35.2271, -80.8431, 7),
    ("Seattle", "WA", 3, 47.6062, -122.3321, 8),
    ("Portland", "OR", 3, 45.5152, -122.6784, 7),
    ("San Francisco", "CA", 3, 37.7749, -122.4194, 5),
    ("Boston", "MA", 4, 42.3601, -71.0589, 6),
    ("New York", "NY", 4, 40.7128, -74.0060, 5),
    ("Philadelphia", "PA", 4, 39.9526, -75.1652, 3),
    ("Phoenix", "AZ", 5, 33.4484, -112.0740, 4),
    ("Dallas", "TX", 5, 32.7767, -96.7970, 3),
    ("Denver", "CO", 5, 39.7392, -104.9903, 3),
]


def tag(*parts: str) -> str:
    """lineageTag determinístico por caminho lógico (tabela/coluna)."""
    return str(uuid.uuid5(NAMESPACE, "/".join(parts)))


def noise(*seeds: float) -> float:
    """Pseudo-ruído determinístico em [0, 1)."""
    x = math.sin(sum(s * (i + 1) * 12.9898 for i, s in enumerate(seeds))) * 43758.5453
    return x - math.floor(x)


def sazonalidade(mes: int) -> float:
    """Pico de fim de ano (out–dez) e repique em mar–mai."""
    pico = 0.85 * math.exp(-((mes - 11) ** 2) / 4.5)
    repique = 0.35 * math.exp(-((mes - 4) ** 2) / 5.0)
    return 1.0 + pico + repique


def linhas_fato():
    rows = []
    for ano in ANOS:
        fator_ano = 1.0 if ano == 2025 else 1.16
        for mes in range(1, 13):
            for ci, (_categoria, peso_c, preco) in enumerate(CATEGORIAS, start=1):
                for mi, (_cidade, _estado, ri, _lat, _lng, peso_m) in enumerate(
                        CIDADES, start=1):
                    base = peso_c * peso_m * 55.0
                    ruido_v = 0.85 + 0.30 * noise(ano, mes, ci, mi)
                    volume = base * sazonalidade(mes) * fator_ano * ruido_v
                    ruido_p = 0.95 + 0.13 * noise(ci, mi, mes, ano)
                    faturamento = volume * preco * ruido_p
                    custo = faturamento * (0.62 + 0.10 * noise(mi, ci, ano, mes))
                    # meta mais estável que o realizado (metade da sazonalidade)
                    meta = (
                        base
                        * (1.0 + (sazonalidade(mes) - 1.0) * 0.5)
                        * fator_ano
                        * preco
                        * 1.02
                    )
                    rows.append(
                        (
                            f"#date({ano},{mes},1)",
                            ci,
                            ri,
                            mi,
                            int(round(volume)),
                            round(faturamento, 2),
                            round(custo, 2),
                            round(meta, 2),
                        )
                    )
    return rows


def m_partition(nome: str, query_group: str, colunas, linhas, tipos) -> str:
    """Monta o bloco de partição M com #table de linhas literais."""
    cols = ", ".join(f'"{c}"' for c in colunas)
    body = ",\n".join(
        "\t\t\t\t            {" + ", ".join(str(v) for v in linha) + "}"
        for linha in linhas
    )
    tipos_m = ", ".join("{" + f'"{c}", {t}' + "}" for c, t in tipos)
    return (
        f"\tpartition {nome} = m\n"
        "\t\tmode: import\n"
        f"\t\tqueryGroup: {query_group}\n"
        "\t\tsource =\n"
        "\t\t\t\tlet\n"
        "\t\t\t\t    Source = #table(\n"
        f"\t\t\t\t        {{{cols}}},\n"
        "\t\t\t\t        {\n"
        f"{body}\n"
        "\t\t\t\t        }\n"
        "\t\t\t\t    ),\n"
        f"\t\t\t\t    Tipos = Table.TransformColumnTypes(Source, {{{tipos_m}}})\n"
        "\t\t\t\tin\n"
        "\t\t\t\t    Tipos\n"
    )


def coluna(tabela, nome, data_type, source=None, extras=()):
    lines = [f"\tcolumn {nome}", f"\t\tdataType: {data_type}"]
    lines += list(extras)
    lines += [
        f"\t\tlineageTag: {tag(tabela, nome)}",
        f"\t\tsourceColumn: {source or nome}",
        "",
        "\t\tannotation SummarizationSetBy = Automatic",
        "",
    ]
    return "\n".join(lines)


def dim_date() -> str:
    linhas = []
    for ano in ANOS:
        for mes in range(1, 13):
            linhas.append(
                (
                    f"#date({ano},{mes},1)",
                    ano,
                    mes,
                    f'"{MESES[mes - 1]}"',
                    f'"T{(mes - 1) // 3 + 1}"',
                )
            )
    partes = [
        "table dim_date",
        f"\tlineageTag: {tag('dim_date')}",
        "",
        coluna("dim_date", "date", "dateTime",
               extras=["\t\tformatString: dd/MM/yyyy", "\t\tsummarizeBy: none"]),
        coluna("dim_date", "year", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none"]),
        coluna("dim_date", "month_num", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("dim_date", "month_name", "string",
               extras=["\t\tsummarizeBy: none", "\t\tsortByColumn: month_num"]),
        coluna("dim_date", "quarter", "string",
               extras=["\t\tsummarizeBy: none"]),
        m_partition(
            "dim_date",
            "Dimension",
            ["date", "year", "month_num", "month_name", "quarter"],
            linhas,
            [("date", "type date"), ("year", "Int64.Type"),
             ("month_num", "Int64.Type"), ("month_name", "type text"),
             ("quarter", "type text")],
        ),
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(partes)


def dim_simples(nome_tabela: str, sk: str, campo: str, valores) -> str:
    linhas = [(i, f'"{v}"') for i, v in enumerate(valores, start=1)]
    partes = [
        f"table {nome_tabela}",
        f"\tlineageTag: {tag(nome_tabela)}",
        "",
        coluna(nome_tabela, sk, "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna(nome_tabela, campo, "string", extras=["\t\tsummarizeBy: none"]),
        m_partition(
            nome_tabela,
            "Dimension",
            [sk, campo],
            linhas,
            [(sk, "Int64.Type"), (campo, "type text")],
        ),
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(partes)


def dim_location() -> str:
    linhas = [
        (i, f'"{mun}"', f'"{uf}"', ri, lat, lng)
        for i, (mun, uf, ri, lat, lng, _peso) in enumerate(CIDADES, start=1)
    ]
    partes = [
        "table dim_location",
        f"\tlineageTag: {tag('dim_location')}",
        "",
        coluna("dim_location", "location_sk", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("dim_location", "city", "string",
               extras=["\t\tsummarizeBy: none", "\t\tdataCategory: City"]),
        coluna("dim_location", "state", "string",
               extras=["\t\tsummarizeBy: none",
                       "\t\tdataCategory: StateOrProvince"]),
        coluna("dim_location", "region_sk", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("dim_location", "latitude", "double",
               extras=["\t\tsummarizeBy: none", "\t\tdataCategory: Latitude"]),
        coluna("dim_location", "longitude", "double",
               extras=["\t\tsummarizeBy: none", "\t\tdataCategory: Longitude"]),
        m_partition(
            "dim_location",
            "Dimension",
            ["location_sk", "city", "state", "region_sk",
             "latitude", "longitude"],
            linhas,
            [("location_sk", "Int64.Type"), ("city", "type text"),
             ("state", "type text"), ("region_sk", "Int64.Type"),
             ("latitude", "type number"), ("longitude", "type number")],
        ),
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(partes)


def fact_sales() -> str:
    colunas_fato = ["date", "product_sk", "region_sk", "location_sk",
                    "quantity", "revenue", "cost", "target"]
    partes = [
        "table fact_sales",
        f"\tlineageTag: {tag('fact_sales')}",
        "",
        coluna("fact_sales", "date", "dateTime",
               extras=["\t\tformatString: dd/MM/yyyy", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("fact_sales", "product_sk", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("fact_sales", "region_sk", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("fact_sales", "location_sk", "int64",
               extras=["\t\tformatString: 0", "\t\tsummarizeBy: none",
                       "\t\tisHidden"]),
        coluna("fact_sales", "quantity", "int64",
               extras=["\t\tformatString: #,0", "\t\tsummarizeBy: sum",
                       "\t\tisHidden"]),
        coluna("fact_sales", "revenue", "double",
               extras=["\t\tsummarizeBy: sum", "\t\tisHidden"]),
        coluna("fact_sales", "cost", "double",
               extras=["\t\tsummarizeBy: sum", "\t\tisHidden"]),
        coluna("fact_sales", "target", "double",
               extras=["\t\tsummarizeBy: sum", "\t\tisHidden"]),
        m_partition(
            "fact_sales",
            "Fact",
            colunas_fato,
            linhas_fato(),
            [("date", "type date"), ("product_sk", "Int64.Type"),
             ("region_sk", "Int64.Type"), ("location_sk", "Int64.Type"),
             ("quantity", "Int64.Type"),
             ("revenue", "type number"), ("cost", "type number"),
             ("target", "type number")],
        ),
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(partes)


def main() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    arquivos = {
        "dim_date.tmdl": dim_date(),
        "dim_product.tmdl": dim_simples(
            "dim_product", "product_sk", "category",
            [c for c, _, _ in CATEGORIAS]),
        "dim_region.tmdl": dim_simples(
            "dim_region", "region_sk", "region",
            [r for r, _ in REGIOES]),
        "dim_location.tmdl": dim_location(),
        "fact_sales.tmdl": fact_sales(),
    }
    for nome, conteudo in arquivos.items():
        destino = TABLES_DIR / nome
        destino.write_text(conteudo, encoding="utf-8", newline="\n")
        print(f"gerado: {destino.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
