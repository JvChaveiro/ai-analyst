---
name: pbip-lifecycle
description: >
  Ciclo de vida de um projeto Power BI (PBIP) no repositório e no Serviço: identidade de item
  (`logicalId` do `.platform`), renomear projeto, clonar relatório, promover da homologação para a
  produção, git integration do Fabric (pasta conectada, gate do Update, limites), baixa de relatório,
  modos de entrega ao cliente e template replicável por cliente. Use para pedidos como "renomear
  projeto", "clonar relatório", "promover", "homolog", "git integration", "logicalId", "publicar",
  "entregar ao cliente", "template de cliente", "rename project", "clone report", "promote to
  production", "duplicate logicalId", "delivery mode". Traz scripts para varrer `logicalId`
  duplicado, trocar o id de um clone e renomear projeto. Para o conteúdo do modelo ou do relatório,
  use as skills semantic-model, power-query e report-*.
---

# Skill: ciclo de vida do projeto PBIP

Cobre o que acontece com o projeto **como item**: nome, pasta, id, vínculo com o workspace e
caminho até o cliente. Não edita modelo nem visual.

Toda decisão aqui responde a uma pergunta: **esta mudança preserva ou destrói a identidade do
item?** Rename preserva; rotacionar `logicalId` de item já vinculado, ou promover copiando por cima,
destrói (o item é recriado, os ids do Embedded mudam, credencial e refresh se perdem).

## Fluxo

1. **Descobrir o modo de entrega** do cliente (`clients/<nome>/NOTES.md`; se não houver, perguntar).
   Ele decide a regra de git e se o `logicalId` importa:
   `${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/references/delivery-modes.md`.
2. **Antes de qualquer rename, clone, mover ou consolidar**, varrer `logicalId` duplicado e
   `definition.pbir` órfão. Zero acesso ao Fabric necessário:
   `python "${CLAUDE_PLUGIN_ROOT}/skills/pbip-lifecycle/scripts/scan_logical_ids.py" <pasta> --orphans`
3. **Escolher a receita** pela tabela abaixo, ler a referência, executar, e **provar** com a
   conferência que a referência manda (hash de blob, grep do nome antigo, validação diferencial).
4. **Depois**, em *git integration*, o gate do *Update*: contar as linhas antes de aplicar
   (`references/git-integration.md` §5). Quatro linhas = não aplicar.

## Roteamento

| Pedido | Referência | Script |
|---|---|---|
| "esta mudança quebra o Embedded?", `logicalId`, `Auto fixing`, id do Serviço | `references/item-identity.md` | `scan_logical_ids.py` |
| trocar o id de um clone | `references/item-identity.md` §7 | `new_logical_id.py` |
| renomear projeto, relatório fino, modelo compartilhado, nome de pasta | `references/rename-and-clone.md` | `rename_pbip_project.py` |
| clonar relatório, criar a partir do relatório em branco | `references/rename-and-clone.md` §10, §11 | `new_logical_id.py` |
| nome de projeto, de pasta e de família | `references/rename-and-clone.md` §9 | |
| promover homologação → produção | `references/promotion.md` | `rename_pbip_project.py` |
| pasta conectada, `Invalid folder path`, gate do *Update*, limites do Fabric, baixa, excluir relatório | `references/git-integration.md` | |
| publicar, entregar ao cliente, branch + PR, quem commita | `references/delivery-modes.md` | |
| template de cliente, família de clones, calendário, cartão de última atualização | `references/replicable-template.md` | `scan_logical_ids.py` |

Os caminhos das referências são relativos a esta pasta.

## Scripts

Todos só com biblioteca padrão, JSON lido por parse e escrito por substituição exata do valor
(BOM e CRLF ficam intactos). Rodar com `python -I`.

- `scan_logical_ids.py <pasta> [--orphans]`: lista `logicalId` repetido por pasta de topo; sai com 1
  se houver duplicado (ou órfão).
- `new_logical_id.py <pasta-do-item>...`: troca o `logicalId` do `.platform`. **Só em item nunca
  vinculado.**
- `rename_pbip_project.py <.pbip ou pasta .Report> <novo-nome> [--apply]`: dry run por padrão; lista
  e aplica os 3 renames e as 4 edições (2 para relatório fino).

Os testes (`tests/`) usam pasta com espaço e acento no nome: `python -m pytest tests`.

## Regras que não têm exceção

- **Nunca promover copiando por cima**; mover (`git mv`) e conferir o `logicalId`.
- **Nunca resolver conflito de *Update* aceitando a versão do git**: conflito significa `.platform`
  errado.
- **Nunca usar o Serviço como via de correção** (`Auto fixing` grava direto na branch principal).
- **Evidência não é previsão**: o flip de bytes do `logicalId` prova que o item não foi recriado,
  não prevê id. Anotar os três ids do Embedded antes e conferir depois.
- **Exclusão e commit em repositório que é canal de entrega** seguem o modo de entrega do cliente;
  na dúvida, o agente deixa o trabalho pronto e entrega a mensagem de commit como texto.
- O nome de projeto, de pasta e de família (`rename-and-clone.md` §9) é **estilo da casa**: a
  convenção do cliente, quando houver, prevalece.
