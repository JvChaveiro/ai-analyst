# Checklist de entrega

Passar item a item na Etapa 3, antes de entregar o documento. Marcar só o que foi conferido.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

---

## 1. Estrutura

- [ ] Páginas identificadas pelo `pages.json`, na ordem do arquivo.
- [ ] Nome de cada página vindo do `displayName` do `page.json`, nunca de textbox.
- [ ] Páginas ocultas documentadas com a nota 🔒 certa (suporte × tooltip); página visível sem a nota.
- [ ] Visuais na ordem de leitura do inventário validado (faixa de 50 px em y, depois x).
- [ ] Visuais irrelevantes (textbox sem grupo, botão de navegação, decoração) ignorados.
- [ ] Sumário espelha exatamente as subseções reais, com links no formato do perfil de publicação.
- [ ] Separadores `---` entre seções.
- [ ] Seção de changelog manual, se existir em documento antigo, preservada byte a byte; nenhuma criada.

## 2. Dados técnicos

- [ ] DAX das medidas referenciadas consultado (contexto do modelo ou MCP).
- [ ] Relatório classificado como dentro ou fora do estilo da casa; aviso na seção 4.2 só se fora e
      ligado, uma única vez.

## 3. Filtros

- [ ] Só filtros com `Where` não vazio documentados em visuais.
- [ ] Cada slicer classificado como sincronizado ou não (✅ só com mais de uma página no mesmo grupo).
- [ ] Filtro adicional de slicer não sincronizado documentado.
- [ ] Slicer de escopo visual fora da tabela de filtros, descrito na seção 4.2.

## 4. Indicadores

- [ ] Grupos identificados por `textbox` com `parentGroupName`; título copiado literalmente.
- [ ] Indicador sem grupo listado sem bloco de título.
- [ ] Descrição em linguagem de negócio, começando com verbo em minúscula.
- [ ] `Regra` preenchida a partir do DAX real; `nenhuma` quando não há restrição; nunca em branco.
- [ ] `Informativo (i)` só onde existe imagem com tooltip; texto copiado do DAX.
- [ ] `Ajuda (?)` só onde existe `visualHeaderTooltip`; nunca fundida com o (i).

## 5. Gráficos e tabelas

- [ ] Descrição de uma frase, começando com "Apresenta" ("Exibe" em página de tooltip).
- [ ] Eixos com nome legível (o `displayName` da tela) e campo ou medida técnica.
- [ ] Eixo de valores com `Measure`; categoria e legenda com `Column`.
- [ ] `Filtros do visual` ausente quando não há condição real.
- [ ] `Regra` preenchida do DAX (ou `nenhuma`), como nos indicadores.
- [ ] Título do visual copiado como está, sem correção.

## 6. Formatação

- [ ] Seções 1 a 4 em bullets com rótulo em negrito; única tabela permitida é a do glossário.
- [ ] Glossário em tabela (`| Termo | Definição |`).
- [ ] Nenhum campo técnico sem nome legível.
- [ ] Medidas e campos em backticks.
- [ ] Sem ponto final em `Regra`, nome de medida e campo técnico.
- [ ] Nenhum `[TODO]` esquecido; os que sobraram estão listados na entrega.
- [ ] `validate_doc.py` rodado depois da última edição, sem erro.
