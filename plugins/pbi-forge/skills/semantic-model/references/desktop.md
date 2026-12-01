# Power BI Desktop + MCP de leitura: o que engana

Comportamentos do Desktop e do MCP `powerbi-modeling` que não dão mensagem clara. Regra de fundo:
**edita-se o arquivo; o MCP só lê** (ver §8 e `MAINTENANCE.md`, "MCP só para leitura").

## 1. Modelo vivo × TMDL divergem em silêncio

Objeto criado pelo MCP fica só na sessão do Desktop; objeto escrito no `.tmdl` só entra no Desktop
quando ele recarrega o disco. Uma coluna criada pelos dois caminhos com textos diferentes (com e sem
acento) fez um `IN {...}` casar com zero linhas, sem erro. É o motivo da regra "MCP só leitura": uma
fonte da verdade só, o disco.

Registro: 2026-07 · observado, sem reprodução

## 2. Como a mudança no disco entra no Desktop

| Caminho | `.Report` | TMDL |
|---|---|---|
| `powerbi-desktop reload` (Desktop Bridge) | aplica | **não aplica**, inclusive medida nova |
| Botão de **mudanças externas** do Desktop | aplica | **aplica** |
| Fechar e reabrir o `.pbip` | aplica | aplica |

Medida nova escrita só no `.tmdl` e "aplicada" por `reload` não existe no modelo vivo: o visual
mostra *"Something's wrong with one or more fields"*.

O botão vale para o relatório inteiro, não só para o modelo. Com o projeto salvo antes da edição e o
Desktop aberto, entraram pelo botão e sobreviveram ao save seguinte: medida nova no `.tmdl`, visual
excluído (pasta apagada), `displayName` de colunas de tabela e troca da medida de uma coluna no
`visual.json`. O que não funciona é salvar no Desktop **antes** de aplicar: ele regrava o disco com o
que tem em memória.

**Com o Desktop aberto, editar o disco regrava de volta.** Sintoma: a edição feita no disco some.
Causa: ao salvar, o Desktop regrava os arquivos com o que tem em memória. Correção: editar com o
Desktop fechado, ou com o projeto salvo antes; aplicar pelo botão de mudanças externas e **só depois**
salvar.

Registro: 2026-10 · testado no Desktop (2.157.1354.0, 26.08)

**Exceção: o layout do *Model view*** (`diagramLayout.json`, na raiz do `.SemanticModel`). O botão
de mudanças externas não o aplica: gravado no disco com o Desktop aberto, as tabelas do diagrama não
se mexem. Fechar o Desktop **sem salvar** (o save regrava o layout que está em memória) e reabrir o
projeto. Projeto sem o arquivo abre com as tabelas arrumadas pelo Desktop.

Registro: 2026-11 · testado no Desktop (2.157.1354.0, 26.08)

## 3. Abrir o projeto não traz dado novo

O Desktop abre o PBIP a partir do cache local (`.pbi/cache.abf`), com o dado do último refresh, sem
rodar as consultas. Duas consequências:

- medir logo depois de abrir mede dado velho: comparar "antes × depois" contra o cache acusa como
  efeito da mudança o que é dado novo na origem;
- tabela cuja consulta mudou, tabela nova e tabela renomeada voltam **vazias**, com a faixa
  *"Some of the tables have incomplete or no data"*. Só o **Refresh now** do Desktop resolve (é o
  humano quem clica); conferir depois por `COUNTROWS`.

Registro: 2026-08 · observado, sem reprodução

### 3.A. Tipo de coluna mudou no TMDL: o cache impede a abertura

Trocar o `dataType` de uma coluna direto no TMDL (ex.: `string` → `int64`, comum ao copiar uma
mudança feita no Desktop do painel irmão) deixa o `cache.abf` com o dado no tipo antigo. O projeto
**não abre**: *"Datatype conversion failed for [Table: '', Column: '', Value: 'Sim']. (<tabela>;
<coluna>)"*; a mensagem não fala do cache. Com o Desktop fechado, tirar o `.pbi/cache.abf` (mover para
fora, não apagar), abrir o projeto, que sobe sem dado, e dar **Refresh now**. O `cache.abf` é ignorado
pelo git; nada a commitar.

Registro: 2026-10 · testado no Desktop (2.157.1354.0, 26.08)

## 4. Refresh que falha corrompe a sessão

Depois de um refresh com erro de commit, qualquer operação seguinte pode responder
*"Model object-map is not consistent with the metadata-object graph"* ou *"A versão base não deverá
ser negativa"*. Reconectar não resolve: o humano fecha o Desktop **sem salvar** e reabre.

Registro: 2026-07 · observado, sem reprodução

## 5. O que o save do Desktop muda sozinho

- **`compatibilityLevel`** sobe (1567 e 1600 → 1606). Projetos em 1567 e 1600 não abriram até subir.
  É esperado: vai no commit.
- **`cultures/*.tmdl`**: o save poda sinônimos obsoletos e sugestões de Q&A, mantém a entrada
  `Generated` do nome antigo de uma medida renomeada até regenerar e, na troca de coluna, **move** o
  sinônimo de Q&A de uma entidade para outra. **Não editar `cultures` à mão**; a mudança do Desktop
  vai no commit.
- **`annotation PBI_ResultType = Exception`** numa tabela é resíduo de uma *preview* com erro; vira
  `Table` sozinho no próximo save depois de um refresh bem-sucedido. Não editar à mão.
- **Medida criada direto no TMDL** é movida para o **fim da tabela** no save (diff de reordenação sem
  mudança real).
- **Pasta `TMDLScripts/`** em `.SemanticModel/`, com rascunhos do editor TMDL, vaza para o commit:
  remover.

Registro: 2026-10 · observado, sem reprodução

## 6. Rename de tabela não renomeia a partição

Depois de renomear uma tabela, a partição continua com o nome antigo até ser renomeada também. Rename
por substituição de texto precisa separar o que é medida, coluna, coluna da consulta SQL/M e texto
exibido: o mesmo nome aparece nos quatro papéis.

Registro: 2026-08 · observado, sem reprodução

## 7. Perguntas de leitura que o DAX responde sem mexer no modelo

- **"E se o relacionamento fosse bidirecional?"** —
  `CALCULATE( <medida>, CROSSFILTER( fato[col], dim[col], BOTH ) )` responde em leitura pura, na
  mesma sessão e no mesmo dado, com o modelo intacto.
- **DAX compara texto sem diferenciar maiúscula:** `"Sem segmento"` e `"Sem Segmento"` contam igual:
  troca só de caixa não se testa por igualdade.
- **Grafia real antes de comparar texto:** `EVALUATE SUMMARIZECOLUMNS( tabela[coluna] )` mostra os
  valores como estão gravados.

Registro: 2026-08 · documentação Microsoft (`CROSSFILTER`); comparação de texto observada, sem
reprodução

---

## 8. MCP de modelagem: só leitura, e as três armadilhas de escrever

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

**Regra:** para mudar modelo ou relatório, **edita-se o arquivo** (`.tmdl`, `visual.json`). O MCP
serve para ler: DAX de conferência, perfil de dado. Não se dispara reload nem refresh pelo MCP. O
humano aplica pelo botão de mudanças externas (ou *Refresh now*, para dado) e o agente confere por DAX
de leitura. O motivo técnico é o de §1: modelo vivo e TMDL divergem em silêncio.

**Exceção documentada: a tabela-sonda.** Para provar a neutralidade de uma mudança de consulta, o MCP
cria uma tabela oculta **só na sessão** e a apaga ao fim; nada vai para o disco. Receita em
`validation-playbook.md` §8.

**O que acontece quando se escreve pelo MCP:**
1. `table_operations Update` com `mExpression` **não aplica** a mudança da partição, sem erro. O
   certo é `partition_operations Update` com `expression`.
2. `database_operations ExportToTmdlFolder` reescreve o `database.tmdl` inteiro (GUID,
   `compatibilityMode`, `language`) e **zera `cultures/en-US.tmdl`** (apaga o `linguisticMetadata` de
   Q&A e Copilot). Editar os `.tmdl` afetados direto, ou revisar o diff inteiro e reverter esses
   arquivos.
3. O cache de consultas do Query Editor (Mashup) é separado do modelo: depois de editar partição pelo
   MCP aparece "pending changes in your queries" e o *Apply* pode derrubar o engine (*"Pipe está
   quebrado"*). Fechar e reabrir o Desktop.
4. Carga de tabela **nova** pelo MCP lê a origem mas falha no commit da transação: só o *Refresh now*
   do Desktop carrega (ver §3).

Registro: 2026-08 · observado, sem reprodução

## 9. Refresh em lote pelo MCP com `success: false`

Refresh de várias tabelas numa transação via `partition_operations` voltou `success: false` com aviso
de "cyclic reference", mas cada tabela reportou sucesso e o dado carregou. Não tratar `success: false`
de lote como falha sem conferir `COUNTROWS`. Como o refresh é humano (§8), o item vale como registro.

Registro: 2026-08 · observado, sem reprodução

## 10. Desktop Bridge (`powerbi-desktop`)

Servidor local dentro do processo do Desktop pelo qual a CLI `powerbi-desktop` (e o agente) recarrega
o PBIP aberto e tira screenshot das páginas, fechando o laço editar → validar → recarregar →
conferir.

- **Versão mínima:** existe a partir do Desktop de junho/2026 (2.155.756.0). É preview, mas ligado
  por padrão; só Windows.
- **Opção:** "Enable external tool access to Power BI Desktop through secure local APIs" (em *Recursos
  em versão preliminar* ou *Segurança*, conforme a versão). Conferir o nome na versão instalada.
- **CLI:** `powerbi-desktop open`, `status` (traz `pid`, `bridgeStatus`, `reportDir`), `reload --pid`,
  `screenshot <page-id> --pid <pid> --output <arquivo>`. Pacote npm
  `@microsoft/powerbi-desktop-bridge-cli`.
- **Conferir:** `powerbi-desktop status` → `bridgeStatus: "connected"`. Sem o Bridge, o `validate`
  estático funciona e o resto é conferência manual.
- **A conexão cai** no meio de capturas longas: cobrir o resto por inspeção de arquivo.
- **`reload` não aplica TMDL** (§2).

Registro: 2026-11 · documentação Microsoft (conferir a opção na doc atual)

## 11. Desktop não abre: DPAPI sem chave mestra em máquina nova

**Sintoma:** "Algo não deu certo" com exceção `Microsoft.Mashup.Host.Document.PlatformDependentOptions`
("O inicializador de tipo ... acionou uma exceção") ao abrir, com ou sem `.pbip`; nem cria
`%LOCALAPPDATA%\Microsoft\Power BI Desktop`. Aparece em máquina ou usuário de domínio novo.

**Causa:** o DPAPI devolve `0x80090345` porque o usuário ainda não tem chave mestra
(`%APPDATA%\Microsoft\Protect\<SID>` vazia). Em domínio, a primeira chave só é criada com backup no
controlador de domínio e credenciais da sessão atualizadas: quem logou sempre fora da rede, com senha
em cache, nunca passou por isso. **Não adianta:** reinstalar ou trocar de versão, VC++, Windows
Update, resetar settings, FIPS, `machine.config`, conector MySQL. Máquina de comparação com conta
local não serve de controle.

**Correção (uma vez por usuário):** conectar à rede corporativa (VPN), bloquear a tela e desbloquear
**digitando a senha** (PIN e Hello não servem), esperar cerca de 1 minuto e abrir o Desktop. Depois
conferir sem VPN. O problema volta a cada ~90 dias (renovação da chave).

**Diagnóstico sem trace do Desktop:** `nltest /dsgetdc:<domínio>`; teste de `ProtectedData.Protect`
(imprime `0x80090345`); listar a pasta `Protect`; captura ETW das exceções .NET (`logman`, provider
CLR, evento 80) mostra `CryptographicException` → `AppInitializationException` →
`TypeInitializationException`. Se nada resolver, é política da TI (`ProtectionPolicy`).

Registro: 2026-11 · testado no Desktop

## 12. Arquivo local × caminho do gateway: Desktop e Serviço divergem

Fonte Excel copiada à mão para dois lugares (a pasta do analista via parâmetro `path`, a pasta da
máquina do gateway via `path_vm`) faz o Desktop e o Serviço divergirem. Trocar o arquivo não bastou.
Checklist antes de repetir o conserto:

1. histórico de refresh do modelo no Serviço (sucesso? horário depois da troca?);
2. o gateway é single-VM ou cluster (o refresh pode rodar em outra máquina);
3. valor **real** do parâmetro em *Settings* do modelo no Serviço, não o default do `.tmdl`.

**Prevenção:** fonte única compartilhada, ou um indicador de data e contagem de linhas no próprio
relatório. Vale um item no checklist de entrega de cada cliente com conexão ou gateway próprio.

Registro: 2026-10 · observado, sem reprodução

## 13. Colaterais do save do Desktop que entram no commit sem pedir

Além do que §5 lista:

- **Um save pode regravar ~140 arquivos** (subida de `$schema` dos visuais, `tabOrder`,
  `autoSizeColumnWidth`), e a árvore de trabalho pode mostrar 100+ arquivos modificados só por fim de
  linha (CRLF). Separar os commits por significado (mudança pedida / enquadramento / normalização) e
  conferir a normalização por conteúdo contra o `HEAD`.
- **O Azure Map grava a câmera** (`zoom`, `centerLatitude`, `centerLongitude`) do momento do save:
  restaurar ou reposicionar.
- **Regra:** o commit feito depois de reabrir no Desktop arrasta mudanças incidentais. Conferir o diff
  e reverter o que a tarefa não pediu. Revisar no Desktop **sem salvar** para não inflar o diff.

Registro: 2026-11 · observado, sem reprodução

## 14. Abrir e fechar o Desktop no ciclo de trabalho

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- **Ao terminar uma alteração que o humano vai conferir** (sobretudo visual), abrir o `.pbip`
  (`Start-Process`): ele abriria de todo modo. Conferir `powerbi-desktop status` antes, para não abrir
  duas instâncias do mesmo arquivo. Numa worktree, o Desktop abre o arquivo daquela pasta.
- **Relatório aberto não exige fechar.** Editar os arquivos e o humano aplica por *Apply External
  Changes* (as exceções são as de §2, como o `diagramLayout.json`).
- **Fechar só quando o botão não serve,** e com `CloseMainWindow`. Se travar no "salvar?", conferir no
  `git status` que nada foi gravado e só então encerrar. Nunca forçar o fechamento sem essa conferência.
- **Na resposta, dizer o que abriu ou fechou e o que conferir.** Não abrir quando a mudança não pede
  olho humano.

Registro: 2026-11 · observado, sem reprodução
