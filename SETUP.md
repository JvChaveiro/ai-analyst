# SETUP — colocar o `ai-analyst` de pé na sua máquina

Passos que dependem do seu ambiente pessoal (identidade git, remote, instalação, conferência no
Desktop). Pré-requisitos de máquina: [`docs/machine-setup.md`](docs/machine-setup.md). Faça na
ordem.

## 1. Recriar o histórico git com a sua identidade

O `.git` usado durante a montagem **é descartado**: o histórico público nasce limpo, com a
identidade pessoal. **Faça antes do primeiro push.** Na raiz do repositório:

```bash
rm -rf .git
git init -b main
git config user.name "<seu nome ou usuário público>"
git config user.email "<seu e-mail público ou o no-reply do GitHub>"
```

Confira com `git config user.name` e `git config user.email` que nada aponta para identidade de
trabalho. Não commite ainda.

## 2. Rodar as checagens de novo

Antes de qualquer commit, rode as checagens sobre o repositório inteiro e só siga com **zero
problema**. Se as cópias públicas estiverem em `scripts/checks/`:

```bash
python -I scripts/checks/check_files.py .
python -I scripts/checks/check_links.py .
```

Elas acusam arquivo com BOM, caractere de controle, JSON inválido, link quebrado, `${CLAUDE_PLUGIN_ROOT}`
sem arquivo e citação `§N` inexistente. A varredura de termos proibidos (o scanner de sanitização)
usa listas que citam nomes de terceiros e por isso **não** vai no repositório: rode a sua cópia
privada antes do push e exija zero ocorrência.

## 3. Instalar o marketplace e o plugin (escopo de usuário)

```bash
claude plugin marketplace add <caminho-local-do-clone-ou-usuario/ai-analyst> --sparse .claude-plugin plugins
claude plugin install pbi-forge@ai-analyst --scope user
claude plugin list        # pbi-forge@ai-analyst presente, Scope: user
```

`--scope user` é obrigatório (sem ele, o `update` atinge só a pasta atual). Para o plugin valer
nas sessões, aceite o diálogo de confiança da pasta rodando `claude` uma vez no terminal. Depois de
mudar o plugin: `claude plugin marketplace update ai-analyst`, `claude plugin update
pbi-forge@ai-analyst --scope user` e `/reload-plugins`.

## 4. Plugins externos e estilo de trabalho

1. Plugins recomendados: `powerbi-authoring@fabric-collection` (já declarado em
   `.claude/settings.json`), `superpowers`, `claude-md-management`, `claude-code-setup`,
   `skill-creator` e, opcionalmente, `github`. Veja `setup/user-settings.example.json` e mescle com o
   seu `~/.claude/settings.json`.
2. Copie o estilo de trabalho para o escopo de usuário:

   ```powershell
   Copy-Item setup\user-CLAUDE.md "$env:USERPROFILE\.claude\CLAUDE.md"
   ```

   Se você já tem um `~/.claude/CLAUDE.md`, mescle em vez de sobrescrever. Esse arquivo vale em
   qualquer repositório, inclusive nos de cliente.

## 5. Python e testes

```bash
python --version                         # 3.12 ou mais
python -m pip install pytest
python -m pytest plugins/pbi-forge showcase
```

Os testes usam pastas temporárias com espaço e acento no nome, de propósito. Todos devem passar.

## 6. Abrir o relatório em branco e a galeria no Desktop

Com o Power BI Desktop instalado:

1. Abra `plugins/pbi-forge/templates/blank-report/blank_report.pbip` e `showcase/visual_gallery.pbip`.
2. Confira que abrem, que o `default_theme` aplica (Exibição, Temas, Procurar temas, se preciso) e
   que os visuais renderizam. Com o Desktop Bridge: `powerbi-desktop status` deve dizer `connected`.
3. Rode `powerbi-report-author validate` em cada um e compare com os falsos positivos conhecidos do
   plugin (a validação é diferencial).
4. Se houver lista de conferências pendentes (itens marcados "conferir no Desktop" nos documentos do
   plugin), faça-as agora e remova a marca ou corrija o texto.

## 7. Primeiro commit e push

```bash
git add -A
git status                               # nada de clients/ além do README.md; nada de .pbix, .csv, .xlsx
git commit -m "🎉 initial commit"
git remote add origin <url-do-seu-repositorio>
git push -u origin main
```

Confira no `git status` antes do `add` que a pasta `clients/` não aparece além do `README.md`. Depois do
push, o fluxo normal é o do `CLAUDE.md`: commit direto na `main`, `git pull --rebase` e `git push`.

Para começar o primeiro trabalho de cliente: [`docs/client-work.md`](docs/client-work.md).
