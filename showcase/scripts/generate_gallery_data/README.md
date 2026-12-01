# generate_gallery_data

Escreve em TMDL as tabelas de dados sintéticos do modelo `visual_gallery.SemanticModel`:
`dim_date`, `dim_product`, `dim_region`, `dim_location` e `fact_sales`. Cada tabela leva uma
partição M com `#table(...)` de linhas literais: **sem fonte externa, sem credencial, sem
atualização**.

```bash
python generate_gallery_data.py
```

- Saída determinística: mesma execução, mesmo resultado. Sazonalidade (pico out–dez, repique
  mar–mai) e crescimento de 16% em 2026 sobre 2025 vêm de constantes no topo do arquivo.
- `lineageTag` determinístico por `uuid5(NAMESPACE, "tabela/coluna")`: regerar não suja o diff.
- As tabelas `measure`, `product_selector` (grupo de cálculo), `sup_dimension` (field parameter) e o
  `relationships.tmdl` são mantidos à mão; o script não mexe neles.
- Domínio genérico: categorias de produto, cinco regiões e quinze cidades com latitude/longitude.

Depois de regenerar, reabra o projeto e atualize no Desktop.
