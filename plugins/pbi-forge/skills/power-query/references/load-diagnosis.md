# Diagnóstico de carga lenta ou travada no Power BI Desktop

Quando a carga trava ("Preparing report", "Schema synchronized" girando), **separar M de SQL antes de
mexer em qualquer consulta**. Quem avalia o Power Query são os contêineres de mashup —
`PBIDesktop` e `msmdsrv` não servem para este diagnóstico.

```powershell
$porta = 3306   # porta do banco: 3306 é MySQL; ajustar para o motor do cliente
Get-Process -Name *Mashup* | ForEach-Object { '{0} pid={1} cpu={2}s' -f $_.Name, $_.Id, [math]::Round($_.CPU,0) }
Get-NetTCPConnection -RemotePort $porta
```

| Contêiner `Microsoft.Mashup.Container.*` | Conexão com o banco | Gargalo |
|---|---|---|
| CPU subindo | **nenhuma** aberta | a transformação em M — o SQL já terminou |
| CPU parada | aberta | rede ou banco |

Com o gargalo em M, procurar primeiro `Table.NestedJoin` + `Table.IsEmpty` por linha e join com outra
consulta do modelo (`power-query-conventions.md` §3).

Se a primeira atualização depois de acrescentar SQL nativo parece parada sem CPU nem conexão, o
Desktop pode estar esperando a aprovação da consulta nativa (`power-query-conventions.md` §10.A).

Registro: 2026-07 · observado, sem reprodução
