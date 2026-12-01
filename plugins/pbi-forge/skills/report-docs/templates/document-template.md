<!--
Modelo de documento de relatório. Regras em references/document-format.md e references/content-rules.md.
Sumário no formato do perfil `markdown`; para `azure-devops-wiki`, ver references/publishing-profiles.md.
Apague os comentários HTML ao montar o documento.
-->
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

---

## 1. Objetivo do Documento

[TODO: descrever o propósito do relatório e o que ele permite acompanhar]

---

## 2. Informações de Acesso e Configuração

### 2.1 Identificação do Relatório
- **Nome do relatório**: [TODO]
- **Arquivo Power BI**: `<arquivo>.pbip`

### 2.2 Fontes de dados
- **Origem**: [TODO]
- **Identificadores do cliente**: [TODO]

### 2.3 Design de referência (opcional)
- **Link do protótipo**: [TODO]

---

## 3. Glossário

| Termo | Definição |
|---|---|
| <Termo> | <definição; sem entrada no glossário do cliente: [TODO: definir]> |

---

## 4. Visão geral do relatório

### 4.1 Atualizações do relatório
**Última atualização**: <como o usuário identifica o horário da última atualização>

**Frequência de atualização**: [TODO]

### 4.2 Informações relevantes

O relatório possui **N páginas visíveis** (<lista>) e **M páginas de tooltip** ocultas da navegação (<lista>), acessíveis somente via interação com visuais.

<!-- Só se o relatório está fora do estilo da casa e o aviso está ligado: -->
> ⚠️ Este relatório está fora do estilo da casa de nomenclatura.
> Os nomes de medidas referenciados neste documento seguem a convenção original do arquivo.

<Filtro de relatório, página ativa ao abrir (se não for a primeira), slicers de escopo visual, texto de ajuda (?) de filtros, comportamentos globais.>

---

## 5. Página: <displayName>

<!-- Nome vindo do displayName do page.json. Página oculta: nota 🔒 logo abaixo (document-format.md §6). -->

### 5.1 Filtros

| Filtro | Campo (`tabela[coluna]`) | Sincronizado entre páginas |
|---|---|---|
| **<Nome do filtro>** | `dim_customer[customer_name]` | ✅ Sim |

### 5.2 Indicadores

<!-- Omitir se a página não tiver indicadores. -->

- **<Título do grupo>** *(extraído da caixa de texto)*

  - **<Nome do indicador>**: <verbo em minúscula, sem sujeito, respondendo "o que este número conta?">.
    - Medida: `sales__sum`
    - `Regra`: <restrição lida do DAX, sem ponto final | nenhuma>
    - `Informativo (i)`: <texto do tooltip, só se existir.>
    - `Ajuda (?)`: <texto do cabeçalho, só se existir.>

### 5.3 Gráficos e Tabelas

<!-- "Gráficos", "Tabelas" ou "Gráficos e Tabelas", conforme o conteúdo. -->

- **<Título do gráfico>** *(gráfico de colunas clusterizadas)*
  - Apresenta <descrição em linguagem de negócio>.
  - Eixo X: <Nome legível> (`dim_product[product_name]`)
  - Eixo Y: <Nome legível> (`sales__sum`)
  - Legenda: <Nome legível> (`dim_customer[region]`) ← só se houver
  - Tooltip: <Nome legível> (`orders__count`) ← só se houver medida extra no tooltip
  - Filtros do visual: `dim_date[year]` = 2025 ← só se houver condição real
  - `Regra`: <restrição lida do DAX, sem ponto final | nenhuma>
  - `Informativo (i)`: <só se existir.>
  - `Ajuda (?)`: <só se existir.>

- **<Título da tabela>** *(tabela)*
  - Apresenta <descrição>.
  - Colunas: <Nome 1> (`dim_customer[customer_name]`), <Nome 2> (`sales__sum`)
  - `Regra`: <restrição lida do DAX, sem ponto final | nenhuma>

---

<!-- Repetir a seção de página para cada página, incrementando a numeração. -->
<!-- Se o catálogo declarar variantes, acrescentar "Variantes deste painel" antes do fim (document-format.md §9). -->
