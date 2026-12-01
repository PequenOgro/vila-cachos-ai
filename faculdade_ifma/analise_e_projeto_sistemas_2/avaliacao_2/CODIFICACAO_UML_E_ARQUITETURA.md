# Codificação da UML e Arquitetura do Sistema Implementado

**Instituição:** Instituto Federal do Maranhão (IFMA) — Campus Monte Castelo  
**Disciplina:** Análise e Projeto de Sistemas II  
**Docente:** Profª. Eveline de Jesus Viana Sá  
**Projeto:** Vila Cachos AI — Totem Inteligente de Diagnóstico Capilar e Recomendação Híbrida  
**Equipe:** Marcos Vinícius, Jordan e Rafael  

---

## Resumo Executivo

Este documento apresenta a consolidação arquitetural e a rastreabilidade direta entre os artefatos de modelagem UML produzidos na Avaliação 1 (Diagrama de Classes e Diagramas de Sequência) e o código-fonte efetivamente implementado em produção na Avaliação 2 do sistema **Vila Cachos AI**. Todos os trechos de código reproduzidos a seguir são literais e referenciam os arquivos e intervalos de linhas reais do repositório.

---

## 1. Arquitetura do Sistema Implementado

A arquitetura do **Vila Cachos AI** foi estruturada segundo os princípios de **Clean Architecture**, **Domain-Driven Design (DDD)**, **Inversão de Dependência (DIP)** e o padrão clássico **BCE (*Boundary–Controller–Entity*)**, distribuída em uma topologia *Full-Stack* composta por uma aplicação web em **Vercel** (`totem-ui`) e uma API RESTful em **Render** (`api.py`).

### 1.1 Camadas Arquiteturais e Padrão BCE

1. **Fronteira (*Boundary* — `totem-ui/` na Vercel):**
   - Desenvolvida com **TanStack Start**, **React 19**, **TanStack Router** (com *autoCodeSplitting* por rota) e **Tailwind CSS v4**.
   - Isola a experiência pública do totem nas rotas `/` (`totem-ui/src/routes/index.tsx`) e `/totem` (`totem-ui/src/routes/totem.tsx`), ambas orquestradas pela máquina de estados `TotemFlow` (`totem-ui/src/components/totem/TotemFlow.tsx`, com *timeout* de inatividade de 15 minutos — RNF-06).
   - Separa o ambiente gerencial na rota `/admin` (`totem-ui/src/routes/admin.tsx`), dividida em **4 abas** (*1. Visão Geral (Dashboard)*, *2. Telemetria & RNF-12*, *3. Catálogo & Fórmulas*, *4. Simulador Clínico (XAI)*), apoiadas pelo catálogo canônico local de 27 cosméticos (`totem-ui/src/lib/catalogo-oficial.ts`) e pelo cliente HTTP resiliente (`totem-ui/src/lib/api.ts`).
   - Inclui o manipulador SSR `totem-ui/src/server.ts`, que expõe o endpoint `/api/keep-alive` para evitar hibernação do servidor *backend* no plano gratuito do Render (complementado pelo workflow `.github/workflows/keep_alive_render.yml` a cada 10 minutos e por `scripts/keep_alive_render.py`).

2. **Controladores e Gateway REST (*Controller* — `api.py`, `dependencies.py` e `routers/` no Render):**
   - `api.py` atua como orquestrador central da aplicação **FastAPI**, configurando o ciclo de vida (`lifespan`), cabeçalhos de segurança OWASP (`SecurityHeadersMiddleware`), `CORSMiddleware`, tratamento global de exceções (`global_exception_handler`) e limitador de taxa (`SlowAPI`).
   - `dependencies.py` provê injeção de dependências *thread-safe* com inicialização preguiçosa (`ensure_motor_and_repo`, `get_motor`, `get_repository`) e extração segura de IP atrás de proxies reversos (`get_client_ip` no `limiter`).
   - As rotas são modularizadas em `routers/health.py` (`GET /`, `GET /health`), `routers/catalog.py` (`GET /catalogo`), `routers/recommendation.py` (`POST /recommend`, `POST /feedback`) e `routers/vision.py` (`POST /diagnostico/imagem`), protegidas por contratos **Pydantic** em `schemas/`.

3. **Núcleo de Domínio e Motores de IA (*Entity / Domain Services*):**
   - **Motor Híbrido de Recomendação (`recommender_engine.py` — `VilaCachosRecommender`):** segmenta perfis capilares em 4 personas via `KMeans` normalizado com `StandardScaler` no espaço $\mathbb{R}^8$ e executa o ranqueamento híbrido em **6 estágios**:
     1. *Source:* carrega os 27 cosméticos oficiais de `CATALOGO_PRODUTOS` (`catalog.py`) e a base histórica (`df_historico`).
     2. *Hydrator:* normaliza o vetor de 8 atributos (`ClienteProfile`) e prediz o `cluster_id` via `prever_cluster()`.
     3. *Filter:* avalia compatibilidade de curvatura (`curvaturas_indicadas`) e aplica penalização de peso (`fator_curvatura = 0.2` quando `curvatura == 2` e `peso_fio == "pesado"`) em `_calcular_score_conteudo()`.
     4. *Scorer:* combina o score baseado em conhecimento (`score_conteudo`) com a Média Bayesiana Amortecida do cluster (`_calcular_score_bayesiano`, com $C = 5.0$) através de ponderação convexa adaptativa $\alpha = \min(0.60, n_{\text{cluster}} / 100)$.
     5. *Selector:* ordena os candidatos por `score_final` decrescente, seleciona o Top-$K$ (`top_k=3`) e gera justificativas semânticas (XAI) e `estrelas_estimadas`.
     6. *SideEffect:* recebe avaliações pós-uso (`registrar_feedback()`), recalcula `media_global_salao` e persiste o novo registro no repositório desacoplado.
   - **Motor de Visão Computacional (`vision_engine.py` — `YoloHairClassifier`):** executa inferência neural **YOLOv8 de 4 classes** (`0: careca_sem_cabelo`, `1: tipo_2_ondulado`, `2: tipo_3_cacheado`, `3: tipo_4_crespo`) usando **ONNX Runtime** (`assets/best.onnx` com `CPUExecutionProvider` e baixa pegada de memória), *fallback* PyTorch (`assets/best.pt`) e descritores morfológicos OpenCV/NumPy (`_extrair_metricas_morfologicas` e `_verificar_presenca_mechas`). Integra-se ao fluxo *Human-in-the-Loop* em `PassoCurvatura.tsx` e conta com defesa em profundidade contra couro cabeludo calvo no *frontend* (`topoPareceCalvo` em `api.ts`).

4. **Camada de Persistência desacoplada por DIP (*Persistence / Infrastructure* — `repositories/feedback_repository.py`):**
   - Controladores e motor dependem da abstração `FeedbackRepository` (ABC), implementada em produção por `CsvFeedbackRepository` sobre `data/dataset_historico_vila_cachos.csv`, com proteção *thread-safe* (`threading.RLock`) e sanitização contra *CSV Formula Injection* (`sanitizar_campo_csv`).

### 1.2 Diagrama Atualizado da Arquitetura do Sistema

```mermaid
flowchart TB
    subgraph Vercel ["Frontend & Edge SSR — Vercel (totem-ui)"]
        direction TB
        Cliente(("Cliente do Salão")) -->|"Rotas / e /totem"| TotemFlow["TotemFlow.tsx (Máquina de Estados + RNF-06 15min)"]
        Gestor(("Gestor Técnico")) -->|"Rota /admin"| AdminPage["admin.tsx (4 Abas: Dashboard, Telemetria, Catálogo, Simulador)"]
        TotemFlow --> PassoCurv["PassoCurvatura.tsx (Upload / Câmera)"]
        TotemFlow --> ResultadoUI["Resultado.tsx + ProdutoCard.tsx (XAI, WhatsApp, QR Code, Feedback)"]
        TotemFlow --> ApiClient["src/lib/api.ts (HTTP Client + topoPareceCalvo)"]
        AdminPage --> ApiClient
        AdminPage --> CatLocal["src/lib/catalogo-oficial.ts (27 cosméticos)"]
        ServerSSR["src/server.ts (/api/keep-alive)"]
    end

    KeepAliveCron["GitHub Actions (*/10 * * * *) / keep_alive_render.py"] -->|"Ping Keep-Alive"| ServerSSR
    KeepAliveCron -->|"GET / e /health"| FastAPI
    ServerSSR -->|"GET /"| FastAPI

    subgraph Render ["Backend RESTful — Render (FastAPI)"]
        direction TB
        FastAPI["api.py (SecurityHeadersMiddleware + CORS + SlowAPI)"]
        Deps["dependencies.py (ensure_motor_and_repo, get_motor, get_repository, limiter)"]

        subgraph Routers ["Camada Controller (routers/)"]
            R_Health["health.py: GET /, /health"]
            R_Cat["catalog.py: GET /catalogo"]
            R_Rec["recommendation.py: POST /recommend, /feedback"]
            R_Vis["vision.py: POST /diagnostico/imagem (Magic Bytes + 10MB)"]
        end

        subgraph Schemas ["Contratos Pydantic (schemas/)"]
            S_All["ClienteProfile, FeedbackInput, RecomendacaoResponse, VisionDiagnosisResponse, HealthResponse"]
        end

        subgraph Domain ["Domínio & Motores de IA"]
            RecEngine["recommender_engine.py: VilaCachosRecommender (K-Means 8D + Bayes + XAI)"]
            VisEngine["vision_engine.py: YoloHairClassifier (ONNX Runtime 4 classes + Morfologia)"]
            CatalogPy["catalog.py: CATALOGO_PRODUTOS (27) + TAXONOMIA_QUEIXAS (5)"]
            OnnxWeights[("assets/best.onnx")]
        end

        subgraph Persistence ["Persistência DIP (repositories/)"]
            RepoABC["FeedbackRepository (ABC)"]
            RepoCSV["CsvFeedbackRepository (RLock + sanitizar_campo_csv)"]
            CsvDB[("data/dataset_historico_vila_cachos.csv")]
        end

        FastAPI --> Routers
        Routers --> Deps
        Routers --> Schemas
        R_Rec --> RecEngine
        R_Rec --> CatalogPy
        R_Cat --> CatalogPy
        R_Vis --> VisEngine
        VisEngine --> OnnxWeights
        Deps --> RecEngine
        Deps --> RepoABC
        RepoABC --> RepoCSV
        RepoCSV --> CsvDB
    end

    ApiClient -->|"REST JSON / Multipart"| FastAPI
```

---

## 2. Codificação da UML

Esta seção demonstra, mediante excertos literais extraídos diretamente dos arquivos do projeto e matrizes de rastreabilidade, como cada modelo UML foi materializado em código executável.

### 2.1 Diagrama de Classes (`docs/modelagem_dados_classes.md`)

No Diagrama de Classes da Avaliação 1, foram modelados três grupos principais: os **Schemas Pydantic** de entrada e saída (`ClienteProfile`, `FeedbackInput`, `RecomendacaoItem`, `RecomendacaoResponse`), o **núcleo do motor híbrido** (`VilaCachosRecommender`) e a **interface de persistência** desacoplada por DIP (`FeedbackRepository` e `CsvFeedbackRepository`, evoluída na refatoração de Clean Architecture documentada em `docs/architecture/adr-001-clean-architecture-persistence-and-routers.md`).

#### 2.1.1 Contratos de Dados Pydantic (`schemas/recommendation.py`)

Trecho literal de `schemas/recommendation.py` (linhas 10–95):

```python
class ClienteProfile(BaseModel):
    curvatura: Literal[2, 3, 4] = Field(
        ..., 
        description="Tipo de curvatura do fio: 2=Ondulado, 3=Cacheado, 4=Crespo",
        example=3
    )
    porosidade: Literal[1, 2, 3] = Field(
        ..., 
        description="Nível de porosidade capilar: 1=Baixa, 2=Média, 3=Alta",
        example=3
    )
    dano_quimico: Literal[0, 1] = Field(
        ..., 
        description="Presença de química agressiva (descoloração/alisamento): 0=Não, 1=Sim",
        example=1
    )
    ressecamento_opacidade: Literal[0, 1] = Field(
        0, 
        description="Queixa: Fios ressecados, ásperos e sem brilho (0=Não, 1=Sim)"
    )
    alta_porosidade_quimica: Literal[0, 1] = Field(
        0, 
        description="Queixa: Fios porosos, elásticos ou quebradiços pós-química (0=Não, 1=Sim)"
    )
    frizz_falta_definicao: Literal[0, 1] = Field(
        0, 
        description="Queixa: Cachos desmanchando rápido e frizz excessivo (0=Não, 1=Sim)"
    )
    transicao_capilar: Literal[0, 1] = Field(
        0, 
        description="Queixa: Fios em transição com duas texturas (0=Não, 1=Sim)"
    )
    couro_sensivel_oleoso: Literal[0, 1] = Field(
        0, 
        description="Queixa: Raiz oleosa ou couro cabeludo sensibilizado (0=Não, 1=Sim)"
    )

    def to_dict(self) -> Dict[str, Any]:
        return self.model_dump()


class FeedbackInput(BaseModel):
    perfil_cliente: ClienteProfile = Field(
        ..., 
        alias="perfil", 
        description="Perfil capilar e queixas da cliente atendida"
    )
    nome_produto: str = Field(
        ..., 
        alias="produto_nome", 
        max_length=200,
        description="Nome exato do produto recomendado/utilizado",
        example="Curly Care ACID-C (Acidificante Antiporosidade)"
    )
    nota_satisfacao: int = Field(
        ..., 
        alias="nota", 
        ge=1, 
        le=5, 
        description="Nota explícita de satisfação pós-atendimento (1 a 5)",
        example=5
    )

    model_config = {
        "populate_by_name": True
    }


class RecomendacaoItem(BaseModel):
    produto_id: str
    nome: str
    categoria: str
    score_final: float
    estrelas_estimadas: float
    score_conteudo: float
    score_feedback_bayesiano: float
    avaliacoes_cluster: int
    motivo: str
    descricao: str


class RecomendacaoResponse(BaseModel):
    cluster_id: int
    descricao_persona: str
    peso_conhecimento_vs_feedback: Dict[str, float]
    recomendacoes: List[RecomendacaoItem]
```

#### 2.1.2 Núcleo do Motor Híbrido (`recommender_engine.py`)

Trecho literal de `recommender_engine.py` (linhas 24–49), evidenciando os atributos estruturais encapsulados na classe `VilaCachosRecommender`:

```python
class VilaCachosRecommender:
    def __init__(self, n_clusters: int = 4, random_state: int = 42):
        self.n_clusters = n_clusters
        self.random_state = random_state
        self.scaler = StandardScaler()
        self.kmeans = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
        
        # Colunas que formam o vetor de características do cliente (8 dimensões)
        self.feature_cols = [
            'curvatura',
            'porosidade',
            'dano_quimico',
            'ressecamento_opacidade',
            'alta_porosidade_quimica',
            'frizz_falta_definicao',
            'transicao_capilar',
            'couro_sensivel_oleoso'
        ]
        
        self.df_historico: pd.DataFrame = pd.DataFrame()
        self.is_fitted: bool = False
        self.persona_descriptions: Dict[int, str] = {}
        self.media_global_salao: float = 3.5
        self.confianca_bayesiana_C: float = 5.0  # Peso a priori da média global
        self._lock = threading.RLock()
        self._cached_cluster_metrics: Optional[Dict[str, float]] = None
```

#### 2.1.3 Camada de Persistência e Inversão de Dependência (`repositories/feedback_repository.py`)

Trecho literal de `repositories/feedback_repository.py` (linhas 37–93), evidenciando o contrato abstrato `FeedbackRepository` e a implementação concreta `CsvFeedbackRepository`:

```python
class FeedbackRepository(ABC):
    """Interface abstrata para armazenamento e recuperação de feedbacks e histórico de clientes."""

    @abstractmethod
    def obter_historico(self) -> pd.DataFrame:
        """Retorna o DataFrame histórico de clientes e avaliações."""
        pass

    @abstractmethod
    def salvar_feedback(
        self,
        perfil_cliente: Dict[str, Any],
        nome_produto: str,
        nota_satisfacao: int,
        cluster_id: int
    ) -> None:
        """Persiste um novo feedback pós-atendimento."""
        pass

    @abstractmethod
    def obter_total_avaliacoes(self) -> int:
        """Retorna o número total de registros no histórico."""
        pass

    @abstractmethod
    def obter_media_global(self) -> float:
        """Retorna a média global de satisfação das avaliações."""
        pass


class CsvFeedbackRepository(FeedbackRepository):
    """
    Implementação concreta baseada em arquivo CSV para persistência analítica.
    Permite fácil transição futura para bancos relacionais (PostgreSQL/SQLite) sem impactar o domínio.
    """

    def __init__(self, csv_path: Optional[str] = None):
        if csv_path:
            self.csv_path = csv_path
        else:
            # Resolução padrão: data/dataset_historico_vila_cachos.csv ou fallback raiz
            data_dir = os.path.join(BASE_DIR, "data")
            caminho_preferencial = os.path.join(data_dir, "dataset_historico_vila_cachos.csv")
            caminho_raiz = os.path.join(BASE_DIR, "dataset_historico_vila_cachos.csv")

            if os.path.exists(caminho_preferencial):
                self.csv_path = caminho_preferencial
            elif os.path.exists(caminho_raiz):
                self.csv_path = caminho_raiz
            else:
                os.makedirs(data_dir, exist_ok=True)
                self.csv_path = caminho_preferencial

        self._lock = threading.RLock()
        self._df_cache: Optional[pd.DataFrame] = None
        self._carregar_ou_inicializar()
```

#### 2.1.4 Tabela de Rastreabilidade — Diagrama de Classes

| Elemento UML (`modelagem_dados_classes.md`) | Tipo / Estereótipo | Arquivo de Implementação | Símbolo e Linhas | Observações de Implementação |
| :--- | :--- | :--- | :--- | :--- |
| `ClienteProfile` | `<<Pydantic Schema>>` | `schemas/recommendation.py` | `ClienteProfile` (L10–L48) | Valida os 8 atributos via `Literal[...]` e implementa `to_dict()` (L47–L48). |
| `FeedbackInput` | `<<Pydantic Schema>>` | `schemas/recommendation.py` | `FeedbackInput` (L51–L75) | Composição com `ClienteProfile`; valida `nota_satisfacao` com `ge=1, le=5` e suporta aliases. |
| `RecomendacaoItem` | `<<Pydantic Schema>>` | `schemas/recommendation.py` | `RecomendacaoItem` (L78–L88) | Inclui todos os atributos do UML acrescidos de `descricao: str` (L88) para exibição na UI. |
| `RecomendacaoResponse` | `<<Pydantic Schema>>` | `schemas/recommendation.py` | `RecomendacaoResponse` (L91–L95) | Composição `List[RecomendacaoItem]` retornada pelo endpoint `POST /recommend`. |
| `VilaCachosRecommender` | `<<Service Engine>>` | `recommender_engine.py` | `VilaCachosRecommender` (L24–L282) | Implementa `fit` (L51), `avaliar_qualidade_clusters` (L78), `prever_cluster` (L137), `_calcular_score_conteudo` (L149), `_calcular_score_bayesiano` (L178), `recomendar` (L201) e `registrar_feedback` (L257). |
| `FeedbackRepository` | `<<Interface / ABC>>` | `repositories/feedback_repository.py` | `FeedbackRepository` (L37–L64) | Interface abstrata introduzida pelo ADR-001 (DIP) para desacoplar o domínio do I/O. |
| `CsvFeedbackRepository` | Classe Concreta (DIP) | `repositories/feedback_repository.py` | `CsvFeedbackRepository` (L67–L160) | Realiza a persistência em `data/dataset_historico_vila_cachos.csv` com `RLock` e proteção CSV Injection. |

---

### 2.2 Diagrama de Sequência `UC-03: Gerar Recomendação Híbrida`

O diagrama `diagramas/UC03_gerar_recomendacao_hibrida.mermaid` modela a comunicação síncrona desde o acionamento na **Interface Web** (`TotemFlow.tsx` / `api.ts`) até o retorno da resposta estruturada pelo **RecommenderAPI** (`routers/recommendation.py`), passando pela orquestração interna do **VilaCachosRecommender** (`recommender_engine.py`) sobre o catálogo oficial (`catalog.py`) e a base histórica.

#### 2.2.1 Fronteira Web (`TotemFlow.tsx` e `api.ts`)

Trecho literal de `totem-ui/src/components/totem/TotemFlow.tsx` (linhas 94–127), onde a anamnese de 4 etapas é convertida no vetor tricológico de 8 dimensões e enviada ao motor:

```tsx
  const finalizarAnamnese = async () => {
    const rawPorosidade = Number(form.porosidade);
    const porosidadeNormalizada = rawPorosidade >= 1 && rawPorosidade <= 3 ? rawPorosidade : 2;
    const rawCurvatura = Number(form.curvatura);
    const curvaturaNormalizada = rawCurvatura >= 2 && rawCurvatura <= 4 ? rawCurvatura : 3;
    const queixas = form.queixas || [];

    // Vetor de entrada tricológico
    const perfilCapilar: Perfil = {
      curvatura: curvaturaNormalizada,
      porosidade: porosidadeNormalizada,
      dano_quimico: form.quimica === 2 ? 1 : 0,
      transicao_capilar: form.quimica === 1 ? 1 : 0,
      alta_porosidade_quimica: form.quimica === 2 && porosidadeNormalizada === 3 ? 1 : 0,
      frizz_falta_definicao: queixas.includes("frizz") ? 1 : 0,
      ressecamento_opacidade: queixas.includes("ressecamento") ? 1 : 0,
      couro_sensivel_oleoso: queixas.includes("couro") ? 1 : 0,
    };

    setPerfil(perfilCapilar);
    setEtapa("processando");

    // Pré-aquece o chunk de Resultado enquanto a animação de processamento roda
    void import("@/components/totem/Resultado");

    // Executa a requisição assíncrona garantindo um tempo mínimo de exibição para UX
    const [resposta] = await Promise.all([
      recomendar(perfilCapilar).catch(() => recomendacaoDemo(perfilCapilar)),
      new Promise((res) => setTimeout(res, 3800)),
    ]);

    setResultado(resposta.produtos.length ? resposta : recomendacaoDemo(perfilCapilar));
    setEtapa("resultado");
  };
```

A função `recomendar` em `totem-ui/src/lib/api.ts` (linhas 255–266) executa a chamada HTTP correspondente à mensagem #1 do diagrama (`POST /recommend?top_k=3`):

```ts
export async function recomendar(perfil: Perfil): Promise<Recomendacao> {
  const targetUrl = `${API_URL}/recommend?top_k=3`;
  try {
    const r = await fetch(targetUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(perfil),
    });
    if (!r.ok) {
      console.warn(`[Vila Cachos API] Falha HTTP ${r.status} em ${targetUrl}`);
      throw new Error(`HTTP ${r.status}`);
    }
```

#### 2.2.2 Controlador REST (`routers/recommendation.py` e `dependencies.py`)

Trecho literal de `routers/recommendation.py` (linhas 19–33), aplicando o Rate Limiting (`@limiter.limit("10/minute")` — Exceção E2 `HTTP 429`), validação Pydantic (`ClienteProfile` — Exceção E1 `HTTP 422`) e injeção do motor (`get_motor` — Exceção E3 `HTTP 503`):

```python
@router.post("/recommend", response_model=RecomendacaoResponse)
@limiter.limit("10/minute")
def recommend_products(
    request: Request, 
    perfil: ClienteProfile, 
    top_k: int = Query(default=3, ge=1, le=50, description="Quantidade de produtos recomendados (1 a 50)")
):
    """
    Recebe o perfil capilar da cliente (Totem/App) e gera o Top K produtos recomendados
    com pontuação híbrida e justificativa explicável (XAI).
    """
    motor = get_motor(request)
    dados_cliente = perfil.to_dict()
    resultado = motor.recomendar(dados_cliente, top_k=top_k)
    return resultado
```

A guarda da Exceção E3 (`HTTP 503 Service Unavailable`) encontra-se em `dependencies.py` (linhas 91–101):

```python
def get_motor(request: Request) -> "VilaCachosRecommender":
    """Obtém a instância do motor de recomendação treinado a partir do app.state."""
    motor = getattr(request.app.state, "motor", None)
    if motor is None:
        _, motor = ensure_motor_and_repo(request.app)
    if motor is None or not getattr(motor, "is_fitted", False):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Motor de recomendação ainda não foi treinado ou está indisponível."
        )
    return motor
```

#### 2.2.3 Pipeline de Scoring Híbrido (`recommender_engine.py`)

Trecho literal de `recommender_engine.py` (linhas 137–255), implementando na íntegra as etapas internas modeladas na linha de vida `VilaCachosRecommender` (`prever_cluster`, `_calcular_score_conteudo`, `_calcular_score_bayesiano` e `recomendar`):

```python
    def prever_cluster(self, perfil_cliente: Dict[str, Any]) -> int:
        """
        Recebe o perfil de uma cliente e retorna o ID do seu cluster (persona).
        """
        with self._lock:
            vetor = [perfil_cliente[col] for col in self.feature_cols]
            vetor_df = pd.DataFrame([vetor], columns=self.feature_cols)
            vetor_scaled = self.scaler.transform(vetor_df)
            cluster_id = int(self.kmeans.predict(vetor_scaled)[0])
            del vetor_df, vetor_scaled
            return cluster_id

    def _calcular_score_conteudo(self, perfil_cliente: Dict[str, Any], produto: Dict[str, Any]) -> Tuple[float, str]:
        """
        Camada 1: Knowledge-Based (Cold Start)
        Calcula a afinidade cosmética direta entre as dores da cliente e a fórmula do produto.
        """
        # 1. Compatibilidade de curvatura
        compativel_curvatura = perfil_cliente["curvatura"] in produto["curvaturas_indicadas"]
        fator_curvatura = 1.0 if compativel_curvatura else 0.4
        
        # Penalidade caso produto pesado em ondulado leve
        if perfil_cliente["curvatura"] == 2 and produto.get("peso_fio") == "pesado":
            fator_curvatura = 0.2
            
        # 2. Match de Queixas Ativas
        queixas_ativas = [q for q in TAXONOMIA_QUEIXAS if perfil_cliente.get(q, 0) == 1]
        if not queixas_ativas:
            score_terapeutico = 0.5
            motivo_dor = "Uso geral de manutenção"
        else:
            afinidades = [produto["afinidade_queixas"].get(q, 0.0) for q in queixas_ativas]
            score_terapeutico = float(np.mean(afinidades))
            # Pega a dor mais atendida
            melhor_idx = int(np.argmax(afinidades))
            dor_destaque = queixas_ativas[melhor_idx].replace('_', ' ').capitalize()
            motivo_dor = f"Alta eficácia contra '{dor_destaque}' ({afinidades[melhor_idx]*100:.0f}%)"
            
        score_conteudo = score_terapeutico * fator_curvatura
        return score_conteudo, motivo_dor

    def _calcular_score_bayesiano(self, cluster_id: int, nome_produto: str) -> Tuple[float, int]:
        """
        Camada 2: Collaborative Feedback
        Calcula a Média Bayesiana Amortecida (Damped Average) para o produto dentro daquele cluster.
        S_bayes = (C * m + soma_notas) / (C + n)
        """
        historico_cluster = self.df_historico[self.df_historico['cluster'] == cluster_id]
        avaliacoes_prod = historico_cluster[historico_cluster['produto_usado'] == nome_produto]['nota_satisfacao']
        
        n = len(avaliacoes_prod)
        soma_notas = float(avaliacoes_prod.sum()) if n > 0 else 0.0
        
        # Fórmula Bayesiana
        c = self.confianca_bayesiana_C
        m = self.media_global_salao
        
        media_amortecida = (c * m + soma_notas) / (c + n)
        
        # Normaliza a média de satisfação de [1, 5] para a escala [0, 1]
        score_bayesiano_norm = (media_amortecida - 1.0) / 4.0
        
        return score_bayesiano_norm, n

    def recomendar(self, perfil_cliente: Dict[str, Any], top_k: int = 3) -> Dict[str, Any]:
        """
        Gera a lista ordenada de recomendações híbridas com justificativa semântica.
        """
        with self._lock:
            if not self.is_fitted:
                raise ValueError("O modelo precisa ser ajustado com fit() antes de recomendar.")
                
            cluster_cliente = self.prever_cluster(perfil_cliente)
            descricao_persona = self.persona_descriptions.get(cluster_cliente, f"Cluster {cluster_cliente}")
            
            # Determina o peso adaptativo alpha entre Conteúdo e Feedback
            # Se o cluster tiver poucas avaliações, prioriza conhecimento especialista (alpha baixo)
            total_avaliacoes_cluster = len(self.df_historico[self.df_historico['cluster'] == cluster_cliente])
            alpha_feedback = min(0.60, total_avaliacoes_cluster / 100.0)
            peso_conteudo = 1.0 - alpha_feedback
            
            candidatos = []
            for produto in CATALOGO_PRODUTOS:
                nome_p = produto["nome"]
                score_conteudo, motivo_dor = self._calcular_score_conteudo(perfil_cliente, produto)
                score_bayesiano, qtd_avaliacoes = self._calcular_score_bayesiano(cluster_cliente, nome_p)
                
                # Combinação Convexa Híbrida
                score_final = (peso_conteudo * score_conteudo) + (alpha_feedback * score_bayesiano)
                
                # Converte o score final para uma estimativa amigável de estrelas (1 a 5)
                estrelas_estimadas = 1.0 + (score_final * 4.0)
                
                candidatos.append({
                    "produto_id": produto["id"],
                    "nome": nome_p,
                    "categoria": produto["categoria"],
                    "score_final": round(score_final, 3),
                    "estrelas_estimadas": round(estrelas_estimadas, 2),
                    "score_conteudo": round(score_conteudo, 3),
                    "score_feedback_bayesiano": round(score_bayesiano, 3),
                    "avaliacoes_cluster": qtd_avaliacoes,
                    "motivo": motivo_dor,
                    "descricao": produto["descricao"]
                })
                
            # Ordena pelo Score Final decrescente
            candidatos.sort(key=lambda x: x["score_final"], reverse=True)
            top_recomendados = candidatos[:top_k]
            
            return {
                "cluster_id": cluster_cliente,
                "descricao_persona": descricao_persona,
                "peso_conhecimento_vs_feedback": {
                    "peso_regras_conteudo": round(peso_conteudo, 2),
                    "peso_feedback_historico": round(alpha_feedback, 2)
                },
                "recomendacoes": top_recomendados
            }
```

#### 2.2.4 Tabela de Rastreabilidade — Diagrama de Sequência `UC-03`

| Elemento no `UC03_gerar_recomendacao_hibrida.mermaid` | Papel UML | Arquivo Real | Função / Símbolo e Linhas |
| :--- | :--- | :--- | :--- |
| `UI` (`Interface Web`) | Lifeline (Boundary) | `totem-ui/src/components/totem/TotemFlow.tsx`, `totem-ui/src/lib/api.ts` | `finalizarAnamnese` (L94–L127), `recomendar` (L255–L292) |
| `API` (`RecommenderAPI`) | Lifeline (Controller) | `routers/recommendation.py`, `dependencies.py` | `recommend_products` (L19–L33), `get_motor` (L91–L101) |
| `Motor` (`VilaCachosRecommender`) | Lifeline (Service) | `recommender_engine.py` | `VilaCachosRecommender` (L24–L255) |
| `Catalogo` (`ProdutoCatalogo`) | Lifeline (Entity) | `catalog.py` | `CATALOGO_PRODUTOS` (L20–L453), `TAXONOMIA_QUEIXAS` (L11–L17) |
| `Historico` (`RegistroHistorico`) | Lifeline (Entity) | `recommender_engine.py`, `repositories/feedback_repository.py` | `self.df_historico` (L43, L184, L214), `CsvFeedbackRepository` (L67) |
| Msg #1: `POST /recommend?top_k=3 (ClienteProfile)` | Mensagem Síncrona | `totem-ui/src/lib/api.ts`, `routers/recommendation.py` | `fetch("${API_URL}/recommend?top_k=3")` (L256–L262) → `@router.post("/recommend")` (L19–L25) |
| `alt` Exceção E2 (`HTTP 429`) | Controle de Fluxo | `routers/recommendation.py`, `api.py` | `@limiter.limit("10/minute")` (L20), `_rate_limit_exceeded_handler` (`api.py` L94) |
| `alt` Exceção E1 (`HTTP 422`) | Controle de Fluxo | `schemas/recommendation.py`, `routers/recommendation.py` | Validação automática Pydantic de `ClienteProfile` (L10–L48) |
| `alt` Exceção E3 (`HTTP 503`) | Controle de Fluxo | `dependencies.py` | `get_motor` verificando `not getattr(motor, "is_fitted", False)` (L96–L100) |
| Msg #5: `API->>Motor: recomendar(perfil_cliente, top_k=3)` | Chamada de Domínio | `routers/recommendation.py` → `recommender_engine.py` | `motor.recomendar(dados_cliente, top_k=top_k)` (L32) → `recomendar` (L201) |
| Mensagens #6–#8: `scaler.transform`, `kmeans.predict`, `descricao_persona` | Auto-chamadas | `recommender_engine.py` | `prever_cluster` (L137–L147) e lookup em `self.persona_descriptions` (L210) |
| Mensagens #9–#12: Pesos Adaptativos (`alpha_feedback`, `peso_conteudo`) | Cálculo RN-10 | `recommender_engine.py` | Contagem `total_avaliacoes_cluster` e `alpha_feedback = min(0.60, ...)` (L214–L216) |
| `loop` Para cada produto no catálogo (Msgs #13–#24) | Iteração + Scoring | `recommender_engine.py` | `for produto in CATALOGO_PRODUTOS:` (L219–L241), `_calcular_score_conteudo` (L149–L176), `_calcular_score_bayesiano` (L178–L199), `score_final` e `estrelas_estimadas` (L225–L228) |
| Mensagens #25–#28: Ordenação Top 3 e `HTTP 200 OK` | Retorno | `recommender_engine.py`, `routers/recommendation.py` | `candidatos.sort(...)` e `candidatos[:top_k]` (L244–L255) → `RecomendacaoResponse` (L19) |

---

### 2.3 Diagrama de Sequência `UC-05: Registrar Feedback de Produto`

O diagrama `diagramas/UC05_registrar_feedback_produto.mermaid` detalha o ciclo contínuo de retroalimentação (*Active Learning / Feedback Loop*), desde a interação da cliente com as estrelas na interface até a recalibração em memória do motor e a persistência imediata no CSV histórico.

#### 2.3.1 Fronteira Web (`Resultado.tsx`, `ProdutoCard.tsx` e `api.ts`)

Em `totem-ui/src/components/totem/Resultado.tsx` (linhas 130–141), o componente de prescrição renderiza os 3 cosméticos recomendados passando o `perfil` tricológico ativo para cada `ProdutoCard`, além de prover o compartilhamento via WhatsApp e QR Code (linhas 38–51 e 143–186):

```tsx
      {/* Grid de Cosméticos Recomendados (Top 3) */}
      <div className="mt-10 grid gap-6 lg:grid-cols-3">
        {r.produtos.slice(0, 3).map((p, i) => (
          <ProdutoCard
            key={p.nome}
            p={p}
            img={getImagemProduto(p.nome)}
            perfil={perfil}
            delay={i * 120}
          />
        ))}
      </div>
```

Dentro de `totem-ui/src/components/totem/ProdutoCard.tsx` (linhas 42–53 e 135–161), o clique da cliente nas estrelas de 1 a 5 aciona `handleAvaliar`, que invoca `enviarFeedback(perfil, p.nome, estrelas)` e substitui os botões pela mensagem de confirmação em tempo real:

```tsx
  const handleAvaliar = async (estrelas: number) => {
    setNota(estrelas);
    setEnviando(true);
    const resp = await enviarFeedback(perfil, p.nome, estrelas);
    setEnviando(false);

    if (resp?.mensagem) {
      setMensagemFeedback(resp.mensagem);
    } else {
      setMensagemFeedback("Avaliação registrada! Pesos do seu cluster recalibrados no motor 🌿");
    }
  };
```

```tsx
        {/* Seção Interativa de Feedback */}
        <div className="mt-auto pt-5">
          {nota ? (
            <div className="animate-rise rounded-xl bg-primary/10 p-3 text-center">
              <p className="font-serif text-sm font-medium text-primary">
                {mensagemFeedback ?? "Obrigada! Sua avaliação nos ajuda a cuidar melhor 🌿"}
              </p>
            </div>
          ) : (
            <div>
              <p className="text-xs text-muted-foreground">Já usou este produto? Avalie:</p>
              <div className="mt-1 flex items-center gap-1">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button
                    key={n}
                    disabled={enviando}
                    aria-label={`${n} estrelas`}
                    onClick={() => handleAvaliar(n)}
                    className="flex h-10 w-10 items-center justify-center text-2xl text-muted-foreground transition hover:scale-115 hover:text-amber active:scale-90 disabled:opacity-50"
                  >
                    ★
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
```

A função `enviarFeedback` em `totem-ui/src/lib/api.ts` (linhas 298–324) sanitiza o payload `FeedbackInput` e envia a requisição `POST /feedback`:

```ts
export async function enviarFeedback(
  perfil: Perfil,
  produto_nome: string,
  nota: number,
): Promise<FeedbackResposta | null> {
  const targetUrl = `${API_URL}/feedback`;
  try {
    const perfilSanitizado = {
      curvatura: Math.max(2, Math.min(4, Number(perfil.curvatura) || 3)),
      porosidade: Math.max(1, Math.min(3, Number(perfil.porosidade) || 2)),
      dano_quimico: perfil.dano_quimico ? 1 : 0,
      ressecamento_opacidade: perfil.ressecamento_opacidade ? 1 : 0,
      alta_porosidade_quimica: perfil.alta_porosidade_quimica ? 1 : 0,
      frizz_falta_definicao: perfil.frizz_falta_definicao ? 1 : 0,
      transicao_capilar: perfil.transicao_capilar ? 1 : 0,
      couro_sensivel_oleoso: perfil.couro_sensivel_oleoso ? 1 : 0,
    };
    const payload = {
      perfil_cliente: perfilSanitizado,
      nome_produto: produto_nome,
      nota_satisfacao: Math.max(1, Math.min(5, Math.round(nota))),
    };
    const r = await fetch(targetUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
```

#### 2.3.2 Controlador REST (`routers/recommendation.py`)

Trecho literal de `routers/recommendation.py` (linhas 36–73), evidenciando o rate limit, a validação de integridade referencial em `CATALOGO_PRODUTOS` (`HTTP 400`), o registro em memória e a persistência via `repo.salvar_feedback`:

```python
@router.post("/feedback", response_model=FeedbackResponse, tags=["Feedback Loop"])
@limiter.limit("10/minute")
def register_feedback(request: Request, feedback: FeedbackInput):
    """
    Registra a avaliação pós-atendimento (1 a 5 estrelas) da cliente.
    Atualiza o repositório desacoplado e recalibra a Média Bayesiana do cluster.
    """
    motor = get_motor(request)
    repo = get_repository(request)

    # 1. Valida se o produto existe no catálogo
    nomes_validos = [p["nome"] for p in CATALOGO_PRODUTOS]
    if feedback.nome_produto not in nomes_validos:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Produto '{feedback.nome_produto}' não encontrado no catálogo oficial da Vila Cachos."
        )

    # 2. Registra o feedback no motor em memória
    dados_cliente = feedback.perfil_cliente.to_dict()
    motor.registrar_feedback(dados_cliente, feedback.nome_produto, feedback.nota_satisfacao)

    # 3. Prediz cluster e persiste via Repositório (DIP)
    cluster_id = motor.prever_cluster(dados_cliente)
    repo.salvar_feedback(
        perfil_cliente=dados_cliente,
        nome_produto=feedback.nome_produto,
        nota_satisfacao=feedback.nota_satisfacao,
        cluster_id=cluster_id
    )

    return FeedbackResponse(
        status="sucesso",
        mensagem=f"Avaliação {feedback.nota_satisfacao}★ registrada para o produto '{feedback.nome_produto}'. Pesos do Cluster {cluster_id} recalibrados!",
        cluster_afetado=cluster_id,
        total_avaliacoes_base=repo.obter_total_avaliacoes(),
        media_global_atualizada=round(motor.media_global_salao, 2)
    )
```

#### 2.3.3 Motor de IA e Repositório de Persistência (`recommender_engine.py` e `repositories/feedback_repository.py`)

Trecho literal de `recommender_engine.py` (linhas 257–282), atualizando o histórico em memória e recalculando `media_global_salao`:

```python
    def registrar_feedback(self, perfil_cliente: Dict[str, Any], nome_produto: str, nota: int) -> None:
        """
        Feedback Loop: Registra a avaliação da cliente pós-atendimento e atualiza o histórico dinamicamente.
        """
        with self._lock:
            cluster_cliente = self.prever_cluster(perfil_cliente)
            novo_registro = {
                "cliente_id": f"FEEDBACK_{len(self.df_historico)+1:04d}",
                "curvatura": perfil_cliente["curvatura"],
                "porosidade": perfil_cliente["porosidade"],
                "dano_quimico": perfil_cliente["dano_quimico"],
                "ressecamento_opacidade": perfil_cliente.get("ressecamento_opacidade", 0),
                "alta_porosidade_quimica": perfil_cliente.get("alta_porosidade_quimica", 0),
                "frizz_falta_definicao": perfil_cliente.get("frizz_falta_definicao", 0),
                "transicao_capilar": perfil_cliente.get("transicao_capilar", 0),
                "couro_sensivel_oleoso": perfil_cliente.get("couro_sensivel_oleoso", 0),
                "produto_usado": nome_produto,
                "nota_satisfacao": int(nota),
                "cluster": cluster_cliente
            }
            df_novo = pd.DataFrame([novo_registro])
            self.df_historico = pd.concat([self.df_historico, df_novo], ignore_index=True)
            del df_novo
            self._cached_cluster_metrics = None
            # Recalcula a média global
            self.media_global_salao = float(self.df_historico['nota_satisfacao'].mean())
```

Trecho literal de `repositories/feedback_repository.py` (linhas 23–34 e 124–147), garantindo persistência imediata em disco com sanitização contra *CSV Formula Injection* (OWASP A03):

```python
def sanitizar_campo_csv(valor: Any) -> Any:
    """
    Previne CSV Formula Injection (OWASP A03).
    Se uma string começar com caracteres executáveis por planilhas ('=', '+', '-', '@', '\t', '\r'),
    neutraliza adicionando um apóstrofo (') seguro no início.
    """
    if isinstance(valor, str):
        v = valor.strip()
        if v and v[0] in ("=", "+", "-", "@", "\t", "\r"):
            return f"'{v}"
        return v
    return valor
```

```python
    def salvar_feedback(
        self,
        perfil_cliente: Dict[str, Any],
        nome_produto: str,
        nota_satisfacao: int,
        cluster_id: int
    ) -> None:
        # Sanitização contra CSV Injection em campos de texto
        novo_registro = {k: sanitizar_campo_csv(v) for k, v in perfil_cliente.items()}
        novo_registro["produto_recomendado"] = sanitizar_campo_csv(nome_produto)
        novo_registro["nota_satisfacao"] = int(nota_satisfacao)
        novo_registro["cluster"] = int(cluster_id)

        df_novo = pd.DataFrame([novo_registro])

        with self._lock:
            if self._df_cache is None or self._df_cache.empty:
                self._df_cache = df_novo
            else:
                self._df_cache = pd.concat([self._df_cache, df_novo], ignore_index=True)

            os.makedirs(os.path.dirname(os.path.abspath(self.csv_path)), exist_ok=True)
            self._df_cache.to_csv(self.csv_path, index=False, encoding="utf-8")
        del df_novo
```

#### 2.3.4 Tabela de Rastreabilidade — Diagrama de Sequência `UC-05`

| Elemento no `UC05_registrar_feedback_produto.mermaid` | Papel UML | Arquivo Real | Função / Símbolo e Linhas |
| :--- | :--- | :--- | :--- |
| `C` (`Cliente do salão`) | Actor | `totem-ui/src/components/totem/ProdutoCard.tsx` | Clique nos botões `aria-label="${n} estrelas"` (L147–L157) |
| `UI` (`Interface Web`) | Lifeline (Boundary) | `Resultado.tsx`, `ProdutoCard.tsx`, `api.ts` | `Resultado` (L131–L141), `handleAvaliar` (L42–L53), `enviarFeedback` (L298–L340) |
| `API` (`RecommenderAPI`) | Lifeline (Controller) | `routers/recommendation.py` | `register_feedback` (L36–L73) |
| `Motor` (`VilaCachosRecommender`) | Lifeline (Service) | `recommender_engine.py` | `registrar_feedback` (L257–L282), `prever_cluster` (L137–L147) |
| `Catalogo` (`ProdutoCatalogo`) | Lifeline (Entity) | `catalog.py`, `routers/recommendation.py` | `CATALOGO_PRODUTOS` verificado em `register_feedback` (L47–L52) |
| `Historico` (`RegistroHistorico`) | Lifeline (Entity) | `repositories/feedback_repository.py`, `recommender_engine.py` | `CsvFeedbackRepository.salvar_feedback` (L124–L147), `self.df_historico` (L278–L282) |
| Msg #2: `POST /feedback (FeedbackInput)` | Mensagem Síncrona | `totem-ui/src/lib/api.ts`, `routers/recommendation.py` | `fetch("${API_URL}/feedback")` (L320–L324) → `@router.post("/feedback")` (L36–L38) |
| `alt` Exceção E3 (`HTTP 429`) | Controle de Fluxo | `routers/recommendation.py` | `@limiter.limit("10/minute")` (L37) |
| `alt` Exceção E1 (`HTTP 422`) | Controle de Fluxo | `schemas/recommendation.py` | `FeedbackInput.nota_satisfacao` com `ge=1, le=5` (L64–L71) |
| `alt` Exceção E2 (`HTTP 400`) | Integridade Referencial (RF-14) | `routers/recommendation.py` | `if feedback.nome_produto not in nomes_validos: raise HTTPException(400, ...)` (L47–L52) |
| Mensagens #9–#14: `registrar_feedback` e recálculo de média | Aprendizado Contínuo (RF-15) | `recommender_engine.py` | `prever_cluster` (L262), `pd.concat` (L278), `media_global_salao` (L282) |
| Mensagens #15–#18: Persistência imediata em CSV e `cluster_afetado` | Persistência DIP (RF-16) | `routers/recommendation.py`, `repositories/feedback_repository.py` | `repo.salvar_feedback(...)` (L60–L65) → `self._df_cache.to_csv(...)` (L146), `motor.prever_cluster(...)` (L59) |
| Mensagens #19–#21: `HTTP 200 OK` e confirmação na UI | Retorno e Feedback Visual | `routers/recommendation.py`, `ProdutoCard.tsx` | `FeedbackResponse` (L67–L73) → `setMensagemFeedback(resp.mensagem)` (L48–L52, L137–L142) |

---

## 3. Verificação e Qualidade

A conformidade entre a arquitetura implementada, a modelagem UML e os requisitos funcionais e não funcionais é verificada continuamente por três suítes automatizadas presentes no repositório:

- `tests/test_repository.py`: testes unitários de ciclo de vida e persistência do `CsvFeedbackRepository` (DIP).
- `tests/test_security_matrix.py`: matriz de segurança OWASP cobrindo cabeçalhos HTTP, defesa contra *CSV Formula Injection*, *Path Traversal*, *magic bytes*, *Decompression Bomb* (> 10 MB), limites de parâmetros, ocultação de *stack traces* e *Rate Limiting*.
- `test_api.py` e `tests/e2e/` (`run_e2e.py` com 95 cenários distribuídos em 4 *tiers* + `totem-ui/src/test/app-routing.test.tsx`): validação de ponta a ponta da API FastAPI, do motor de recomendação, do roteamento/code-splitting no `totem-ui` e do fluxo completo em navegador *headless*.
