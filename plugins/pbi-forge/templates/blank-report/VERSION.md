# blank-report — versão do template

Relatório PBIP em branco usado como ponto de partida para criar relatório do zero (relatório em
branco + o Claude cria e formata os visuais com o `default_theme`). **Não editar no lugar** —
copiar para fora do plugin e trabalhar na cópia.

## Por que versionar

Arquivo criado numa versão do Power BI Desktop dá incompatibilidade com componentes copiados de
versões mais novas. O template precisa acompanhar o Desktop em uso.

## Versão atual

| Item | Valor |
|---|---|
| Desktop que gerou | não registrado (regerado por edição de arquivo, sem abrir no Desktop) |
| `$schema` do `definition/report.json` | `report/3.3.0` |
| `$schema` dos `page.json` | `page/2.1.0` |
| `version` do `definition.pbir` | `4.0` |
| Tema base (`themeCollection.baseTheme`) | `CY26SU05` |
| Tema personalizado (`themeCollection.customTheme`) | `default_theme.json` (em `StaticResources/RegisteredResources/`) |
| `compatibilityLevel` | `1606` |
| `autodetectRelationships` | `false` |
| `logicalId` (`.Report` e `.SemanticModel`) | GUIDs novos, únicos neste repositório |
| Conferido em | 2026-12 — `⚠ conferir no Desktop` (abrir o relatório em branco; ver `desktop-checks.md`) |

## Depois de copiar

O `logicalId` do `.platform` é o vínculo com o item do Serviço. Copiar a pasta copia o id: antes
de qualquer vínculo, gere ids novos com
`skills/pbip-lifecycle/scripts/new_logical_id.py <pasta.Report> <pasta.SemanticModel>` e confira
com `scan_logical_ids.py <raiz>` que não há duplicado.

## Conferir

```bash
python skills/report-layout/scripts/check_template_version.py <pasta-com-relatórios>
```

Compara três versões — `$schema` do `report.json`, `$schema` dos `page.json` e `version` do
`definition.pbir` — com a mais nova de cada uma nos relatórios. Sai com código 1 e um `AVISO`
quando alguma estiver mais nova que a do template, e com código 2 quando a pasta não existe ou não
tem nenhum `report.json`.

## Recriar

1. Power BI Desktop **atual** → relatório em branco → *Salvar como* PBIP com o nome
   `blank_report`.
2. Substituir os arquivos de `blank_report.pbip`, `blank_report.Report/` e
   `blank_report.SemanticModel/` desta pasta pelos gerados — sem `.pbi/localSettings.json` nem
   `cache.abf`.
3. Reaplicar o tema (`themes/default_theme.json`, registrado como tema personalizado) e salvar de
   novo.
4. Gerar `logicalId` novos, desligar `autodetectRelationships`, atualizar a tabela acima (versão
   do Desktop, `$schema`, `version`, tema base, `compatibilityLevel`, data) e rodar o verificador.
