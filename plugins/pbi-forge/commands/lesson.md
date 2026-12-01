---
description: Registra uma lição de Power BI no plugin pbi-forge (ou tria a memória local)
argument-hint: [descrição da lição | triagem]
---

Vamos levar uma lição aprendida com Power BI + Claude Code para o lugar em que ela será **usada**
— o plugin `pbi-forge`, versionado e disponível em qualquer máquina —, e não para a memória local
desta máquina.

As regras (filtro de entrada, as 7 perguntas de destino, o formato da lição, o teto do núcleo)
estão em `${CLAUDE_PLUGIN_ROOT}/MAINTENANCE.md`, seção **"Sistema de lições"** (`MAINTENANCE.md` §3). **Leia essa
seção antes de qualquer passo** e aplique-a como está escrita; este comando só define o fluxo.

Argumento recebido: `$ARGUMENTS`

- Se for `triagem`, siga o **Modo triagem** (no fim).
- Se estiver vazio, a lição é a que apareceu nesta conversa: resuma-a em uma frase e confirme
  com o usuário antes de seguir.
- Caso contrário, o argumento é a descrição da lição.

## Localizar a fonte do plugin

Instalado pelo marketplace, o plugin roda de uma **cópia em cache** (`~/.claude/plugins/cache/…`),
e é para ela que `${CLAUDE_PLUGIN_ROOT}` aponta — **nunca edite ali**: a edição some no próximo
update e não chega a lugar nenhum. Em teste local com `claude --plugin-dir`, o mesmo
`${CLAUDE_PLUGIN_ROOT}` aponta para a própria fonte; não há contradição, e a regra abaixo vale
nos dois casos.

A fonte vive no repositório `ai-analyst`. Para achá-la, suba do diretório corrente, pasta por
pasta, até encontrar uma que contenha `plugins/pbi-forge/.claude-plugin/plugin.json` — essa pasta
é a raiz do repositório (as pastas de `clients/` ficam dentro dela, então a busca funciona de
dentro delas também). Numa sessão aberta fora do repositório, o Claude Code pede permissão para
ler a pasta dele — é esperado; peça ao usuário que aprove. Se chegar à raiz do disco sem achar,
**pergunte o caminho** ao usuário; não adivinhe.

## Modo registrar

1. **Filtro.** Aplique os três testes do filtro de entrada (fato da ferramenta ou equívoco da IA;
   ainda vale; tem evidência). Se reprovar, diga em qual teste e por quê, e pare. Se faltar
   evidência, peça: link oficial, ou a reprodução (o que foi feito, o que apareceu, **versão do
   Power BI Desktop** e data). Se a lição tiver dado de cliente (nome de cliente, de pessoa,
   documento, valor, coordenada, extração, caminho de máquina), **recuse o dado** — proponha a
   lição sem ele; nome de painel e de medida genérico pode.
2. **Destino.** Responda as 7 perguntas em ordem; a primeira resposta "sim" define o destino. Diga
   qual foi e por quê.
   - Regra de negócio de cliente → **não é do plugin**: o lugar é o `NOTES.md` do cliente em
     `clients/<nome>/`. Pare.
   - Sobre a pessoa ou o harness → **não é do plugin**: diga que o lugar é a memória local e pare.
   - Estado de trabalho → aponte o spec ou o plano do trabalho (`clients/<nome>/` ou
     `docs/specs/`, `docs/plans/`) e pare.
   - Demais → ache o **arquivo e a seção** dentro de `plugins/pbi-forge/` (mapa em `MAINTENANCE.md` §3). Se a lição for **escolha de estilo** e não fato da ferramenta, ela leva o
     selo de estilo da casa e entra no índice `conventions/house-style.md`.
3. **Duplicata e conflito.** Procure (grep pelos termos-chave) a mesma lição no destino e no resto
   do plugin.
   - Já existe igual → diga onde e pare.
   - Existe **marcada como "observado, sem reprodução"** → proponha **promovê-la** com a evidência
     nova (trocar a marca por "testado no Desktop" ou "documentação Microsoft"), em vez de
     duplicar. Se a evidência nova contradiz o registro, proponha corrigir ou remover a lição.
   - Contradiz texto existente → mostre os dois e **pergunte**; não resolva sozinho.
4. **Proposta.** Mostre o texto exato e o diff no arquivo de destino, no formato da lição (título
   curto → regra → porquê ou sintoma → causa → correção → linha final
   `Registro: AAAA-MM · <testado no Desktop | documentação Microsoft | observado, sem
   reprodução>`). Seção numerada não se renumera: seção nova entra depois da última existente.
   **Espere o ok.**
5. **Escrever** na fonte localizada acima, com a ferramenta de edição (não por heredoc). Depois,
   varrer o arquivo por caractere de controle (`< 0x20` fora de TAB/LF/CR) e rodar o verificador
   de links do repositório (`scripts/checks/check_links.py`), se existir.
6. **Commit** só se o usuário pedir ou se o `CLAUDE.md` do repositório mandar; nesse caso siga as
   regras de git dele. Depois de mudar o plugin, avise que a mudança só chega às sessões depois de
   `claude plugin update pbi-forge@ai-analyst --scope user` (sem o `--scope`, só o escopo da pasta
   atual é atualizado) e `/reload-plugins`.
7. **Memória.** Se a lição saiu de uma nota da memória local, proponha apagar a nota (e a linha
   dela no `MEMORY.md`) — ou só o trecho migrado, se o resto da nota continuar valendo.

## Modo triagem

Para triar a memória local **desta** máquina (cada máquina tem a sua).

1. Liste as notas em `~/.claude/projects/*/memory/*.md` (menos os `MEMORY.md`).
2. Leia cada uma e devolva **uma tabela**: nota | veredito (**migrar** / **manter** /
   **descartar**) | motivo pelo filtro e pelas 7 perguntas | destino (se migrar).
   - **manter**: é sobre a pessoa ou o harness ("como trabalhar");
   - **descartar**: equívoco da IA, não vale mais, ou estado de trabalho que já está no spec;
   - **migrar**: fato de ferramenta, com evidência.
3. **Não escreva nem apague nada** sem ok item a item. Cada "migrar" aprovado segue o **Modo
   registrar** desde o passo 1: o teste de evidência já vale pela nota antiga (grau "observado,
   sem reprodução"), mas a **recusa de dado de cliente** continua — nota de memória é onde ele
   mais aparece.
