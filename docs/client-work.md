# Trabalho de cliente

Cada cliente se conecta, licencia e recebe a entrega de um jeito. O `ai-analyst` **não presume** o
modo: oferece receitas. Este documento diz como começar um trabalho em `clients/` e que fluxo git
segue cada modo de entrega.

## 1. A pasta `clients/`

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- `clients/` é **ignorada pelo git**; só `clients/README.md` é versionado.
- Cada trabalho fica em `clients/<nome>/` e é uma de duas coisas:
  - o **repositório do cliente clonado** ali (com o `.git` e o remote dele);
  - uma **pasta com o `.pbix` ou `.pbip`** de um trabalho pontual.
- `clients/<nome>/NOTES.md` (também ignorado) registra o que sobrepõe o estilo da casa: conexão
  (**nunca o segredo**), modo de entrega, convenções do cliente, idioma e público da documentação,
  fluxo git. O modelo está em `clients/README.md`.
- Na mesma pasta ficam a configuração do auditor, os tokens e o tema derivado, o catálogo de
  documentação e os specs e planos do trabalho.

Motivo: o `.SemanticModel` carrega metadados do cliente (consultas, servidor, nomes de tabela, às
vezes dado embutido em M ou JSON e e-mails de RLS). Misturar clientes no mesmo histórico público
vazaria isso, e a memória do Claude é por pasta de projeto: fato de um cliente apareceria na sessão
de outro.

## 2. Começar um trabalho

1. Crie `clients/<nome>/` (clone o repositório do cliente ou crie a pasta).
2. Copie o modelo de `NOTES.md` de `clients/README.md` e preencha **antes** de editar: modo de
   entrega, conexão, convenções, idioma e público da documentação.
3. Nome de projeto: `<cliente>__<foco>[_vX.Y].pbip`, com pastas e arquivos em minúsculas, sem
   acento, espaço nem hífen, `_` como separador, a menos que o cliente tenha convenção própria
   (registre no `NOTES.md`).
4. Projeto novo: copie `plugins/pbi-forge/templates/blank-report/` pela skill `pbi-forge:report-layout`
   (o `logicalId` e o nome mudam na cópia; ver `pbi-forge:pbip-lifecycle`). Tema do cliente:
   `themes/derive_theme.py`, com a saída em `clients/<nome>/`.
5. Trabalho que atravessa sessões: um spec e um plano dentro da pasta do cliente
   (`docs/working-method.md` §1), com **um** commit de abertura registrando as decisões já tomadas
   (quando o cliente tem repositório), depois tudo local e um commit no fim.
6. Auditor e documentação: `--config clients/<nome>/audit-config.json` e o catálogo de documentação
   na mesma pasta.

## 3. Fluxo git por modo de entrega

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

A regra de git **segue o acoplamento**: o que decide é o quanto a branch principal está ligada ao
que o cliente enxerga.

| Modo | Branch principal é canal de entrega? | Fluxo git |
|---|---|---|
| ***Git integration*** | **sim** | branch própria, PR para a principal, commit só com autorização no pedido, **push e stage do humano**; o cliente vê o resultado depois do *Update* no workspace |
| **Publicação pelo Desktop** | não | versionamento local opcional dentro da pasta do trabalho; *Publish* é do humano |
| **Arquivo** (`.pbix`/`.pbip` entregue) | não | versionamento local opcional dentro da pasta do trabalho; entrega é do humano |

Em nenhum modo o conteúdo do cliente entra no histórico do `ai-analyst`.

**Repositório do cliente que é canal de entrega.** Todo trabalho nasce em branch, inclusive "só um
arquivo de configuração". O Claude edita e valida, e commita apenas quando o pedido autoriza. Sem
autorização, entrega a mensagem como texto. Nunca faz push. Não use o Serviço como via de correção:
quando o Fabric conserta algo sozinho (o caso conhecido é o *Auto fixing* de `logicalId` duplicado),
grava commit direto na principal, sem PR; defeito previsível se corrige no repositório, em branch,
antes de sincronizar. Trava opcional por cliente em `clients/<nome>/.claude/settings.local.json`:
`deny: Bash(git commit *)`.

**Repositório do cliente que não é o de entrega** (de outro time ou fornecedor): só leitura, clone no
scratchpad.

**Repositório de histórico** (documentação, ferramenta): commit direto na principal é o normal; não
abra branch por analogia com o de entrega.

O mecanismo (identidade de item, promoção de homologação para produção, gate do *Update*, limites do
Fabric) está na skill `pbi-forge:pbip-lifecycle`, em particular em `references/delivery-modes.md`.

## 4. Dado de cliente

- Nada de `.pbix`, `.pbit`, `.abf`, extração ou planilha no histórico: o `.gitignore` barra, mas
  confira o `git status` antes de commitar.
- Saída de script que vai para o git (galeria, exemplo, teste) **mascara** nomes reais por rótulos
  sequenciais determinísticos ("Unidade A", "Área 01"); um teste prova que nenhum valor da origem
  aparece nas saídas.
- Painel de demonstração com dado mascarado não exibe identificador rastreável (id, coordenada fina,
  e-mail). Tabela estática ou GeoJSON é mascarada **antes** de versionar.
- Fonte local copiada à mão para dois lugares (pasta do analista e pasta do gateway) faz Desktop e
  Serviço divergirem: registre a fonte única no `NOTES.md` e confira o histórico de refresh e o valor
  real do parâmetro no Serviço.

## 5. Regra de negócio na origem

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Regra de negócio que vale para vários painéis vai para a camada mais a montante que o cliente
tiver (DW, view, dataflow, planilha mestre); o BI prototipa para **provar rápido** e entrega uma
especificação validada (tabela-verdade e números esperados), nomeada como protótipo e fora de
produção.

**Onde registrar a regra validada.** Não é documentação de painel, não é demanda (congela), não é
plano (descartável) e **não cabe no `CLAUDE.md`** (instrução de repositório, não depósito de
conhecimento de cliente). Fica no `NOTES.md` do cliente ou numa pasta própria dele
(`clients/<nome>/regras/`), encontrável por quem implementa e por quem documenta. Formato mínimo:
a regra; a tabela-verdade; como foi validada e com quem; os números de conferência na data; o que
ficou fora de escopo; quem mantém quando a regra mudar (o BI descobre a mudança, a regra é do
produto). O glossário do cliente aponta para esse registro e a documentação do painel projeta só um
resumo.

## 6. Nome de projeto

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Default quando o cliente não tem convenção própria: `<cliente>__<foco>[_vX.Y].pbip`, com pastas e
arquivos em minúsculas, sem acento, espaço nem hífen, e `_` como separador. `<cliente>` é o nome
curto do cliente final; o sufixo de versão leva ponto (`_v3.1`) e a sigla do cliente é mantida.
Prefixos de família: `demo__<foco>` (demonstração) e `template__<linha>` (template replicável).
O prefixo repete o cliente mesmo dentro da pasta dele, para o nome do item no Serviço ser
autoexplicativo. Antes de renomear, valide o mapa de nomes com o cliente e leia a skill
`pbi-forge:pbip-lifecycle`: rename preserva a identidade do item, mas mexer no `logicalId` não.

## 7. Inventário de relatórios de um tenant: conciliar as fontes

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Ao auditar o parque de relatórios de um cliente (para inativar, migrar ou documentar), cruze três
fontes: o **log de atividade ou de uso** do Power BI, a **lista de workspaces** do Serviço e o
**repositório**. A flag "ativo" de um portal ou plataforma não reflete uso: nome com estado escrito à
mão (`HML`, `Legado -`, `Inativo para Revisão -`) é sintoma de flag não confiável.

- O **corte por tempo sem acesso** respeita a sazonalidade (painel de temporada passa meses parado).
- Antes do corte, classifique cada organização como cliente, ex-cliente ou prospect: pré-venda viva
  aparece como "sem uso".
- "Sem uso" não é "pode inativar": a decisão é do dono comercial.
- O id de relatório pode ser **reciclado com nome novo**: case por id e confira o nome, nunca o
  contrário. Registro inativo pode ser apagado, então o cadastro não é histórico.
- Peça a extração em UTF-8 (uma veio com os acentos destruídos).
- A lista de workspaces é verificação cruzada grátis, mas "sem workspace próprio" é hipótese:
  workspace compartilhado por desenho existe.
- **Inativar não é apagar:** são ações em lugares diferentes (portal, Serviço, repositório).

Registro: 2026-10 · observado, sem reprodução

## 8. Ler work items do Azure DevOps

Quando o cliente organiza o trabalho no Azure Boards, a leitura dos cards dispensa a extensão
`azure-devops` do `az`: use `az rest` com `--resource 499b84ac-1321-427f-aa17-267ca6975798` (o
resource do Azure DevOps), a consulta WIQL (`POST …/<projeto>/_apis/wit/wiql`) e a leitura em lote
(`POST …/_apis/wit/workitemsbatch`).

- O `az.cmd` quebra URL com mais de um parâmetro (`&`): **um parâmetro por URL**.
- No PowerShell, recarregue o `PATH` da máquina se o `az` não for encontrado.
- Consulta no projeto inteiro traz cards de outros times: filtre por `[System.AreaPath] UNDER
  '<área>'`.
- Desenho de sincronização sugerido: o arquivo é dono do plano; o card é dono do estado, do
  responsável e da sprint. Comece só leitura (divergências entre o board e os cards); escreva no
  board só com pedido explícito.

Registro: 2026-10 · observado, sem reprodução
