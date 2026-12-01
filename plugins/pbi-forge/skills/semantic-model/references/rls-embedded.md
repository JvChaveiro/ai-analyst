# RLS por usuário no Power BI Embedded (*app owns data*)

Referência de **como o RLS por usuário funciona quando a aplicação do cliente exibe o relatório
embedado**, o que o modelo semântico precisa ter para funcionar e como testar sem se enganar. Vale
para qualquer aplicação que gere o *embed token* com identidade efetiva. O que é contrato de cada
aplicação (nome da role, formato da string de identidade, nomes de tabela e coluna) está marcado como
**parâmetro**: anote-o em `clients/<nome>/NOTES.md`.

## 1. Como a identidade chega ao modelo

No modelo *app owns data*, quem fala com o Power BI é um **service principal** membro do workspace, e
não o usuário final.

```
usuário loga na aplicação
  → o backend gera o embed token (GenerateToken) com uma identidade efetiva:
      username = "<string definida pela aplicação>"
      roles    = ["<nome da role>"]
      datasets = [<id do modelo semântico>]
  → o Power BI abre o modelo aplicando a role
  → a role lê USERNAME() e filtra uma tabela de controle de acesso
```

O cadastro do painel na aplicação guarda o id do grupo, do modelo e do relatório. Por isso o modelo
precisa **manter a identidade do item no Serviço** (skill `pbip-lifecycle`, `item-identity.md`):
recriar o item muda os ids e quebra o cadastro.

Registro: 2026-10 · testado no Desktop

## 2. O contrato: o que o modelo precisa ter

| Item | Valor | Observação |
|---|---|---|
| Nome da role | **parâmetro** (ex.: `appScopedRole`) | Definido pelo backend. Igual ao caractere, **inclusive maiúscula e minúscula** |
| Formato do `USERNAME()` | **parâmetro**; padrão sugerido `user_id\|org_id` | Nessa ordem, separado por `\|`, lido com `PATHITEM` |
| Tabela filtrada | **parâmetro** (ex.: `access_control`) | Tabela de controle de acesso, relacionada às dimensões que filtram o fato |
| Colunas usadas | **parâmetro** (ex.: `user_id`, `org_id`) | O filtro desce para os fatos pelos relacionamentos |

**Padrão sugerido: identidade composta `user|org`.** A aplicação manda `username =
"<usuário>|<organização>"`; a role lê as duas partes com `PATHITEM`:

```dax
VAR stringFilter = USERNAME()
VAR orgId  = PATHITEM(stringFilter, 2)   -- organização
VAR userId = PATHITEM(stringFilter, 1)   -- usuário
RETURN
    access_control[org_id] = orgId &&
    access_control[user_id] = userId
```

O padrão (`|` + `PATHITEM` + tabela de controle de acesso) é geral; os nomes são do contrato de cada
aplicação. Um cliente que mande uma string diferente adapta a expressão e registra a diferença na
ficha.

**O nome do arquivo acompanha o nome da role.** No TMDL a role `appScopedRole` mora em
`roles/appScopedRole.tmdl`. Renomear uma role só na caixa (ex.: `Default` → `default`) no Windows não
chega ao git sozinho: o `core.ignorecase=true` ignora a troca e a branch principal fica com arquivo e
objeto divergentes. Fazer o rename em dois passos (`git mv Default.tmdl tmp.tmdl` e
`git mv tmp.tmdl default.tmdl`) e conferir com `git ls-files`.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

O padrão `user|org` com `PATHITEM` é o contrato sugerido para aplicações novas; aplicação existente
com outro formato prevalece.

Registro: 2026-10 · testado no Desktop

## 3. Regras do token: role e identidade andam juntas

- **Modelo com role exige identidade.** Se o modelo tem qualquer role, o embed token que o inclui
  precisa de identidade efetiva; sem ela, o `GenerateToken` falha.
- **Modelo sem role recusa identidade.** Mandar identidade para um modelo sem roles também dá erro.
- **Consequência:** o interruptor de RLS na aplicação e as roles do modelo **andam juntos**. Ligar o
  interruptor num relatório sem a role, ou publicar roles num relatório cujo painel não manda
  identidade, quebra a abertura.

Registro: 2026-10 · testado no Desktop

## 4. Nome de role inexistente não dá erro de RLS: dá erro de modelo

**Sintoma:** o token é gerado, mas o relatório abre com *"Não foi possível carregar o modelo — Failed
to open the MSOLAP connection"*.

**Causa:** o token pede uma role que **não existe** no modelo (comparação exata, inclusive caixa), ou
identidade foi mandada a um modelo sem role.

**Correção:** alinhar o nome da role ao contrato do backend (§2), ou o interruptor ao modelo (§3).

Registro: 2026-10 · testado no Desktop

## 5. O que **não** precisa fazer no Embedded

- **Não cadastrar ninguém em *Security* (RLS) no Serviço**, nem o service principal, nem usuário. No
  Embedded a role vem do token; os membros da tela *Security* só valem para quem acessa o relatório
  direto pelo Serviço.
- **Não dar acesso ao usuário final no workspace.** Ele nunca fala com o Power BI; o acesso dele é o
  login na aplicação.

Registro: 2026-10 · documentação Microsoft

## 6. Como testar sem se enganar

**Teste no Serviço como admin não vale.** Admin, Member e Contributor do workspace **ignoram o RLS**
no Serviço. Abrindo o relatório ali, o `USERNAME()` devolve o e-mail de quem abriu, a role não filtra e
tudo aparece (um "vazamento" falso). Não é defeito do modelo: é o teste errado.

| Onde | Como | O que prova |
|---|---|---|
| A aplicação real (homologação ou produção) | Abrir o painel logado como o usuário | Ponta a ponta: token, nome da role, filtro. **É o teste de verdade** |
| Power BI Desktop | *Modelagem → Exibir como* → a role + *Outro usuário* com a string de identidade | A expressão da role filtra certo. Não prova o token |
| Serviço | *Security → Test as role* no modelo | Idem ao Desktop |

### 6.A. Teste no Desktop por role temporária (identidade composta)

O *Exibir como* do Desktop **não aceita** a identidade composta `user|org` como usuário. Duas saídas:

1. criar uma **role temporária** com o mesmo filtro e a identidade **fixa** na expressão (apagar
   depois); ou
2. reproduzir o filtro da role numa consulta DAX para um usuário.

Casos a cobrir: usuário com 1 território, com vários, e **sem acesso** (resultado 0). Tabelas que o
RLS não alcança (cadastros) mostram tudo: decidir se é intencional. Relacionamento bidirecional novo
somado à relação da tabela de acesso pode criar dois caminhos até a fato: tirar um.

Registro: 2026-10 · testado no Desktop

## 7. Relatório de teste como instrumento de diagnóstico

Manter um relatório de teste, publicado no mesmo workspace, com uma página "Efetivo (Embedded)":

- **cartão de identidade:** medidas que exibem `USERNAME()`, as partes decompostas e um status
  textual;
- **contagem de permissões** (linhas na tabela de acesso e territórios do usuário);
- **detector de vazamento.**

Para diagnosticar um painel, abrir esse relatório pelo mesmo caminho do cliente e ler a página.

| Sintoma | Causa |
|---|---|
| "Failed to open the MSOLAP connection" na aplicação | Nome da role do token não existe no modelo (§4), ou identidade mandada a modelo sem role (§3) |
| Status "identidade fora do formato user\|org" | Acesso pelo Serviço como membro do workspace: `USERNAME()` é o e-mail (§6) |
| Status "identidade lida, sem permissão" | O token chegou e a role foi aplicada; o usuário não tem linha na tabela de acesso para aquela organização. O RLS está certo: falta o cadastro de acesso na origem |

Registro: 2026-10 · testado no Desktop

## 8. Role sem `tablePermission` libera tudo; RLS é por relatório

Nenhuma role que o backend possa receber por engano **sem filtro**: role sem `tablePermission` libera
o modelo inteiro. O RLS é **por relatório**: não existe role "obrigatória" para os relatórios sem o
interruptor. Uma role vazia versionada é só exemplo, não padrão.

Registro: 2026-10 · testado no Desktop

## 9. Checklist para ligar o RLS num relatório

1. Modelo tem a **tabela de controle de acesso** relacionada às dimensões que filtram o fato.
2. Role com o **nome do contrato** e a expressão de §2; arquivo `roles/<nome>.tmdl` com a mesma caixa.
3. Nenhuma outra role que o backend possa receber por engano sem filtro (§8).
4. Conferido no Desktop com *Exibir como* (ou role temporária, §6.A) para um usuário com acesso e um
   sem.
5. Publicado, e o painel com o interruptor de RLS **ligado** na aplicação.
6. Testado na aplicação, logado como usuário de verdade (§6).

Registro: 2026-10 · testado no Desktop
