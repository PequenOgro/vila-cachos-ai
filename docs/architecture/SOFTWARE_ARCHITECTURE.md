# Arquitetura de Software - Vila Cachos AI

Este documento detalha os padrões arquiteturais, contextos delimitados (*Bounded Contexts*), fluxos de execução e a árvore atualizada de arquivos do ecossistema **Vila Cachos AI** (*Full-Stack*).

---

## 1. Visão Geral da Arquitetura

O sistema adota **Clean Architecture**, princípios de **Domain-Driven Design (DDD)** e o padrão **BCE (*Boundary–Controller–Entity*)**, acoplados a um pipeline híbrido de recomendação em 6 estágios (*Source → Hydrator → Filter → Scorer → Selector → SideEffect*) e a um módulo de Visão Computacional com inferência neural em **ONNX Runtime**.

```mermaid
graph TD
    subgraph Client_Vercel [Frontend & Edge SSR - Vercel / totem-ui]
        R_ROOT["Rotas Cliente: / e /totem (TotemFlow.tsx)"]
        R_ADMIN["Rota Gestão: /admin (4 Abas Lazy-Loaded)"]
        COMP_T["Componentes Totem: Anamnese, PassoCurvatura, Resultado, ProdutoCard"]
        COMP_A["Componentes Admin: Dashboard, Telemetria, Catálogo, Simulador + Modal"]
        LIB_CAT["totem-ui/src/lib/catalogo-oficial.ts (27 cosméticos canônicos)"]
        LIB_API["totem-ui/src/lib/api.ts (Cliente HTTP + Defesa Anti-Calvície)"]
        SRV_KA["totem-ui/src/server.ts (SSR + Keep-Alive /api/keep-alive)"]

        R_ROOT --> COMP_T
        R_ADMIN --> COMP_A
        COMP_T --> LIB_API
        COMP_A --> LIB_API
        COMP_A --> LIB_CAT
        R_ADMIN --> LIB_CAT
    end

    GHA["GitHub Actions / scripts/keep_alive_render.py"] -->|Ping periódico| SRV_KA
    GHA -->|GET / e /health| API
    SRV_KA -->|GET /| API
    LIB_API -->|HTTP / REST JSON & Multipart| API["api.py: FastAPI Entrypoint + SecurityHeadersMiddleware + SlowAPI"]

    subgraph Apresentacao [Camada de Apresentação / Routers - Render]
        API --> DEP["dependencies.py (DI Thread-Safe & Rate Limiter)"]
        API --> R_Health["routers/health.py (GET /, GET /health)"]
        API --> R_Catalog["routers/catalog.py (GET /catalogo)"]
        API --> R_Rec["routers/recommendation.py (POST /recommend, POST /feedback)"]
        API --> R_Vision["routers/vision.py (POST /diagnostico/imagem)"]
    end

    subgraph Dominio_Contratos [Domínio & Contratos Pydantic]
        R_Rec --> SCH_Rec["schemas/recommendation.py"]
        R_Vision --> SCH_Vis["schemas/vision.py"]
        R_Health --> SCH_Hlt["schemas/health.py"]
        R_Rec --> CAT["catalog.py (Taxonomia & 27 Cosméticos Oficiais)"]
        R_Catalog --> CAT
    end

    subgraph Motores_IA [Motores de Inteligência Artificial]
        R_Rec --> REC["recommender_engine.py (K-Means 8D + Score Híbrido Bayesiano + XAI)"]
        R_Vision --> VIS["vision_engine.py (YOLOv8 4 Classes + Morfologia OpenCV)"]
        VIS --> ONNX["assets/best.onnx (ONNX Runtime) / fallback best.pt"]
    end

    subgraph Persistencia [Camada de Persistência / DIP]
        DEP --> REPO_IF["repositories/feedback_repository.py: FeedbackRepository (ABC)"]
        R_Rec --> REPO_IF
        REPO_IF --> REPO_CSV["CsvFeedbackRepository (Sanitização OWASP CSV Injection)"]
        REPO_CSV --> CSV[("data/dataset_historico_vila_cachos.csv (1.083+ registros)")]
    end
```

---

## 2. Pipeline do Motor Híbrido em 6 Estágios

O `VilaCachosRecommender` (`recommender_engine.py`) executa o ciclo clássico de sistemas de recomendação em produção:

1. **Source**: Carrega a matriz terapêutica oficial (`CATALOGO_PRODUTOS` em `catalog.py` com 27 cosméticos) e a base histórica (`FeedbackRepository.obter_historico()`).
2. **Hydrator**: Recebe o vetor tricológico de 8 dimensões (`ClienteProfile`), normaliza via `StandardScaler` e infere a persona clínica via `KMeans(n_clusters=4)` (`prever_cluster`).
3. **Filter**: Verifica compatibilidade de curvatura (`curvaturas_indicadas`) e penaliza formulações pesadas (`peso_fio == "pesado"`) para fios ondulados (`curvatura == 2`) em `_calcular_score_conteudo`.
4. **Scorer**: Combina de forma convexa o score *Knowledge-Based* ($\text{score\_conteudo}$) com a Média Bayesiana Amortecida do cluster ($\text{score\_bayesiano}$ em `_calcular_score_bayesiano`, com constante a priori $C = 5.0$) usando peso adaptativo $\alpha = \min(0.60, n_{\text{cluster}} / 100)$.
5. **Selector**: Ordena os candidatos por `score_final` decrescente, seleciona o Top-$K$ (`top_k=3` por padrão) e anexa a justificativa explicável (XAI) e estrelas estimadas.
6. **SideEffect**: Fecha o ciclo de aprendizado contínuo em `POST /feedback`, atualizando o `df_historico` em memória (`registrar_feedback`), recalculando a média global e persistindo em disco via `CsvFeedbackRepository.salvar_feedback()`.

---

## 3. Bounded Contexts (Contextos Delimitados)

1. **Contexto de Experiência do Totem e Gestão Técnica (`totem-ui`)**:
   - Separa estritamente a jornada da cliente (`/` e `/totem` via `TotemFlow.tsx`, com anamnese em 4 passos, timeout de inatividade de 15 minutos — RNF-06 — e compartilhamento WhatsApp/QR Code) do painel administrativo (`/admin` em `admin.tsx`).
   - O painel `/admin` opera em **4 abas** (*1. Visão Geral (Dashboard)*, *2. Telemetria & RNF-12*, *3. Catálogo & Fórmulas*, *4. Simulador Clínico (XAI)*), com `ProductDetailModal.tsx`, catálogo local canônico de contingência (`catalogo-oficial.ts` com 27 produtos e assets `.webp`), e interceptor SSR `/api/keep-alive` (`src/server.ts`).
2. **Contexto de Recomendação e Segmentação**:
   - Responsável pelo agrupamento de personas (`KMeans` em $\mathbb{R}^8$ normalizado por `StandardScaler`), scoring híbrido (*Knowledge-Based* + *Bayesian Feedback*), justificativas XAI e cálculo de métricas científicas (Silhouette Score e Inércia em `avaliar_qualidade_clusters`).
   - Componentes: `recommender_engine.py`, `routers/recommendation.py`, `schemas/recommendation.py`.
3. **Contexto de Catálogo e Farmacologia Cosmética**:
   - Responsável pela taxonomia oficial de 5 queixas (`TAXONOMIA_QUEIXAS`) e pelos 27 cosméticos reais da Vila Cachos (`CATALOGO_PRODUTOS`), com curvaturas indicadas (2, 3, 4), peso do fio (`leve`, `medio`, `pesado`) e matriz de afinidades.
   - Componentes: `catalog.py`, `routers/catalog.py`, `totem-ui/src/lib/catalogo-oficial.ts`.
4. **Contexto de Visão Computacional (Diagnóstico Visual)**:
   - Responsável pela inferência de curvatura, frizz e porosidade aparente a partir de fotos, com modelo **YOLOv8 de 4 classes** (`0: careca_sem_cabelo`, `1: tipo_2_ondulado`, `2: tipo_3_cacheado`, `3: tipo_4_crespo`) executado via **ONNX Runtime** (`assets/best.onnx`, fallback PyTorch `best.pt` e extrator morfológico OpenCV/NumPy), validação de magic bytes, proteção contra Decompression Bomb (`MAX_IMAGE_PIXELS`), filtro biológico (`_verificar_presenca_mechas`), defesa em profundidade no frontend (`topoPareceCalvo` em `api.ts`) e fluxo *Human-in-the-Loop* (`PassoCurvatura.tsx`).
   - Componentes: `vision_engine.py`, `routers/vision.py`, `schemas/vision.py`.
5. **Contexto de Persistência e Auditoria (DIP)**:
   - Interface abstrata `FeedbackRepository` (ABC) e implementação `CsvFeedbackRepository` com `RLock`, cache em memória e sanitização contra *CSV Formula Injection* (`sanitizar_campo_csv`).
   - Componentes: `repositories/feedback_repository.py`, `dependencies.py`.

---

## 4. Árvore Estruturada de Arquivos

```text
├── .github/
│   └── workflows/
│       └── keep_alive_render.yml        # Cron (*/10 * * * *) para evitar hibernação no Render
├── assets/                              # Pesos neurais (.onnx, .pt) e gráficos científicos
│   ├── best.onnx                        # Modelo YOLOv8 4 classes otimizado para ONNX Runtime
│   ├── best.pt                          # Checkpoint PyTorch de 4 classes
│   ├── best_3classes_backup.pt          # Backup legado de 3 classes
│   └── yolov8n-cls.pt                   # Backbone base YOLOv8n-cls
├── colab/                               # Notebooks e servidor remoto de treino/GPU
├── data/                                # Base analítica histórica
│   └── dataset_historico_vila_cachos.csv
├── diagramas/                           # Diagramas UML (Mermaid, draw.io, PDFs e guia)
├── docs/                                # Documentação técnica, UAT, TCC e ADRs
│   ├── architecture/
│   │   ├── adr-001-clean-architecture-persistence-and-routers.md
│   │   └── SOFTWARE_ARCHITECTURE.md
│   ├── modelagem_dados_classes.md
│   └── modelagem_uml.md
├── faculdade_ifma/                      # Entregas acadêmicas (APS II e Monografia TCC)
│   └── analise_e_projeto_sistemas_2/
│       ├── avaliacao_1/
│       ├── avaliacao_2/
│       │   └── CODIFICACAO_UML_E_ARQUITETURA.md
│       └── modelagem_uml/
├── repositories/                        # Camada de Persistência (Clean Architecture - DIP)
│   ├── __init__.py
│   └── feedback_repository.py           # FeedbackRepository (ABC) & CsvFeedbackRepository
├── routers/                             # Módulos de Rotas (APIRouter)
│   ├── __init__.py
│   ├── catalog.py                       # GET /catalogo
│   ├── health.py                        # GET / e GET /health
│   ├── recommendation.py                # POST /recommend e POST /feedback (SlowAPI 10/min)
│   └── vision.py                        # POST /diagnostico/imagem (SlowAPI 20/min, magic bytes)
├── schemas/                             # Contratos Pydantic de entrada/saída
│   ├── __init__.py
│   ├── health.py                        # HealthResponse
│   ├── recommendation.py                # ClienteProfile, FeedbackInput, RecomendacaoResponse, etc.
│   └── vision.py                        # VisionDiagnosisResponse, VisionPerfilSugestao
├── scripts/                             # Scripts auxiliares, treino YOLO, stress test e keep-alive
│   ├── keep_alive_render.py             # Daemon CLI de keep-alive (Render Free Tier)
│   ├── keep_alive.ps1 / keep_alive.bat  # Wrappers Windows
│   └── ...
├── tests/                               # Suítes automatizadas de unidade, segurança e E2E
│   ├── test_repository.py               # Testes unitários do repositório (DIP)
│   ├── test_security_matrix.py          # Matriz de segurança OWASP (headers, CSV, magic bytes, etc.)
│   └── e2e/                             # Suíte Opaque-Box E2E em 4 Tiers (95 cenários)
│       ├── run_e2e.py                   # CLI runner (--tier, --dry-run, --verify-build-splits)
│       ├── infra.py                     # Orquestração isolada com CsvBackupGuard
│       ├── fluxo_totem.e2e.js           # Automação CDP headless
│       ├── test_tier1_core.py           # Tier 1: Fluxos principais (40 testes)
│       ├── test_tier2_boundaries.py     # Tier 2: Limites e contratos (41 testes)
│       ├── test_tier3_pairwise.py       # Tier 3: Combinações pairwise (8 testes)
│       └── test_tier4_scenarios.py      # Tier 4: Cenários ponta a ponta (6 testes)
├── totem-ui/                            # Aplicação Frontend (TanStack Start / React 19 / Vite 8)
│   ├── src/
│   │   ├── assets/produtos/             # Fotos oficiais otimizadas em .webp (e legado .png)
│   │   ├── components/
│   │   │   ├── admin/                   # AdminHeader, AdminNavigation, 4 Abas, ProductDetailModal
│   │   │   ├── totem/                   # TotemFlow, Inicio, Anamnese, PassoCurvatura, Processando, Resultado, ProdutoCard
│   │   │   └── ui/                      # Primitivos Radix / shadcn
│   │   ├── lib/
│   │   │   ├── api.ts                   # Cliente REST, fallbacks resilientes e topoPareceCalvo
│   │   │   └── catalogo-oficial.ts      # Espelho tipado dos 27 cosméticos oficiais
│   │   ├── routes/
│   │   │   ├── __root.tsx               # Layout raiz
│   │   │   ├── index.tsx                # Rota "/" (TotemFlow)
│   │   │   ├── totem.tsx                # Rota "/totem" (TotemFlow)
│   │   │   └── admin.tsx                # Rota "/admin" (Painel do Gestor em 4 abas)
│   │   ├── server.ts                    # Entrypoint SSR + rota /api/keep-alive
│   │   └── test/app-routing.test.tsx    # Testes Vitest de roteamento e code-splitting
│   └── package.json
├── api.py                               # Orquestrador FastAPI (middlewares, routers, lifespan)
├── catalog.py                           # Catálogo oficial (27 produtos) e taxonomia de queixas
├── dependencies.py                      # Injeção de dependências thread-safe e SlowAPI Limiter
├── recommender_engine.py                # Motor de recomendação híbrido (K-Means + Bayes + XAI)
├── test_api.py                          # Testes de integração da API (TestClient)
└── vision_engine.py                     # Classificador YOLOv8 (ONNX Runtime) + morfologia capilar
