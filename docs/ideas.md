# Ideias de ferramenta

Lista simples do que ainda **não foi construído**. Não há estado nem prioridade formal: quando uma
ideia virar trabalho, ela sai daqui para um spec (`docs/working-method.md` §1). Tudo abaixo é
hipótese a conferir, não resposta.

> **Estilo da casa** — convenção do cliente, quando houver, prevalece.

## Temas

- **`dark_theme`:** tema escuro derivado do `default_theme` (mesma estrutura, escala de cinzas
  invertida, contraste conferido nos visuais da galeria). Cada tema nomeado leva semver, seção
  própria no `plugins/pbi-forge/themes/CHANGELOG.md` e tag `<tema>-vX.Y.Z`.
- **`sober_theme`:** tema sóbrio, de baixa saturação, para público que prefere pouca cor.

## Ferramentas do plugin

- **Biblioteca de SVG (ícones e fundos).** Hoje cada relatório embute os próprios SVGs em
  `StaticResources/`. Desenho cru: pasta plana `icons/` e `backgrounds/` em kebab-case com sufixo
  `-filled` ou `-outline`; nome da biblioteca preservado no nome que o PBIP registra, para que um
  `grep` ache os relatórios que usam cada item; pipeline copiar, colorir (trocar `currentColor` pelo
  hex do tema), `svgo` e registrar; "lint de SVG" antes de entrar (kebab-case, canvas único da
  família, cor da paleta, sem BOM, sem raster embutido, sem `<text>`). Versionar como o tema.
- **Higiene de repositório PBIP:** `logicalId` duplicado, `definition.pbir` órfão, mesmo nome e tipo
  por pasta conectada, caminho com mais de 250 caracteres, `.tmdl` com caixa diferente do objeto.
- **Checagens mecânicas antes do PR** (local ou CI): `logicalId` duplicado, caractere de controle em
  arquivo gerado, JSON ou TMDL que não faz parse, `validate` diferencial contra a principal, arquivo
  de dado entrando no repositório, validação dos documentos alterados. Começar local (comando ou
  pre-commit) e promover a CI se for esquecida; teste barato antes de decidir: rodar as checagens
  sobre o histórico da principal.
- **Avaliação de impacto em documentação pelo diff do relatório:** gerar o inventário antes e
  depois, classificar as diferenças em estrutural (pede documento: visual ou página novo ou
  removido, campo ou medida trocado, filtro, título) e cosmético (posição, cor, tamanho), cruzar o
  estrutural com as seções do documento e dar o veredito.
- **Reapontar campos entre tabelas** (visual, bookmarks, `queryRef`, seletores de cor, filtros
  salvos) e **diff de modelos irmãos** (TMDL normalizado por rename) e de visuais equivalentes entre
  páginas.
- **Checagem de estado salvo em slicer** (busca preenchida, hierarquia expandida) e de visuais na
  mesma posição e camada.
- **Migração de cartões legados** (`card`, `multiRowCard`) para `cardVisual`: script com *dry-run* e
  classificação padrão e não padrão, piloto e ondas; `multiRowCard` caso a caso. O `validate` não
  acusa o legado, então o ganho é padronização: pese contra o custo de conferência visual (a
  alternativa é converter só quando o relatório já estiver sendo alterado).
- **Auditoria de mapa legado:** o visual `map` (Bing) foi substituído pelo Azure Maps; relatório
  herdado pode tê-lo, inclusive dentro de bookmarks. Serve de checklist de modernização.
- **Mapa por camada de tiles:** índice de vegetação ou imagem não se calcula com visual nativo; a
  via seria a camada de tiles do Azure Maps apontando para imagens publicadas por servidor externo.
  Nunca testado.
- **Ferramentas derivadas de lições:** inventário de projetos (naturezas, `.pbip` faltando, PBIR
  legado); contagem de `visualType` e de valores praticados por propriedade num conjunto de
  relatórios; exportação de linhas de dois Desktops por ADOMD para comparar fora do contexto do
  agente; loop validar, recarregar e screenshot embutido nas skills.

## Comandos de fluxo

- **`/resume`:** "onde eu parei?". Lê o plano e as notas do trabalho, a branch e a worktree,
  `git status`, últimos commits e PR aberto, e devolve um resumo curto com o próximo passo. Só
  depende do que está versionado, e é o mais barato.
- **`/start-bi-project`:** a partir de transcrição ou levantamento, rodadas de perguntas (público,
  decisões que o painel apoia, fontes, grão, RLS, páginas), spec travado com gate de aprovação antes
  de qualquer arquivo e *scaffold* do PBIP a partir do template em branco com o tema. Decisões
  abertas: comando (explícito, previsível) ou skill (dispara pela descrição); onde moram.

## Estudos e processos

- **Viabilidade de IA e Copilot no Power BI** (pergunta recorrente de cliente). Roteiro: (a)
  inventário: SKU e tamanho da capacidade (A, F, P), região, quem gerencia e paga, licenças, *tenant
  settings* de Copilot e Azure OpenAI (inclusive processamento fora da região), modelo de embed
  (*app owns data* ou *user owns data*); (b) hipóteses a conferir na documentação da Microsoft:
  Copilot exige capacidade paga F2 ou P1 ou maior e não roda em SKU A nem em trial; provavelmente não
  é suportado em *embed for customers*; consome CU; o dado vai para o Azure OpenAI, possivelmente
  fora do país; qualidade depende de preparar o modelo (descrições, sinônimos, instruções de IA,
  respostas verificadas), e `linguisticMetadata` apagado por ferramenta destrói isso; visuais de IA
  clássicos (influenciadores-chave, árvore de decomposição, anomalias, narrativa inteligente, Q&A)
  funcionam em Embedded, mas parte pode estar em descontinuação; (c) caminhos: Copilot embedded,
  visuais clássicos, texto de *insights* gerado fora do Power BI e gravado no DW, Copilot só para
  uso interno; (d) perguntas ao cliente: chat ou texto, quem lê, sob demanda ou periódico, idioma,
  aceite de processamento por IA fora do país, orçamento. Só teste se uma hipótese decisiva não se
  resolver na documentação.
- **Pastas de trabalho por painel** (`assets/` e `queries/` ao lado do projeto, nomeadas pelo
  projeto, com `.sql`, `.pq` e `.dax` versionados e o caminho-base configurável por máquina) para que
  a sessão ache os arquivos sem receber o caminho. Dado (`.pbix`, extração) fica fora.
- **Monitor de relatório ativo sem acesso:** relatório de governança sobre o log de atividade do
  Power BI (Admin API ou métricas de uso) que sinaliza relatório ativo sem acesso há N dias.
