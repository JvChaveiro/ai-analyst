# Plugin pbi-forge — núcleo de regras (Power BI)
- Trabalho em Power Query, modelo, DAX, relatório PBIP/PBIR, documentação ou ciclo de vida de projeto segue as skills `pbi-forge:power-query`, `semantic-model`, `report-inspector`, `report-layout`, `report-mockup`, `report-visuals`, `report-docs`, `pbip-lifecycle` e `table-usage`. Tema: `/pbi-forge:theme-update`.
- Precedência: convenção do cliente (`clients/<nome>/NOTES.md`) prevalece sobre seção marcada `> **Estilo da casa**` (índice em `conventions/house-style.md`); fato da ferramenta, sem selo, não tem exceção por cliente.
- Antes de editar arquivo de um projeto PBIP, confirmar que o Desktop não o tem aberto (ou que está salvo): o Desktop regrava o arquivo com o que tem em memória.
- Para mudar modelo ou relatório, editar os arquivos (`.tmdl`, `visual.json`); o MCP `powerbi-modeling` é só para leitura (DAX de conferência), sem reload nem refresh.
- Schema de PBIR e de tema não barra propriedade nem enum inventado: confirmar no Desktop. `powerbi-report-author validate` é diferencial: comparar diagnósticos antes e depois.
- JSON de PBIR se edita por parse/serialize ou por substituição de texto exata, nunca por regex.
- Depois de gerar arquivo por script, varrer caractere de controle (`< 0x20` fora de TAB/LF/CR): um `\b` invisível impede o Desktop de abrir o projeto. Barra invertida: nunca por heredoc nem por template de `re.sub`.
- Descobriu armadilha de Power BI, ou o humano corrigiu um fato de ferramenta: propor `/pbi-forge:lesson` em vez de gravar na memória local.
