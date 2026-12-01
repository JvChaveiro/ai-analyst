# clients/

Pasta para trabalho de cliente. Tudo aqui dentro, **exceto este README, é ignorado pelo git**
(`.gitignore`: `clients/*` e `!clients/README.md`). Nada de cliente entra no histórico do
`ai-analyst`, que é público.

## Estrutura

```
clients/
└── <nome>/                  ← um trabalho
    ├── NOTES.md             ← ficha do cliente (modelo abaixo)
    ├── (repositório clonado do cliente, com o .git e o remote dele)
    │   ou (um .pbix / .pbip de trabalho pontual)
    ├── audit-config.json    ← configuração do auditor (regras de estilo ligadas ou desligadas)
    ├── theme-tokens.json e <tema>.json  ← tokens e tema derivado (themes/derive_theme.py)
    ├── doc/                 ← catálogo e documentação dos painéis
    └── specs/  plans/       ← spec e plano do trabalho (docs/working-method.md)
```

`<nome>` é o nome curto do cliente, em minúsculas, sem acento nem espaço. Como começar um trabalho
e o fluxo git de cada modo de entrega: `docs/client-work.md`.

## Modelo de `NOTES.md`

Copie para `clients/<nome>/NOTES.md` e preencha antes de editar qualquer projeto. **Nunca escreva
segredo** (senha, token, `.ovpn`, string de conexão com credencial): só onde ele fica guardado.

```markdown
# <Cliente> — ficha de trabalho

## Conexão
- Fonte de dados: <banco, arquivo, API, dataflow>
- Como conecta: <gateway, VPN, caminho de arquivo, parâmetros do modelo>
- Credencial: <onde fica guardada; nunca o valor>
- Fonte única de cada arquivo local: <caminho de referência>

## Modo de entrega
- Modo: <git integration | publicação pelo Desktop | arquivo>
- Workspace(s): <nome; homologação e produção, se houver>
- Quem valida e como: <pessoa ou papel, e em que ambiente>
- Referência da tarefa do cliente: <sistema e formato do id, ou "nenhuma">

## Convenções do cliente
- Nome de projeto e pasta: <o do cliente, ou "padrão da casa: <cliente>__<foco>[_vX.Y]">
- Tema: <default_theme | arquivo derivado em clients/<nome>/>
- Estilo de medida, nomenclatura, Power Query ou SQL nativo, outras regras que sobrepõem o estilo da casa:
  <lista; a do cliente prevalece>

## Documentação
- Idioma: <PT-BR por padrão>
- Público: <negócio | técnico>
- Destino de publicação: <Markdown genérico | perfil azure-devops-wiki | outro>

## Fluxo git
- Repositório do cliente: <URL ou "nenhum">
- A branch principal é canal de entrega? <sim | não>
- Autonomia do Claude: <commit só com autorização no pedido | livre | nenhum commit>
- Push e stage: <do humano>
```
