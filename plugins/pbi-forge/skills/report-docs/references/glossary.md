# Glossário de termos canônicos

O glossário é a fonte de verdade do vocabulário do negócio de um cliente. Ele garante que o mesmo
conceito tenha o mesmo nome em todos os documentos.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

---

## 1. Onde fica e qual o formato

Um arquivo por trabalho, tipicamente `clients/<nome>/docs/glossary.md`, passado ao validador por
`--glossary <md>`. Nunca versionado no `ai-analyst`.

**Formato único: tabela.** Seções temáticas, cada uma com a tabela:

```markdown
## Siglas e conceitos gerais

| Termo canônico | Descrição | Painéis onde aparece |
|---|---|---|
| Ticket médio | Valor de vendas dividido pelo número de pedidos | Painel de Vendas |

## Indicadores de vendas

| Termo canônico | Descrição | Painéis onde aparece |
|---|---|---|
| Pedidos ativos | Pedidos com status "Ativo" | Painel de Vendas, Painel de Pedidos |
```

Lista em bullets não é lida pelo parser; quem tiver glossário em lista converte para tabela.

**No documento** (seção 3) o glossário é uma tabela de duas colunas, `| Termo | Definição |`,
com o **subconjunto** do glossário do cliente que aparece naquele relatório. A primeira coluna é
sempre o termo, nas duas formas: é ela que a camada 3 do validador compara com o glossário
canônico.

---

## 2. Regra de uso nos documentos

Na **primeira menção** de um termo canônico em cada página do documento, o nome canônico vai
entre parênteses depois da descrição. Nas menções seguintes da mesma página, usa-se o nome
direto.

```markdown
Apresenta o valor de vendas dividido pelo número de pedidos (Ticket médio) por região.
```

```markdown
O Ticket médio é filtrado por período.
```

---

## 3. Quando consultar

- **Antes de redigir as descrições (Etapa 2):** ler o glossário do cliente e usar os termos
  canônicos.
- **Ao preencher a seção 3 do documento:** projetar o subconjunto relevante ao relatório.
- **Ao revisar documento existente:** conferir se os termos usados batem com o glossário.

---

## 4. Quando e como atualizar

Atualizar quando: aparece termo inédito (indicador, sigla, conceito) em um relatório novo; um termo
muda de significado ou passa a aparecer em mais relatórios; alguém pede a padronização de um termo.

1. Ver se o termo já existe.
2. Se não existe: acrescentar na seção temática certa, com descrição e relatório de origem.
3. Se existe: atualizar "Painéis onde aparece" e, se preciso, a descrição.
4. Informar a alteração a quem pediu.

Definição de termo é do negócio, não do LLM: termo sem entrada no glossário entra no documento
como `[TODO: definir]` e é sugerido ao glossário, nunca definido por dedução.

Cliente novo: criar o arquivo com o mesmo formato.
