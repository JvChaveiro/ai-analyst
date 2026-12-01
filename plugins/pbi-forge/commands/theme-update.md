---
description: Guia o fluxo de edição e versionamento de um tema Power BI
argument-hint: [descrição da alteração]
---

Vamos registrar e preparar uma alteração em um tema Power BI do repositório.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

> Este comando edita a **fonte** do tema, que vive no repositório em `plugins/pbi-forge/themes/`,
> nunca a cópia em cache do plugin. Se a sessão não estiver no repositório do plugin, avise o
> usuário e pare. Os caminhos abaixo são relativos à raiz do repositório.
>
> Tema de **cliente** não passa por aqui: ele é gerado com `themes/derive_theme.py` dentro de
> `clients/` e fica fora do versionamento (ver `${CLAUDE_PLUGIN_ROOT}/conventions/theme-conventions.md`).

## Verificação inicial

1. Pergunte qual tema será alterado (hoje, `default_theme`) se o pedido não disser.
2. Leia `plugins/pbi-forge/themes/CHANGELOG.md` para entender o estado atual e a seção em preparo.
3. Leia `plugins/pbi-forge/themes/<tema>.json` para ter contexto do arquivo atual.
4. Confirme com o usuário o que será alterado, se ainda não estiver claro.

## Edição

5. Aplique as alterações em `plugins/pbi-forge/themes/<tema>.json` conforme solicitado, por
   `json.load`/`json.dump(..., ensure_ascii=False, indent=2)` ou substituição de texto exata, nunca
   por regex sobre JSON. O arquivo fica em UTF-8 sem BOM.
6. Mantenha a ordem dos blocos de `visualStyles`: `*` (wildcard) → `page` → navegação → gráficos →
   cartões → mapas → controles → decoração → tabelas.
7. Valide que o JSON está bem formado e confira que não entrou BOM nem caractere de controle.
8. Propriedade nova ou valor novo: confira no schema **do Desktop** e no render (ver "O schema
   publicado atrasa" nas convenções).

## Registro no CHANGELOG

9. Adicione as alterações na seção da versão em preparo de `plugins/pbi-forge/themes/CHANGELOG.md`
   (`## <tema> X.Y.Z — AAAA-MM`), usando os campos:
   - `### Adicionado`: novos visuais ou propriedades;
   - `### Alterado`: mudanças em configurações existentes;
   - `### Corrigido`: correções de inconsistências;
   - `### Removido`: propriedades removidas;
   - `### Atualizado`: troca do arquivo de schema.
10. Apresente ao usuário o resumo das alterações feitas e o trecho do CHANGELOG gerado.

## Próximo passo (instrução ao usuário)

Após confirmar as alterações:
- Teste importando `plugins/pbi-forge/themes/<tema>.json` no Power BI Desktop (Exibição → Temas →
  Procurar para um tema).
- Se aprovado, commite no repositório (mensagem em inglês, verbo no presente):
  `git add plugins/pbi-forge/themes/ && git commit -m "<change> in the theme"`, depois `git push`. O
  plugin instalado recebe a mudança pela atualização automática na sessão seguinte; para antecipar,
  `claude plugin update pbi-forge@ai-analyst --scope user`.

## Lançamento de versão

Ao lançar uma versão, no mesmo commit:
1. Renomear a seção em preparo para `## <tema> X.Y.Z — AAAA-MM`.
2. Conferir que o campo `name` do JSON continua sendo o nome do tema, sem versão.
3. Criar a tag git `<tema>-vX.Y.Z` (e `git push --tags`).
4. Regras de semver em `${CLAUDE_PLUGIN_ROOT}/conventions/theme-conventions.md`.
