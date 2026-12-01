# Documento Complementar de Evolução do Sistema: Novas Funcionalidades e Alterações de Documentação

**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia do Maranhão (IFMA)  
**Disciplina:** Análise e Projeto de Sistemas II  
**Docente:** Profª. Eveline de Jesus Viana Sá  
**Projeto:** Vila Cachos AI — Totem Inteligente de Diagnóstico Capilar & Recomendação Personalizada de Cosméticos  
**Equipe:** Marcos Vinícius, Jordan, Rafael  
**Escopo do Documento:** Registro formal (*documento à parte*) das funcionalidades acrescentadas e das alterações/reconciliações realizadas na modelagem e documentação entre a entrega da **Avaliação 1** (29/10/2026) e a entrega final da **Avaliação 2**.

---

## 1. Identificação e Contexto da Evolução (Avaliação 1 → Avaliação 2)

Na entrega da **Avaliação 1** (apresentada em **29 de outubro de 2026**, cujos artefatos encontram-se preservados em [`faculdade_ifma/analise_e_projeto_sistemas_2/avaliacao_1/`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/faculdade_ifma/analise_e_projeto_sistemas_2/avaliacao_1/)), a equipe formalizou os requisitos, os casos de uso, o diagrama de classes e os seis diagramas de sequência (no padrão *Boundary–Controller–Entity* — BCE) do sistema **Vila Cachos AI**. Logo após essa etapa, o repositório consolidou a *baseline* técnica de transição no commit `4fdb8b6` (`09/11/2026` — `feat(vision): rejeicao robusta de outliers no motor de visao e classificador YOLO 4 classes`), a partir da qual o sistema passou por um ciclo intenso de implementação *full-stack*, endurecimento de segurança, otimização para infraestrutura restrita (Render 512 MB RAM + Vercel) e validação ponta a ponta.

Este documento descreve, com rastreabilidade direta para os *commits*, rotas, módulos e símbolos do código-fonte atual:
1. As **novas funcionalidades** incorporadas durante a implementação após a *baseline* `4fdb8b6`;
2. As **alterações e reconciliações na documentação** necessárias para eliminar ambiguidades da Avaliação 1 e alinhar integralmente os artefatos UML e arquiteturais ao software em produção.

### Linha do Tempo Resumida dos Marcos de Implementação (`4fdb8b6..HEAD`)

| Commit | Data | Marco Técnico |
| :--- | :--- | :--- |
| `4fdb8b6` | 09/11/2026 | *Baseline* pós-Avaliação 1: classificador YOLO de 4 classes e rejeição inicial de *outliers*. |
| `c366e6c` | 09/11/2026 | Suporte nativo a **ONNX Runtime** (`assets/best.onnx`) no `vision_engine.py` e filtro de cores biológicas. |
| `43d3246` / `0c47d01` | 11/11/2026 | Defesa em profundidade contra *outliers* e *fallback* local de couro cabeludo calvo em `totem-ui/src/lib/api.ts`. |
| `1323f53` / `c7f3964` | 14/11/2026 | Criação da rota `/admin` e isolamento de segurança removendo o botão administrativo da tela inicial do totem. |
| `ffeae5c` / `aa3d6a7` / `eeddab1` | 15/11/2026 | Mecanismo *Keep-Alive* (`/api/keep-alive`, pré-aquecimento no `__root.tsx`, GitHub Actions e CLI local). |
| `c126515` / `481595b` / `114275a` / `619e3d2` | 15/11/2026 | Catálogo oficial real com **27 cosméticos**, modularização de `/admin`, tema *Dark Luxury Salon Atelier* e modal acessível (`Esc` / *backdrop*). |
| `f7a7179` | 17/11/2026 | Implementação do *Dashboard Geral Executivo* como tela inicial de `/admin` e funil de 4 abas. |
| `2c8df49` | 19/11/2026 | Rastreabilidade completa de Análise 2: timeout `RNF-06` (15 min), compartilhamento `UC-05` (WhatsApp/QR Code), assets `.webp` e suíte E2E de **95 testes**. |
| `b774b23` | 30/11/2026 | Consolidação final dos entregáveis acadêmicos no repositório (`HEAD`). |

---

## 2. Novas Funcionalidades Inseridas Durante a Implementação

### 2.1 Painel Administrativo Completo (`/admin`) em 4 Abas com Tema *Dark Luxury Salon Atelier*

Embora os diagramas da Avaliação 1 previssem apenas consultas técnicas simples ao catálogo (`UC-06`) e à saúde do motor (`UC-07`), a implementação evoluiu para um **Painel do Gestor Técnico completo** na rota [`totem-ui/src/routes/admin.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/admin.tsx) (commits `1323f53`, `481595b`, `114275a` e `f7a7179`).

* **Arquitetura Modular e Carregamento Instantâneo:**
  * O módulo [`admin.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/admin.tsx) inicializa o estado em 0 ms com o catálogo canônico local (`CATALOGO_OFICIAL_27`) e métricas padrão de contingência, sincronizando em segundo plano via `Promise.all([obterHealth(), obterCatalogo()])` sem bloquear a interface em caso de *cold start* da API.
  * As abas secundárias (`TelemetriaTab`, `CatalogoTab`, `SimuladorTab`) e o modal (`ProductDetailModal`) são carregados sob demanda via `React.lazy` e `Suspense`, preservando o fracionamento de *chunks* JavaScript.
  * A identidade visual foi padronizada no tema **Dark Luxury Salon Atelier** (commit `114275a`), com superfície base `#0b120f`, cartões `#131d18` e tipografia/acentos em esmeralda e âmbar, além de cabeçalho dedicado ([`AdminHeader.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/AdminHeader.tsx)) e barra de navegação por abas ([`AdminNavigation.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/AdminNavigation.tsx)).

* **Estrutura em 4 Abas Funcionais (`AbaAdmin`):**
  1. **1. Visão Geral (Dashboard)** ([`DashboardGeralTab.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/DashboardGeralTab.tsx)): tela inicial executiva do painel, exibindo 4 macro KPIs (*Histórico de Atendimentos*, *Acervo Canônico 2024*, *Robustez RNF-12 (Silhouette)* e *Média Bayesiana do Salão*), um **Funil de Recomendação em 5 Estágios** com atalhos acionáveis, distribuição por marcas e curvaturas, vitrine dos 4 cosméticos carro-chefe (`PROD_01`, `PROD_02`, `PROD_03`, `PROD_06`) e cartões de navegação direta.
  2. **2. Telemetria & RNF-12** ([`TelemetriaTab.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/TelemetriaTab.tsx)): exibe em tempo real os indicadores retornados por `GET /health` — estado do motor, total de clientes na base, Média Bayesiana global (com amortecedor de Laplace $C=5.0$), *Silhouette Score* (`> 0.40`, validando a coesão dos clusters conforme o `RNF-12`), detalhamento clínico das 4 Personas do K-Means (`Persona 0` a `Persona 3`) e metadados da infraestrutura (Render 512 MB RAM).
  3. **3. Catálogo & Fórmulas** ([`CatalogoTab.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/CatalogoTab.tsx)): oferece alternância entre visualização em **Cards** e **Tabela Técnica**, busca textual por nome/marca/categoria, filtros por curvatura (`Tipo 2`, `Tipo 3`, `Tipo 4`) e por marca parceira, exibição das barras de afinidade terapêutica e acesso à ficha técnica completa de cada item.
  4. **4. Simulador Clínico (XAI)** ([`SimuladorTab.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/SimuladorTab.tsx)): ambiente interativo para o gestor ou tricologista auditar o motor híbrido (`POST /recommend?top_k=3`), configurando curvatura, porosidade, histórico químico e queixas para inspecionar o *Cluster* atribuído, os pesos reais da combinação convexa (corrigidos no commit `c03d61b`) e a justificativa explicável (XAI) de cada um dos 3 produtos prescritos.

---

### 2.2 Catálogo Oficial Real da Vila Cachos (27 Cosméticos, Assets `.webp` e Modal de Detalhes)

Durante a implementação (commits `c126515`, `481595b`, `619e3d2` e `2c8df49`), o acervo sintético inicial foi substituído integralmente pelo **Catálogo Oficial Real da Vila Cachos**:

* **27 Cosméticos Homologados (`PROD_01` a `PROD_27`):** definidos em [`catalog.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/catalog.py) (`CATALOGO_PRODUTOS`) e espelhados no frontend em [`totem-ui/src/lib/catalogo-oficial.ts`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/lib/catalogo-oficial.ts) (`CATALOGO_OFICIAL_27`), abrangendo **4 marcas parceiras** (*Arvensis*: 8 produtos; *Curly Care*: 8 produtos; *Deva Curl*: 7 produtos; *Kah-Noa*: 4 produtos) e 5 eixos de afinidade terapêutica (`TAXONOMIA_QUEIXAS`).
* **Otimização Gráfica para `.webp`:** no commit `2c8df49`, todas as fotografias dos produtos e a imagem principal do totem foram convertidas e otimizadas para o formato WebP — totalizando **25 arquivos `.webp`** em [`totem-ui/src/assets/produtos/`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/assets/produtos/) além da imagem de capa [`totem-ui/src/assets/hero.webp`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/assets/hero.webp) —, mapeados dinamicamente pela função `getImagemProduto()` em [`totem-ui/src/components/totem/product-images.ts`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/totem/product-images.ts) (incluindo correções de correspondência semântica para `PROD_14`, `PROD_17` e `PROD_21`, verificadas por testes automatizados em [`app-routing.test.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/test/app-routing.test.tsx)).
* **Modal Acessível de Ficha Técnica:** implementado em [`ProductDetailModal.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/admin/ProductDetailModal.tsx) (commit `619e3d2`), com atributos WAI-ARIA (`role="dialog"`, `aria-modal="true"`), exibição de curvaturas indicadas, peso no fio (`leve`, `medio`, `pesado`) e matriz de afinidade terapêutica (`0` a `1.0`), fechando com a tecla **`Escape`**, clique no *backdrop* externo ou botão dedicado, além de bloquear a rolagem da página subjacente enquanto aberto.

---

### 2.3 Isolamento de Segurança de Rotas e Timeout de Inatividade (`RNF-06`)

* **Segregação Estrita de Rotas Públicas vs. Administrativas:** no commit `c7f3964`, o botão de acesso ao painel administrativo foi removido da tela inicial do totem ([`Inicio.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/totem/Inicio.tsx)), evitando que clientes operando o equipamento físico em área pública acessem a interface de gestão. As rotas da cliente limitam-se a `/` ([`totem-ui/src/routes/index.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/index.tsx)) e `/totem` ([`totem-ui/src/routes/totem.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/totem.tsx)), enquanto a gestão técnica ocorre isoladamente em `/admin` ([`totem-ui/src/routes/admin.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/admin.tsx)). Esse isolamento e a preservação do *code-splitting* automático do TanStack Router são assegurados pelos testes em [`totem-ui/src/test/app-routing.test.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/test/app-routing.test.tsx).
* **Timeout de Inatividade de 15 Minutos (`RNF-06`):** implementado no controlador [`TotemFlow.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/totem/TotemFlow.tsx) (linhas 65–87, commit `2c8df49`). Sempre que `etapa !== "inicio"`, um `useEffect` monitora seis eventos de interação (`mousedown`, `mousemove`, `keydown`, `scroll`, `touchstart`, `click`) e reinicia um temporizador `TEMPO_INATIVIDADE_MS = 15 * 60 * 1000`. Ao expirar sem atividade, a função `reiniciar()` limpa o formulário, o perfil e o resultado em memória e retorna à tela inicial, concretizando a Exceção E1 do diagrama de sequência `UC-02`.

---

### 2.4 Motor de Visão Computacional YOLOv8 4 Classes via ONNX Runtime, Filtro Biológico e Defesa em Profundidade

Entre os commits `4fdb8b6`, `c366e6c`, `4143757`, `43d3246`, `0c47d01` e `2c8df49`, o módulo [`vision_engine.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/vision_engine.py) e seu cliente em [`totem-ui/src/lib/api.ts`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/lib/api.ts) passaram por uma reengenharia voltada à execução leve em produção e à eliminação de falsos positivos:

* **Inferência ONNX Runtime em Produção (`assets/best.onnx`):** a classe `YoloHairClassifier` prioriza o carregamento *lazy* e *thread-safe* de [`assets/best.onnx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/assets/best.onnx) via `onnxruntime>=1.17.0` (`CPUExecutionProvider`), configurando `SessionOptions` com `intra_op_num_threads = 1`, `inter_op_num_threads = 1`, `enable_cpu_mem_arena = False` e `enable_mem_pattern = False` para respeitar o teto de 512 MB de RAM do Render sem depender do PyTorch em produção (mantendo `assets/best.pt` e a análise morfológica como *fallbacks*).
* **Classificação Neural em 4 Classes:** o método `_predict_onnx()` aplica pré-processamento compatível com Ultralytics (`Resize` mantendo proporção para menor dimensão 224 + `CenterCrop(224, 224)` + normalização `[0, 1]`) e classifica entre **4 classes** (`0: careca_sem_cabelo`, `1: tipo_2_ondulado`, `2: tipo_3_cacheado`, `3: tipo_4_crespo`), rejeitando automaticamente a imagem (`cabelo_detectado: False`) se a classe predita indicar ausência de cabelo, se `p_careca >= 0.20` ou se `p_cabelo_total < 0.50`.
* **Filtro Biológico e Rejeição de Outliers:** antes da inferência neural, `_extrair_metricas_morfologicas()` e `_verificar_presenca_mechas()` avaliam 8 critérios determinísticos para bloquear imagens inválidas: superfícies lisas (`densidade_bordas < 0.020` ou `frizz_metric < 18.0`), calvície (`skin_ratio > 0.35` e `upper_density < 0.028`), cores não biológicas (`unnatural_ratio` para azul/ciano, verde neon e magenta), superfícies planas (`flat_ratio > 0.78`), documentos impressos (`white_ratio` elevado com baixa saturação), grades/tabelas ortogonais (`ortho_ratio > 0.36`), catálogos/impressos densos e ruído digital extremo. Em [`routers/vision.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/routers/vision.py), somam-se validação MIME, limite de 10 MB, verificação de *magic bytes* (JPEG/PNG/WebP), sanitização de nome de arquivo e coleta explícita de memória (`gc.collect()`), além da proteção contra *Decompression Bomb* (`Image.MAX_IMAGE_PIXELS = 10_000_000`) e bloqueio SSRF para `YOLO_REMOTE_URL` em `vision_engine.py`.
* **Defesa em Profundidade no Frontend e Fallback Manual:** em [`totem-ui/src/lib/api.ts`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/lib/api.ts), `diagnosticarImagem()` implementa a heurística local `topoPareceCalvo()` (analisa os 35% superiores da imagem em *canvas* 96×96 quando um backend legado omite `cabelo_detectado`) e validação morfológica defensiva (`densidade < 0.025 || frizz < 15.0`). Quando `cabelo_detectado === false` ou ocorre indisponibilidade de rede, [`PassoCurvatura.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/totem/PassoCurvatura.tsx) exibe aviso amigável e mantém desbloqueada a seleção manual da curvatura (Ondulado Tipo 2, Cacheado Tipo 3 ou Crespo Tipo 4), preservando o fluxo *Human-in-the-Loop*.

---

### 2.5 Compartilhamento da Rotina (`UC-05`) e Mecanismo *Keep-Alive*

* **Compartilhamento da Rotina Pós-Diagnóstico:** implementado em [`totem-ui/src/components/totem/Resultado.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/components/totem/Resultado.tsx) (commit `2c8df49`), o bloco de fidelização ao final da prescrição disponibiliza:
  * **Envio direto para o WhatsApp:** constrói a URL `https://api.whatsapp.com/send?text=...` contendo o diagnóstico da persona e os 3 cosméticos recomendados com suas respectivas categorias e justificativas XAI (`motivo`);
  * **Exibição de QR Code no Totem:** botão `"Exibir QR Code"` / `"Ocultar QR Code"` que renderiza o código escaneável apontando para `linkWhatsApp`, permitindo que a cliente leve sua rotina no celular sem precisar digitar dados pessoais ou número de telefone no equipamento compartilhado.
* **Infraestrutura *Keep-Alive* Anti-Hibernação:** para contornar a hibernação após 15 minutos de ociosidade no plano gratuito do Render (commits `ffeae5c`, `aa3d6a7` e `eeddab1`), foram implantadas quatro camadas complementares:
  1. **Interceptador SSR `/api/keep-alive`** em [`totem-ui/src/server.ts`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/server.ts): ao receber `GET /api/keep-alive`, realiza requisição `GET https://vila-cachos-ai.onrender.com/` e devolve JSON com `render_status`, `latency_ms` e `timestamp`;
  2. **Pré-aquecimento preemptivo no navegador** em [`totem-ui/src/routes/__root.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/routes/__root.tsx): dispara `pingBackend()` (`GET ${API_URL}/`) imediatamente na abertura do totem e mantém intervalo periódico de `60_000` ms;
  3. **Workflow agendado no GitHub Actions** ([`.github/workflows/keep_alive_render.yml`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/.github/workflows/keep_alive_render.yml)): executa `cron: "*/10 * * * *"` (e `workflow_dispatch`), pingando `/` e `/health` da API no Render;
  4. **Daemon CLI local** em [`scripts/keep_alive_render.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/scripts/keep_alive_render.py) (com atalhos [`scripts/keep_alive.ps1`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/scripts/keep_alive.ps1) e [`scripts/keep_alive.bat`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/scripts/keep_alive.bat)). Além disso, no commit `eeddab1`, configurações incompatíveis com o plano *Hobby* da Vercel foram removidas de [`vercel.json`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/vercel.json) e [`totem-ui/vercel.json`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/vercel.json) para assegurar *deploys* contínuos sem bloqueios.

---

### 2.6 Suíte Automatizada de Testes E2E (95 Cenários em `tests/e2e/`)

No commit `2c8df49`, foi estruturada uma suíte automatizada *Opaque-Box* de **95 cenários de teste** em [`tests/e2e/`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/), orquestrada por [`tests/e2e/run_e2e.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/run_e2e.py) e apoiada por [`tests/e2e/infra.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/infra.py) e [`tests/e2e/fluxo_totem.e2e.js`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/fluxo_totem.e2e.js):

| Tier | Módulo | Quantidade de Testes | Escopo Verificado |
| :--- | :--- | :---: | :--- |
| **Tier 1** | [`test_tier1_core.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/test_tier1_core.py) | **40** | Comportamentos principais positivos das funcionalidades F1–F8 (rotas de saúde, catálogo de 27 itens, K-Means, visão, feedback). |
| **Tier 2** | [`test_tier2_boundaries.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/test_tier2_boundaries.py) | **41** | Análise de valor limite, entradas inválidas (`400`, `405`, `413`, `415`, `422`), rejeições de visão (pele/banner/grade) e segurança. |
| **Tier 3** | [`test_tier3_pairwise.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/test_tier3_pairwise.py) | **8** | Interações cruzadas entre camadas e efeito real da recalibração bayesiana após `POST /feedback`. |
| **Tier 4** | [`test_tier4_scenarios.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/e2e/test_tier4_scenarios.py) | **6** | Cenários reais ponta a ponta em navegador *headless* (CDP) integrado ao frontend Vite e backend FastAPI. |
| **Total** | `tests/e2e/` | **95** | Protegido por `CsvBackupGuard` (verificação SHA-256 de [`data/dataset_historico_vila_cachos.csv`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/data/dataset_historico_vila_cachos.csv)) e `--verify-build-splits`. |

Essa suíte soma-se aos testes unitários e de segurança em [`tests/test_repository.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/test_repository.py), [`tests/test_security_matrix.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/tests/test_security_matrix.py), [`test_api.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/test_api.py) e [`totem-ui/src/test/app-routing.test.tsx`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/totem-ui/src/test/app-routing.test.tsx).

---

## 3. Alterações e Reconciliações na Documentação Durante a Implementação

### 3.1 Padronização da Numeração dos Casos de Uso (`UC-01`..`UC-07`)

Durante a transição entre a Avaliação 1 e a consolidação final dos diagramas de Análise 2, identificou-se que quatro artefatos da fase inicial utilizavam numerações divergentes para os mesmos casos de uso — inclusive com conflito interno dentro do próprio PDF da Avaliação 1 ([`DOCUMENTACAO_COMPLETA_AVALIACAO_1_ANALISE_II.pdf`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/faculdade_ifma/analise_e_projeto_sistemas_2/avaliacao_1/DOCUMENTACAO_COMPLETA_AVALIACAO_1_ANALISE_II.pdf), gerado por [`scripts/gerar_documentacao_analise_2_pdf.py`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/scripts/gerar_documentacao_analise_2_pdf.py), onde a tabela de casos de uso seguia `docs/modelagem_uml.md`, mas a seção dos diagramas de sequência já seguia `diagramas/sequencias.drawio`).

A tabela a seguir registra explicitamente a divergência histórica e a **numeração canônica adotada na Avaliação 2** (presente em [`diagramas/sequencias.drawio`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/diagramas/sequencias.drawio), [`diagramas/README.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/diagramas/README.md), [`diagramas/GUIA_APRESENTACAO_DIAGRAMAS_ANALISE_2.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/diagramas/GUIA_APRESENTACAO_DIAGRAMAS_ANALISE_2.md) e nos arquivos `diagramas/UC02..UC07*.mermaid`):

| Caso de Uso Funcional | [`docs/contexto_atores_casos_uso.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/docs/contexto_atores_casos_uso.md) | [`docs/modelagem_uml.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/docs/modelagem_uml.md) (Diagrama) | [`CONTEUDO_SLIDES_CANVA_AVALIACAO_1.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/faculdade_ifma/analise_e_projeto_sistemas_2/avaliacao_1/CONTEUDO_SLIDES_CANVA_AVALIACAO_1.md) | Padrão Canônico Consolidado (Análise 2 / `diagramas/*.mermaid` & `sequencias.drawio`) |
| :--- | :--- | :--- | :--- | :--- |
| **Acolhimento inicial no Totem** | Implícito em `UC01` | Implícito em `UC-01` | `UC-01`: Iniciar Atendimento no Totem | **`UC-01`**: Acolhimento / Início do Atendimento no Totem (`Inicio.tsx`) |
| **Preenchimento da Anamnese (+ Foto/Fallback)** | `UC01`: Realizar Anamnese Capilar | `UC-01`: Realizar Anamnese Capilar *(obs.: na Seção 3, `UC-01` nomeava Geração de Diagnóstico)* | `UC-02`: Diagnóstico Fotográfico (`UC-02.1` Fallback) + `UC-03`: Questionário Capilar | **`UC-02`**: Preencher anamnese capilar (inclui captura visual YOLO e *fallback* manual em `PassoCurvatura.tsx` + `Anamnese.tsx`) |
| **Processamento do Motor Híbrido** | `UC02`: Gerar Recomendações Personalizadas | `UC-02`: Gerar Diagnóstico e Recomendação | `UC-04`: Gerar Recomendação Híbrida | **`UC-03`**: Gerar recomendação híbrida (`POST /recommend`, `VilaCachosRecommender`) |
| **Exibição do Diagnóstico e XAI** | `UC03`: Visualizar Recomendações e XAI | `UC-03`: Visualizar Top 3 Produtos e XAI | `UC-05`: Visualizar Rotina & Enviar por QR Code / WhatsApp | **`UC-04`**: Visualizar diagnóstico e recomendações (`Resultado.tsx` e `ProdutoCard.tsx`) |
| **Avaliação (Feedback) e Compartilhamento** | `UC04`: Registrar Avaliação Pós-Atendimento | `UC-04`: Registrar Avaliação + `UC-05`: Recalibrar Média Bayesiana *(Seção 3: `UC-02`)* | `UC-06`: Avaliar Recomendação Recebida | **`UC-05`**: Registrar feedback de produto (`POST /feedback`, recalibração bayesiana) e compartilhamento da rotina WhatsApp/QR Code (`Resultado.tsx`) |
| **Consulta ao Catálogo Oficial** | `UC05`: Consultar Catálogo de Cosméticos | `UC-07`: Consultar Catálogo Oficial | `UC-07`: Gerenciar Catálogo de Cosméticos | **`UC-06`**: Consultar catálogo (`GET /catalogo` e aba Catálogo em `/admin`) |
| **Monitoramento de Saúde e Métricas** | `UC06`: Monitorar Saúde e Métricas | `UC-06`: Monitorar Métricas e Clusters | Implícito na atuação do Gestor (Slide 3/11) | **`UC-07`**: Monitorar saúde e métricas (`GET /health`, aba Telemetria & `RNF-12` em `/admin`) |
| **Timeout / Limpeza de Sessão (15 min)** | `UC07`: Gerenciar Sessão e Inatividade | Exceção `FE-01` em `UC-01` | Requisito `RNF-03` e Cenário 05 | Requisito **`RNF-06`** (Exceção `E1` integrada ao fluxo `UC-02` em `TotemFlow.tsx`) |

---

### 3.2 Expansão Formal do Escopo de RFs, RNFs e Atores

A comparação entre o documento inicial de escopo ([`docs/contexto_atores_casos_uso.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/docs/contexto_atores_casos_uso.md)), os artefatos da Avaliação 1 e o guia consolidado ([`diagramas/GUIA_APRESENTACAO_DIAGRAMAS_ANALISE_2.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/diagramas/GUIA_APRESENTACAO_DIAGRAMAS_ANALISE_2.md)) evidencia três expansões formais de escopo durante o projeto:

1. **Inclusão do Subsistema de Visão Computacional (YOLOv8 ONNX de 4 Classes):**
   * Na primeira versão do escopo (`docs/contexto_atores_casos_uso.md`, Seção 3.2, item 4), o diagnóstico por imagens/CNNs constava explicitamente como **fora de escopo** ("NÃO realiza Diagnóstico por Processamento de Imagens / Visão Computacional").
   * Já na Avaliação 1 (`CONTEUDO_SLIDES_CANVA_AVALIACAO_1.md`) e na implementação final, o **Subsistema de Visão Computacional** foi incorporado como ator/serviço de apoio integrado ao `UC-02`, evoluindo até a versão de produção com modelo **YOLOv8 de 4 classes** em ONNX Runtime (`assets/best.onnx`), filtro biológico (`vision_engine.py`) e defesa anti-calvície no frontend (`api.ts`).
2. **Ampliação do Papel do Ator *Gestor do Salão / Responsável Técnico*:**
   * Originalmente restrito à leitura passiva do endpoint `/health` (`docs/contexto_atores_casos_uso.md`, Ator 4), o Gestor passou a operar uma interface administrativa completa em `/admin` com **4 abas** (*Dashboard Geral Executivo*, *Telemetria & RNF-12*, *Catálogo & Fórmulas* e *Simulador Clínico XAI*), cobrindo `UC-06`, `UC-07` e auditoria experimental das recomendações.
3. **Expansão e Reconciliação dos Requisitos (`RF-01`..`RF-22` e `RNF-01`..`RNF-12`):**
   * Os 5 RFs sintéticos dos slides da Avaliação 1 (ou `RF-01`..`RF-15` do PDF da Avaliação 1) foram detalhados na matriz de rastreabilidade de Análise 2 (`diagramas/GUIA_APRESENTACAO_DIAGRAMAS_ANALISE_2.md` e `docs/diagramas_sequencia_drawio.md`) até **`RF-22`** (incluindo integridade referencial de catálogo no feedback `RF-14`, re-predição de cluster `RF-15`, persistência imediata em CSV `RF-16`, consulta ao catálogo `RF-17`, endpoint de saúde `RF-18`, reinício de sessão `RF-19` e validações de estado do motor `RF-22`).
   * Nos Requisitos Não Funcionais, houve reconciliação explícita de identificadores: nos artefatos da Avaliação 1, o *timeout* de 15 minutos aparecia listado como `RNF-03` e o *Rate Limiting* como `RNF-04` (nos slides) ou `RNF-02` (no PDF). Na documentação consolidada de Análise 2 e no código (`TotemFlow.tsx`, `TelemetriaTab.tsx`, `UC02..UC07.mermaid`), a numeração foi padronizada até **`RNF-12`**:
     * **`RNF-01`**: Latência de inferência do motor de recomendação em tempo real (`< 1,5s` / `< 2s`);
     * **`RNF-03`**: *Rate Limiting* via SlowAPI (`10/minute` em `/recommend` e `/feedback`; `20/minute` em `/diagnostico/imagem`);
     * **`RNF-06`**: *Timeout* automático de inatividade de **15 minutos** no Totem (`TotemFlow.tsx`), destruindo a sessão temporária por privacidade;
     * **`RNF-08`**: Disponibilidade e rota independente de monitoramento (`/health`);
     * **`RNF-11`**: Manutenibilidade e separação estrita do catálogo oficial (`catalog.py` e `catalogo-oficial.ts`);
     * **`RNF-12`**: Qualidade científica dos clusters validada por *Silhouette Score* (`> 0.40`).

---

### 3.3 Atualização da Arquitetura Documentada (`SOFTWARE_ARCHITECTURE.md`)

O documento [`docs/architecture/SOFTWARE_ARCHITECTURE.md`](file:///home/marcos/Documentos/vila-cachos-IA/vila-cachos-ai/docs/architecture/SOFTWARE_ARCHITECTURE.md) foi atualizado na Avaliação 2 para refletir a arquitetura *full-stack* real em produção, corrigindo omissões da versão anterior:

* **Inclusão Completa da Camada Frontend `totem-ui`:** o diagrama Mermaid arquitetural deixou de representar a interface como um único bloco genérico e passou a explicitar o subgrafo `Client_Vercel (Frontend & Edge SSR - Vercel / totem-ui)`, separando rotas de cliente (`/` e `/totem` via `TotemFlow.tsx`), rota de gestão (`/admin` com 4 abas *lazy-loaded*), catálogo local canônico (`catalogo-oficial.ts`), cliente HTTP com defesa anti-calvície (`api.ts`) e servidor SSR com `/api/keep-alive` (`server.ts`).
* **Incorporação do 5º *Bounded Context* e do Pipeline de 6 Estágios:** além dos 4 contextos originais centrados no backend, foi formalizado o contexto **Experiência do Totem e Gestão Técnica (`totem-ui`)**, bem como a integração do `YoloHairClassifier` com **ONNX Runtime** (`assets/best.onnx`) e os fluxos externos de *Keep-Alive* (`.github/workflows/keep_alive_render.yml` e `scripts/keep_alive_render.py`).
* **Saneamento da Árvore de Arquivos:** foram removidas referências defasadas (como `.agents/` e `tests/test_api.py`) e incorporados os caminhos reais do repositório atual, incluindo `totem-ui/src/assets/produtos/` (`.webp`), `totem-ui/src/components/admin/*`, `tests/e2e/` (4 *tiers*, 95 cenários), `tests/test_security_matrix.py`, `test_api.py` na raiz e `faculdade_ifma/analise_e_projeto_sistemas_2/avaliacao_2/`.
