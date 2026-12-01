---
description: Valida a documentação de um relatório Power BI (sintática, estrutural e semântica)
argument-hint: <caminho do .md> --pbip <pasta do .pbip>
---

Use o agente `doc-validator` para validar a documentação indicada em `$ARGUMENTS`.

Resolução do caminho:

- Argumento que é caminho de `.md`: use direto.
- Argumento que é o id de um relatório e há catálogo: rode `catalog.py --catalog <yml> where <id> [--root <pasta dos projetos>]` e use o
  caminho de documento e o do relatório que ele imprime.
- Sem o caminho do `.pbip`, pergunte; a camada 2 depende dele (sem `--pbip` ela é pulada com aviso). A camada 3 usa o glossário em `--glossary`, uma tabela Markdown.

Sem argumento, pergunte qual documento validar.
