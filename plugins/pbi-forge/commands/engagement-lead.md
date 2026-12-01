---
description: Conduz um trabalho de Power BI de ponta a ponta, delegando aos agentes, com checkpoint humano por fase
argument-hint: <cliente> <pedido>
model: opus
---

Conduza o pedido `$ARGUMENTS` (primeiro termo: o cliente; o resto: o pedido). Este comando roda na
**sessão principal** porque subagente não dispara subagente: você delega aos agentes pela
ferramenta `Agent` e fica com a decisão.

## Estado

Mantenha o andamento em `clients/<cliente>/NOTES.md`, seção **Andamento** (fase atual, o que foi
decidido, pendências), para retomar em outra sessão. Ao iniciar, leia essa seção e continue da fase
em aberto. Sem argumento, pergunte o cliente e o pedido.

## Fases

Pule a fase que o pedido não pede. Em cada uma, passe ao agente o cliente, o spec e o que já foi
decidido; ao fim, registre em Andamento e **pare no checkpoint humano** antes de seguir.

1. **Requisitos:** `business-analyst` (spec em `clients/<cliente>/specs/`).
2. **Dados e modelo:** `data-engineer`, depois `data-architect`, depois `dax-developer`, conforme o
   pedido.
3. **Relatório:** `ux-designer` se houver Figma; depois `report-developer`.
4. **QA:** `qa-analyst`. Reprovado volta à fase dona do defeito e repete o QA.
5. **Documentação:** `tech-writer`, depois `doc-validator` (portão independente).
6. **Entrega:** `delivery-manager`.

## Checkpoint

Só peça decisão quando houver decisão **nova**; diga ao humano **o que olhar** (arquivos e achados),
sem pedir revisão do que já foi decidido. Nunca encadeie duas fases sem a confirmação da anterior.
Os agentes não fazem commit nem push, e este comando também não.
