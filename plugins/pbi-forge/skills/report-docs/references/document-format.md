# Formato do documento

Estrutura do `.md` de um relatório: seções fixas, uma seção por página, páginas ocultas.
O modelo pronto está em `${CLAUDE_PLUGIN_ROOT}/skills/report-docs/templates/document-template.md`.

---

## 1. Estrutura geral

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

### Título H1

```markdown
# Documentação – <Nome do Relatório> (<Área>, <Contexto>)
```

| Campo | Definição | Exemplo |
|---|---|---|
| `<Nome do Relatório>` | nome comercial, como aparece no relatório e na seção 2.1 | `Painel de Vendas` |
| `<Área>` | área de negócio ou módulo que alimenta o relatório | `Comercial` |
| `<Contexto>` | funcionalidade ou recorte dentro da área | `Vendas por Região` |

Os dois campos entre parênteses são obrigatórios, separados por vírgula. Nunca pôr o nome do
cliente: o cliente já está implícito pela pasta.

**Exceção, relatório que atravessa várias áreas:** usar um campo só, `(Múltiplas áreas)`. A
contrapartida é obrigatória: a seção 4.2 traz a lista de qual área alimenta cada etapa ou bloco.
Sem essa lista a exceção não vale.

### Esqueleto

```markdown
# Documentação – <Nome do Relatório> (<Área>, <Contexto>)

## Sumário
- **[1. Objetivo do Documento](#1-objetivo-do-documento)**
- **[2. Informações de Acesso e Configuração](#2-informações-de-acesso-e-configuração)**
  - [2.1 Identificação do Relatório](#21-identificação-do-relatório)
  - [2.2 Fontes de dados](#22-fontes-de-dados)
  - [2.3 Design de referência (opcional)](#23-design-de-referência-opcional)
- **[3. Glossário](#3-glossário)**
- **[4. Visão geral do relatório](#4-visão-geral-do-relatório)**
  - [4.1 Atualizações do relatório](#41-atualizações-do-relatório)
  - [4.2 Informações relevantes](#42-informações-relevantes)
- **[5. Página: <Nome>](#5-página-nome)**
  - [5.1 Filtros](#51-filtros)
  - [5.2 Indicadores](#52-indicadores)
  - [5.3 Gráficos e Tabelas](#53-gráficos-e-tabelas)
```

O formato dos links do sumário depende do perfil de publicação (`publishing-profiles.md`); o
acima é o do perfil `markdown`.

---

## 2. Seções 1 a 4: formato fixo

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

As seções 1 a 4 são idênticas em formato em todos os documentos. Rótulos em lista de bullets com
negrito; a única tabela permitida nelas é a do glossário (seção 3).

```markdown
## 1. Objetivo do Documento
<propósito do relatório e o que ele permite acompanhar>

---

## 2. Informações de Acesso e Configuração

### 2.1 Identificação do Relatório
- **Nome do relatório**: <nome>
- **Arquivo Power BI**: `<arquivo>.pbip`

### 2.2 Fontes de dados
- **Origem**: <banco, serviço, planilha ou arquivo>
- **Identificadores do cliente**: <ids necessários para filtrar ou reproduzir>

### 2.3 Design de referência (opcional)
- **Link do protótipo**: [<nome>](<url>)

---

## 3. Glossário

| Termo | Definição |
|---|---|
| <Termo> | <definição> |

---

## 4. Visão geral do relatório

### 4.1 Atualizações do relatório
**Última atualização**: <como o usuário identifica o horário da última atualização>

**Frequência de atualização**: <frequência e horários>
```

- **2.2 Fontes de dados** substitui campos de banco que só fazem sentido em um produto específico:
  liste o que o leitor precisa para saber de onde vêm os números. Os campos são do trabalho.
- **2.3** some quando não há protótipo.
- **Frequência de atualização** que não está no `.pbip` fica `[TODO]` até alguém informar.
- **4.2 Informações relevantes** abre com o **inventário de páginas**:

```markdown
O relatório possui **N páginas visíveis** (A, B e C) e **M páginas de tooltip** ocultas da
navegação (x e y), acessíveis somente via interação com visuais.
```

  Agrupar por tipo (visíveis, ocultas de suporte acessíveis por botão, tooltip); nomes entre
  parênteses separados por vírgula, o último com "e"; quantidade em negrito. Relatório de uma
  página visível e sem ocultas dispensa o inventário.

- **Aviso de fora do estilo da casa.** Quando o relatório não segue o estilo de nomenclatura da
  casa (`conventions/dax-conventions.md` do plugin) e o aviso está ligado na configuração do
  trabalho, a seção 4.2 leva, logo após o inventário, **uma única vez**:

```markdown
> ⚠️ Este relatório está fora do estilo da casa de nomenclatura.
> Os nomes de medidas referenciados neste documento seguem a convenção original do arquivo.
```

  Nunca dentro de seção de página; sempre "neste documento", nunca "abaixo". Relatório dentro do
  estilo, ou aviso desligado, não leva o aviso. Relatório de cliente com convenção própria
  registrada na ficha não é "fora do estilo": desligar o aviso.

---

## 3. Seções de página

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Cada página gera uma seção numerada a partir do 5:

```markdown
## 5. Página: <displayName>

### 5.1 Filtros
### 5.2 Indicadores        ← omitir se não houver
### 5.3 Gráficos e Tabelas ← "Gráficos", "Tabelas" ou "Gráficos e Tabelas", conforme o conteúdo
```

- Página sem filtros: omitir `5.1` inteira, sem subseção vazia.
- Página só com tabelas: `X.2 Tabelas` logo depois de `X.1 Filtros` (ou `X.1`, se não há
  filtros).
- Página só com gráficos: `X.3 Gráficos`.
- Página de tooltip: só `X.1 Gráficos` (ou `X.1 Tabelas`), sem filtros. Todos os visuais dela,
  inclusive `multiRowCard`, entram em Gráficos: a página inteira é um display de hover.

---

## 4. Nome das páginas

O nome vem do campo `displayName` do `page.json`, nunca de textbox ou título no canvas.

```markdown
✅ ## 5. Página: Execução
❌ ## 5. Página: Acompanhamento Gerencial das Ações
```

---

## 5. Separadores e sumário

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

- `---` entre o fim de uma seção e o início da próxima.
- O sumário espelha **exatamente** as subseções que existem no corpo. Subseção omitida no corpo
  some do sumário. Seções principais em negrito, subseções indentadas.

---

## 6. Páginas ocultas

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Página com `HiddenInViewMode` é documentada normalmente, com um blockquote logo abaixo do título.

**Suporte ou extração** (acessada por botão):

```markdown
> 🔒 **Página acessível somente por botões dentro do relatório.** Esta página não aparece nas abas de navegação do relatório. O acesso é feito exclusivamente por botões de navegação.
```

**Tooltip** (acionada por hover):

```markdown
> 🔒 **Página acessível somente por interação com visuais dentro do relatório.** Esta página não aparece nas abas de navegação do relatório. É uma página de tooltip personalizado exibida ao passar o mouse sobre determinados visuais.
```

Página visível na navegação **não** leva a nota, mesmo que também seja acessível por botão.

---

## 7. Changelog (retirada: era uma seção legada do ambiente de origem, sem equivalente)

A numeração é mantida para que as citações continuem válidas. Documento novo não cria seção de
changelog manual: o histórico vive no git do repositório. Em documento existente que já traga
uma, preservar o bloco byte a byte e não pedir a ninguém que escreva nele.

---

## 8. Título da seção de gráficos

- `### X.3 Gráficos`: a página só tem gráficos.
- `### X.3 Gráficos e Tabelas`: mistura gráficos e tabelas.
- `### X.2 Tabelas`: a página só tem tabelas, sem indicadores.

---

## 9. Variantes deste painel

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

Relatórios derivados (mesmas páginas com filtro de relatório por recorte, só uma página de
extração, cópias por cliente) usam o documento do principal. Quando o catálogo declara variantes,
o documento do principal ganha, logo antes do fim, a seção abaixo e uma entrada no sumário:

```markdown
## Variantes deste painel

Os relatórios abaixo usam esta documentação. A diferença de cada um em relação ao relatório
descrito acima:

- **<title da variante>** — <variant da variante>
```

- Uma linha por variante, na ordem do nome; texto copiado do catálogo, sem reescrever.
- Se a diferença do catálogo não bate com o contexto da variante (filtro de outro recorte, por
  exemplo), **não corrigir no documento**: avisar para corrigir o catálogo.
- Relatório sem variantes não ganha a seção.
- O campo "Arquivo Power BI" de relatório derivado diz `.Report`, não `.pbip`.
