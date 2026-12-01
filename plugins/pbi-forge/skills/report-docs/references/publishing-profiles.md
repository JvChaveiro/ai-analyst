# Perfis de publicação

O documento sai em Markdown. O **perfil** decide duas coisas que dependem do destino: o nome do
arquivo e o formato dos links do sumário (âncora). O resto do documento é igual.

O perfil vem de argumento ou da ficha do trabalho (`clients/<nome>/NOTES.md`). Sem indicação, vale
`markdown`.

---

## 1. Perfil `markdown` (padrão)

Para repositório Git comum, GitHub, GitLab, MkDocs e leitura direta no editor.

- **Nome do arquivo:** o título comercial do documento (a chave do catálogo), com espaço trocado por
  `-` e sem `/ \ : * ? " < > |`. Exemplo: `Painel-de-Vendas.md`.
- **Link do sumário:** âncora relativa à própria página, `#<âncora>`.
- **Âncora:** o texto do título em minúscula; espaço vira `-`; pontuação (`.`, `:`, `,`) é removida;
  acento é mantido.

| Título | Link |
|---|---|
| `## 2.1 Identificação do Relatório` | `#21-identificação-do-relatório` |
| `## 5. Página: Execução` | `#5-página-execução` |

---

## 2. Perfil `azure-devops-wiki`

Para pasta publicada como Wiki de código do Azure DevOps (*publish code as wiki*). Vale só quando
o destino é essa Wiki; é conhecimento do produto, não do Power BI.

### Nome de arquivo

- Espaço vira `-`.
- Hífen **literal** do título vira `%2D`.
- `:` vira `%3A`; `<`, `>`, `*`, `?`, `|` e `"` também são codificados.
- Proibidos no nome: `/`, `\`, `#`, `%`, caractere de controle e ponto no início ou no fim.

### Link do sumário

Só `#<âncora>` **não funciona** quando o título tem pontuação, e URL absoluta com id de página não
deve ser usada. O formato é o **caminho da própria página** seguido da âncora:

```
/<Pasta>/<Página>#<âncora>
```

- **Caminho:** o do arquivo dentro da pasta da Wiki, sem `.md`, com cada segmento codificado:
  acento vira `%C3%A1` (e assim por diante) e o `%2D` do hífen literal vira `%252D`.
- **Âncora:** o título em minúscula, espaço vira `-`; ponto, dois-pontos e acento são
  **preservados**.

| Título | Link (página `/Cliente/Painel-de-Vendas`) |
|---|---|
| `## 2.1 Identificação do Relatório` | `/Cliente/Painel-de-Vendas#2.1-identificação-do-relatório` |
| `## 5. Página: Execução` | `/Cliente/Painel-de-Vendas#5.-página:-execução` |

### Como a Wiki de código se comporta

- *Publish code as wiki* só funciona no mesmo projeto e **sempre cria uma Wiki de código separada**:
  não sincroniza com uma Wiki de projeto já existente.
- Publica a pasta escolhida e tudo abaixo. O **título da página é o nome do arquivo**; não há título
  de exibição separado.
- **Toda subpasta vira página**, mesmo sem `.md` (pasta sem arquivo vira página em branco).
- Não usar frontmatter YAML: a Wiki o renderiza como tabela no topo. Documento sem H1 (a Wiki já
  mostra o título).
- Só quem publicou versiona ou despublica; o merge na branch republica sozinho.
- Conferir o `%` no git e no PowerShell ao renomear: `git mv -n` com `%2D` e acento antes de rodar
  de verdade.

### Ordem e páginas de pasta

- O arquivo `.order` de cada pasta define a ordem das páginas na Wiki (sem ele, ordem alfabética);
  a primeira do `.order` da raiz é a página inicial.
- A página de uma pasta é `<Pasta>.md`, ao lado da pasta.

> ⚠ Regra conferida no destino real em uso anterior. Reconferir contra a Wiki do cliente antes de
> publicar em volume.

---

## 3. Escolhendo e checando

- O perfil entra no sumário na Etapa 3 (`pipeline.md §6`) e é conferido no `checklist.md §1`.
- Trocar de perfil depois é regerar o sumário e renomear o arquivo; o corpo não muda.
- Destino novo (Confluence, MkDocs com regra própria): registrar o perfil aqui, com as mesmas três
  perguntas: nome de arquivo, formato do link, formato da âncora.
