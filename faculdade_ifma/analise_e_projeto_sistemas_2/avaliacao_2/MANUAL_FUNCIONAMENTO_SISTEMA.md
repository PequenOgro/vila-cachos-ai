# Manual de Funcionamento do Sistema — Vila Cachos AI

**Instituição:** Instituto Federal de Educação, Ciência e Tecnologia do Maranhão (IFMA)  
**Disciplina:** Análise e Projeto de Sistemas II  
**Docente:** Profª. Eveline de Jesus Viana Sá  
**Projeto:** Vila Cachos AI — Totem Inteligente de Diagnóstico Capilar & Recomendação Personalizada de Cosméticos  
**Equipe:** Marcos Vinícius, Jordan, Rafael  

---

## Sumário

1. [Apresentação e Visão Geral do Sistema](#1-apresentação-e-visão-geral-do-sistema)
2. [Requisitos de Acesso e Inicialização](#2-requisitos-de-acesso-e-inicialização)
3. [Módulo 1 — Fluxo do Cliente no Totem (`/` e `/totem`)](#3-módulo-1--fluxo-do-cliente-no-totem--e-totem)
4. [Módulo 2 — Painel Administrativo e Telemetria (`/admin`)](#4-módulo-2--painel-administrativo-e-telemetria-admin)
5. [Tratamento de Erros e Códigos de Resposta](#5-tratamento-de-erros-e-códigos-de-resposta)

---

## 1. Apresentação e Visão Geral do Sistema

O **Vila Cachos AI** é um sistema especialista *full-stack* voltado ao diagnóstico tricológico e à prescrição personalizada de cosméticos para cabelos ondulados (Tipo 2), cacheados (Tipo 3) e crespos (Tipo 4). A solução integra visão computacional, clusterização não supervisionada (*K-Means*), filtragem baseada em conteúdo (*Knowledge-Based*) e filtragem colaborativa com Média Bayesiana amortecida (*Laplace Smoothing*), entregando recomendações com **Inteligência Artificial Explicável (XAI)**.

A arquitetura operacional é composta por duas interfaces Web integradas a uma API RESTful em Python/FastAPI (`api.py`):

* **Totem Web App (`/` e `/totem`):** interface tátil (*touch-first*) de atendimento ao público no salão, estruturada como máquina de estados em `totem-ui/src/components/totem/TotemFlow.tsx`. Conduz a anamnese capilar em 4 etapas (com suporte opcional a diagnóstico por câmera/foto via YOLOv8), exibe o Top 3 de cosméticos com explicações clínicas, permite o compartilhamento do cronograma por WhatsApp/QR Code e coleta avaliações pós-atendimento.
* **Painel Administrativo e Telemetria (`/admin`):** centro de comando técnico isolado para gestão e auditoria do sistema, implementado em `totem-ui/src/routes/admin.tsx` com quatro abas especializadas (*Visão Geral*, *Telemetria & RNF-12*, *Catálogo & Fórmulas* e *Simulador Clínico XAI*).

### 1.1 Perfis de Usuário

| Perfil | Rotas / Interfaces Acessadas | Principais Responsabilidades e Operações |
| :--- | :--- | :--- |
| **Cliente (Usuário Final)** | `/` e `/totem` | Inicia o diagnóstico no totem, envia foto da mecha ou seleciona manualmente curvatura, porosidade, histórico químico e queixas; visualiza sua Persona e o Top 3 prescrito; envia a prescrição para o celular via QR Code/WhatsApp; avalia produtos de 1 a 5 estrelas. |
| **Profissional / Cabeleireiro(a)** | `/`, `/totem` e `/admin` (Simulador e Catálogo) | Auxilia a cliente na leitura visual ou validação *Human-in-the-Loop* da anamnese; consulta o peso no fio (`leve`, `medio`, `pesado`), a afinidade terapêutica e a justificativa XAI de cada fórmula para orientar o atendimento no lavatório e na finalização. |
| **Gestor / Responsável Técnico** | `/admin` (4 abas) | Acessa a rota restrita `/admin` para monitorar a saúde do motor (`GET /health`), auditar a qualidade dos agrupamentos (`RNF-12`: *Silhouette Score* e Inércia WCSS), inspecionar os 27 cosméticos do catálogo canônico e simular perfis no Simulador Clínico XAI. |

---

## 2. Requisitos de Acesso e Inicialização

### 2.1 URLs, Rotas e Endpoints

O sistema opera em arquitetura desacoplada (*Frontend* TanStack Start/React na Vercel e *Backend* FastAPI no Render), com suporte completo à execução local:

* **Rotas do Frontend (`totem-ui`):**
  * **Produção:** `https://vila-cachos-ai.vercel.app/` (ou `/totem`) para o Totem e `https://vila-cachos-ai.vercel.app/admin` para o Painel do Gestor.
  * **Ambiente Local:** `http://127.0.0.1:3000/` (Totem), `http://127.0.0.1:3000/totem` (alias do Totem) e `http://127.0.0.1:3000/admin` (Painel Administrativo), configurando `VITE_API_URL=http://127.0.0.1:8000` em `totem-ui/.env.local`.
* **Endpoints da API Backend (`api.py` / Uvicorn em `http://127.0.0.1:8000`):**
  * `GET /`: status raiz (`status`, `api`, `versao`, `docs`, `health`) e link para a documentação interativa Swagger (`/docs`).
  * `GET /health`: integridade do motor, total de clientes no histórico, média global de satisfação, número de clusters e *Silhouette Score*.
  * `GET /catalogo`: listagem completa dos 27 cosméticos oficiais (`CATALOGO_PRODUTOS`).
  * `POST /diagnostico/imagem`: inferência visual via upload `multipart/form-data` (`file`) com YOLOv8 ONNX e análise morfológica.
  * `POST /recommend?top_k=3`: cálculo da Persona K-Means, pesos adaptativos e Top *K* recomendações com XAI.
  * `POST /feedback`: registro de nota de satisfação (1 a 5 estrelas), atualização em memória e persistência no arquivo `data/dataset_historico_vila_cachos.csv`.

### 2.2 Pré-Aquecimento e Mecanismo *Keep-Alive*

Para evitar o atraso de inicialização a frio (*cold start*, de aproximadamente 50 segundos após 15 minutos de inatividade) característico do plano gratuito do Render, a aplicação emprega quatro camadas complementares de pré-aquecimento (*Keep-Alive*):

1. **Pré-aquecimento automático no navegador (`totem-ui/src/routes/__root.tsx`):** no momento em que o usuário abre qualquer rota do aplicativo (`RootComponent`), um efeito `useEffect` dispara imediatamente `fetch(\`\${API_URL}/\`, { method: "GET", cache: "no-store" })` e agenda um intervalo recorrente a cada **60 segundos** (`60_000 ms`) enquanto a aba permanecer aberta.
2. **Interceptador SSR `/api/keep-alive` (`totem-ui/src/server.ts`):** ao receber uma requisição em `/api/keep-alive`, o servidor SSR realiza um `GET` para `https://vila-cachos-ai.onrender.com/` com cabeçalho `User-Agent: Vercel-KeepAlive/1.0` e retorna JSON contendo `status`, `render_status`, `latency_ms`, `timestamp` e `render_response`.
3. **Agendamento via GitHub Actions (`.github/workflows/keep_alive_render.yml`):** executa o *job* `Render Keep-Alive Ping` a cada **10 minutos** (`cron: "*/10 * * * *"`), consultando `/` e `/health` na URL de produção.
4. **Daemon CLI auxiliar (`scripts/keep_alive_render.py`):** script utilitário para monitoramento contínuo ou disparo único (`--once`, `--interval`, `--url`, `--timeout`), exibindo latência por requisição e telemetria do `/health` a cada 10 *pings*.

### 2.3 Comportamento Offline e *Fallback* Resiliente

O cliente HTTP em `totem-ui/src/lib/api.ts` implementa tolerância a falhas para garantir que o totem não trave em caso de queda de rede ou indisponibilidade temporária da API:

* **Inicialização instantânea e *timeout* de 3,5 s (`fetchWithTimeout`):** as chamadas `obterHealth()` e `obterCatalogo()` aguardam no máximo `3500 ms`.
* **Fallback de Telemetria (`obterHealth`):** caso a API não responda, retorna o estado `status: "operacional (resiliente)"` com valores de referência (`total_clientes_historico: 1084`, `media_satisfacao_global: 4.54`, `num_clusters: 4`, `silhouette_score: 0.448`), sinalizando `Modo Resiliente` no cabeçalho do `/admin`.
* **Fallback do Catálogo (`obterCatalogo` e `admin.tsx`):** o painel administrativo carrega em `0 ms` a cópia canônica local `CATALOGO_OFICIAL_27` (`totem-ui/src/lib/catalogo-oficial.ts`), realizando a sincronização com `GET /catalogo` em segundo plano. Se o backend falhar ou retornar menos de 27 itens, o catálogo local permanece ativo.
* **Fallback de Recomendação (`recomendacaoDemo` em `TotemFlow.tsx`):** caso `POST /recommend?top_k=3` falhe ou retorne uma lista vazia, o totem invoca `recomendacaoDemo(perfilCapilar)` e apresenta uma prescrição demonstrativa coerente com a curvatura, porosidade e dano químico informados (*Acidificante ACID-C*, *Geleia Arvensis* e *Máscara Reconstrutora*).
* **Fallback na Visão Computacional (`PassoCurvatura.tsx`):** se `POST /diagnostico/imagem` falhar por erro de rede, é exibido o alerta `⚠️ Conexão offline com o modelo`, orientando o usuário a tentar outra foto ou prosseguir com a seleção manual pelos cartões de curvatura.

---

## 3. Módulo 1 — Fluxo do Cliente no Totem (`/` e `/totem`)

O módulo do cliente é controlado pelo componente `TotemFlow` (`totem-ui/src/components/totem/TotemFlow.tsx`), que transita entre quatro estados principais: `inicio` → `anamnese` (4 passos) → `processando` → `resultado`.

### 3.1 Tela de Acolhimento (`Inicio.tsx`)

Ao acessar `/` ou `/totem`, a cliente visualiza a tela de boas-vindas com fotografia em alta resolução, identidade visual *Slow Beauty & Ciência Capilar* e os três pilares metodológicos do sistema:

* **Cabeçalho:** logomarca `Vila Cachos` e subtítulo `Totem Inteligente de Diagnóstico Capilar`.
* **Chamada principal:** `Seu cacho tem uma história.` e `Descubra em menos de 1 minuto os cuidados ideais para a sua curvatura.`
* **Selos diferenciais:** `100% Personalizado`, `IA Híbrida Especialista` e `Explicabilidade Tricológica`.
* **Ação:** toque no botão `Iniciar Diagnóstico Capilar` para entrar na etapa 1 da anamnese.

![Tela inicial de acolhimento do Totem Vila Cachos](screenshots/01_totem_inicio.png)

---

### 3.2 Passo 1 de 4 — Curvatura e Diagnóstico Visual por Câmera/Foto (`PassoCurvatura.tsx`)

No primeiro passo (`Passo 1 de 4`), a barra de progresso destaca a etapa `CURVATURA` e apresenta a pergunta **`Qual é a sua curvatura?`** (*"Envie uma foto da mecha ou escolha manualmente."*).

A tela oferece dois modos complementares (paradigma *Human-in-the-Loop*):

1. **Diagnóstico Visual por IA (YOLOv8 + Morfologia):**
   * O card verde superior (`VISÃO COMPUTACIONAL — Deixe a IA ler sua mecha em milissegundos.`) contém o botão `📷 Tirar ou enviar foto`, ligado a um campo de arquivo (`accept="image/*"`, `capture="environment"`), compatível com câmera de totem/tablet ou envio de imagem local.
   * Ao selecionar a imagem, o frontend exibe uma pré-visualização e envia o arquivo para `POST /diagnostico/imagem` (aceitando JPEG, PNG e WebP até 10 MB).
   * No backend (`vision_engine.py`), a imagem passa por extração de descritores morfológicos OpenCV e classificação via **ONNX Runtime** (`assets/best.onnx`, com 4 classes: `0: careca_sem_cabelo`, `1: tipo_2_ondulado`, `2: tipo_3_cacheado`, `3: tipo_4_crespo`) ou *fallback* PyTorch/morfológico.
   * **Resultado válido:** quando `cabelo_detectado === true`, a interface mostra o rótulo da curvatura (`Ondulado (Tipo 2: 2A/2B/2C)`, `Cacheado (Tipo 3: 3A/3B/3C)` ou `Crespo (Tipo 4: 4A/4B/4C)`), etiquetas com `Confiança %`, `Frizz presente/baixo`, `Porosidade baixa/média/alta` e tempo de inferência em `ms`, além do botão **`Aplicar diagnóstico`** — que preenche automaticamente a curvatura, a porosidade aparente e inclui a queixa `"frizz"` se detectada.
   * **Proteção Anti-Outlier (Rejeição de Fotos sem Cabelo):** tanto o backend (`_verificar_presenca_mechas` e os limiares neurais `p_careca >= 0.20` ou `p_cabelo_total < 0.50`) quanto o frontend (`topoPareceCalvo()` e verificação de `densidade_bordas < 0.025` / `indice_frizz < 15.0` em `api.ts`) bloqueiam falsos positivos como superfícies lisas/carecas, pele, banners gráficos com cores não biológicas, papéis/documentos impressos, grades ortogonais ou ruído digital. Nesses casos, o card exibe `⚠️ Nenhum cabelo detectado na foto` com explicação e o atalho `📷 Tirar outra foto da mecha`, sem preencher valores fictícios.
2. **Seleção Manual (Fallback Obrigatório ou Ajuste Humano):**
   * Três cartões com ilustrações vetoriais (`Onda`) permitem selecionar ou corrigir manualmente o padrão do fio:
     * **`Ondulado`** — *Tipo 2 — ondas em S, leves e soltas.* (código `2`)
     * **`Cacheado`** — *Tipo 3 — cachos definidos em espiral.* (código `3`)
     * **`Crespo`** — *Tipo 4 — fios em zigue-zague, muito volume.* (código `4`)
   * O botão `Continuar →` permanece desabilitado até que uma curvatura seja selecionada. O botão `← Voltar` retorna à tela inicial.

![Passo 1 de 4 — Identificação de Curvatura com Visão Computacional e Seleção Manual](screenshots/02_totem_curvatura.png)

---

### 3.3 Passo 2 de 4 — Porosidade Capilar (`Anamnese.tsx`)

No segundo passo (`Passo 2 de 4` — `POROSIDADE`), o sistema exibe **`Como seus fios absorvem água?`** (*"A porosidade indica o quanto as cutículas capilares estão abertas."*), com três cartões de seleção única obrigatória:

* **`Baixa`** (código `1`): *Cutículas seladas, produto demora a penetrar.*
* **`Média`** (código `2`): *Equilibrada, absorve e retém hidratação perfeitamente.*
* **`Alta`** (código `3`): *Fios ásperos, secam rápido e perdem hidratação facilmente.*

![Passo 2 de 4 — Avaliação do Nível de Porosidade](screenshots/03_totem_porosidade.png)

---

### 3.4 Passo 3 de 4 — Histórico Químico e Transição Capilar (`Anamnese.tsx`)

No terceiro passo (`Passo 3 de 4` — `QUÍMICA`), a pergunta **`Qual o histórico químico dos fios?`** (*"Isso nos ajuda a equilibrar reposição lipídica e reconstrução proteica."*) apresenta três opções obrigatórias:

* **`100% Natural`** (código `0`): *Sem nenhuma química agressiva nos fios.*
* **`Transição Capilar`** (código `1`): *Parte do cabelo natural, parte ainda com química.*
* **`Danificado`** (código `2`): *Descoloração, tinturas constantes, relaxamento ou progressiva.*

Na conversão para o vetor tricológico de 8 dimensões (`TotemFlow.tsx`), a opção `Danificado` ativa `dano_quimico = 1`; a opção `Transição Capilar` ativa `transicao_capilar = 1`; e a combinação de `Danificado` (`quimica === 2`) com `Porosidade Alta` (`porosidade === 3`) ativa automaticamente a variável composta `alta_porosidade_quimica = 1`.

![Passo 3 de 4 — Histórico Químico e Transição Capilar](screenshots/04_totem_quimica.png)

---

### 3.5 Passo 4 de 4 — Queixas Clínicas (`Anamnese.tsx`)

No último passo (`Passo 4 de 4` — `QUEIXAS`), o sistema apresenta **`O que mais te incomoda no dia a dia?`** (*"Escolha quantas queixas quiser para direcionar o tratamento."*) com botões de seleção múltipla em formato de pílula (exibindo `✓` nos itens ativos):

* `Frizz excessivo e falta de definição` (`"frizz"` → `frizz_falta_definicao = 1`)
* `Ressecamento e pontas secas` (`"ressecamento"` → `ressecamento_opacidade = 1`)
* `Couro cabeludo sensível ou oleoso` (`"couro"` → `couro_sensivel_oleoso = 1`)
* `Perda de massa / quebra constante` (`"quebra"`)

**Regra de Manutenção Preventiva (nenhuma queixa marcada):** a seleção de queixas é **opcional** — o botão `Ver minha prescrição` fica habilitado mesmo sem marcações (`podeAvancar` é `true` no passo 4). Caso nenhuma queixa da taxonomia (`TAXONOMIA_QUEIXAS`) esteja ativa no perfil enviado ao backend, o método `_calcular_score_conteudo` (`recommender_engine.py`, linhas 164–166) aplica `score_terapeutico = 0.5` e gera a justificativa XAI **`"Uso geral de manutenção"`**, combinando compatibilidade de curvatura, peso adequado no fio e a Média Bayesiana do cluster para compor uma rotina preventiva equilibrada.

![Passo 4 de 4 — Seleção Múltipla de Queixas Clínicas](screenshots/05_totem_queixas.png)

---

### 3.6 Tela de Processamento (`Processando.tsx`)

Ao acionar `Ver minha prescrição`, o `TotemFlow` monta o vetor de 8 dimensões `[curvatura, porosidade, dano_quimico, ressecamento_opacidade, alta_porosidade_quimica, frizz_falta_definicao, transicao_capilar, couro_sensivel_oleoso]`, envia `POST /recommend?top_k=3` e exibe a tela de carregamento tricológico por no mínimo `3800 ms` enquanto pré-carrega o módulo de resultado.

Durante a espera, anéis animados (*ripple*) envolvem a logomarca `Vila Cachos` e quatro mensagens educativas alternam a cada `1400 ms`:
1. *"Processando vetor tricológico de 8 dimensões…"*
2. *"Cruzando formulações com a matriz de afinidade dermatológica…"*
3. *"Consultando histórico de 1.000+ clientes reais do salão…"*
4. *"Ajustando ponderação adaptativa bayesiana…"*

![Tela de Processamento com rotação de mensagens tricológicas](screenshots/06_totem_processando.png)

---

### 3.7 Tela de Resultado, Persona K-Means, Pesos Híbridos, XAI e Compartilhamento (`Resultado.tsx` e `ProdutoCard.tsx`)

Concluída a inferência, o totem apresenta a prescrição personalizada dividida em quatro blocos:

1. **Identificação da Persona K-Means:** exibe o selo do agrupamento (`Cluster Clínico #<id>`, ex.: `Cluster Clínico #2`), o subtítulo `DIAGNÓSTICO TRICOLÓGICO VILA CACHOS` e a descrição semântica gerada pelos centróides do K-Means (ex.: *`Persona 2: Foco em Cacheado (3), Porosidade Média, Com Química. Principais dores: Transição e Frizz/Definição.`*). No topo direito, o botão `Realizar novo diagnóstico` reinicia o fluxo para a próxima cliente.
2. **Painel de Transparência Algorítmica (XAI) — Composição Híbrida:** apresenta uma barra proporcional dividindo a contribuição entre **Matriz Especialista** (regras baseadas em conteúdo) e **Média Bayesiana (Salão)** (avaliações reais ponderadas pelo amortecedor de Laplace $C = 5.0$). No motor Python (`recommender_engine.py`), os pesos são adaptativos conforme o volume de avaliações do cluster: $\alpha_{\text{feedback}} = \min(0.60, N_{\text{cluster}} / 100.0)$ e $w_{\text{conteúdo}} = 1.0 - \alpha_{\text{feedback}}$; na tela do totem (`Resultado.tsx`), caso as chaves legadas `peso_conteudo_regras` / `peso_feedback_clientes` não sejam sobrescritas, a barra exibe o equilíbrio de referência `65%` / `35%`.
3. **Top 3 Cosméticos Prescritos (`ProdutoCard.tsx`):** cada cartão contém:
   * Fotografia oficial do frasco com selos de compatibilidade (`XX% compatível`) e categoria cosmética (ex.: `Finalizador Definição`, `Finalizador Fixação`).
   * Nome, descrição resumida dos ativos, nota estimada em estrelas (`★ 3.8 estimado`) e contagem amostral no cluster (`28 clientes no cluster`).
   * Decomposição numérica dos dois motores: `Afinidade com Fio` (`score_conteudo` em %) e `Satisfação Salão` (`score_feedback_bayesiano` em %).
   * Bloco explicável **`POR QUE PARA VOCÊ?`** com o motivo clínico extraído da queixa de maior afinidade (ex.: *`Alta eficácia contra 'Frizz falta definicao' (80%)`*).
4. **Compartilhamento da Rotina (`UC-05`):** ao final da página, o cartão *`Deseja levar seu cronograma capilar no celular?`* oferece duas ações com o texto pré-formatado contendo o diagnóstico da Persona e o Top 3 com justificativas:
   * **`Exibir QR Code`** (alterna para `Ocultar QR Code`): renderiza na tela do totem um QR Code apontando para o link formatado do WhatsApp, permitindo que a cliente capture a prescrição diretamente pela câmera do smartphone.
   * **`Enviar no WhatsApp`**: abre `https://api.whatsapp.com/send?text=...` em nova aba com a rotina pronta para envio.

![Tela de Resultado exibindo Persona K-Means, barra XAI, Top 3 cosméticos e compartilhamento](screenshots/07_totem_resultado_xai.png)

---

### 3.8 Coleta de Feedback Pós-Atendimento (1 a 5 Estrelas)

Na base de cada `ProdutoCard`, a seção **`Já usou este produto? Avalie:`** disponibiliza cinco botões de estrela (`1` a `5`). Ao tocar em uma estrela:

1. O frontend envia `POST /feedback` com o `perfil_cliente` sanitizado, o `nome_produto` exato e a `nota_satisfacao` (inteiro de 1 a 5).
2. O backend valida a existência do produto em `CATALOGO_PRODUTOS`, registra a avaliação em memória (`motor.registrar_feedback`), recalcula a média global do salão e grava o novo registro em `data/dataset_historico_vila_cachos.csv` por meio do `CsvFeedbackRepository`.
3. O cartão substitui as estrelas pela confirmação imediata retornada pela API (ex.: *`Avaliação 5★ registrada para o produto 'Arvensis Ativador de Cachos e Crespos'. Pesos do Cluster 2 recalibrados!`*), alimentando o ciclo contínuo de aprendizado bayesiano para futuras clientes do mesmo cluster.

![Confirmação visual de feedback 5 estrelas registrado e cluster recalibrado](screenshots/08_totem_feedback_sucesso.png)

---

### 3.9 Timeout de Segurança por Inatividade (`RNF-06`)

Como o totem opera em equipamento de uso compartilhado no salão, `TotemFlow.tsx` implementa um temporizador de segurança (`RNF-06`):

* Sempre que a interface sai da tela inicial (`etapa !== "inicio"`), um observador monitora eventos de interação (`mousedown`, `mousemove`, `keydown`, `scroll`, `touchstart`, `click`).
* Caso decorram **15 minutos** (`15 * 60 * 1000 ms`) sem nenhuma atividade, a função `reiniciar()` é disparada automaticamente, descartando os dados temporários da anamnese e do resultado em memória e retornando o totem à tela de acolhimento (`Inicio.tsx`) para preservar a privacidade da cliente anterior.

---

## 4. Módulo 2 — Painel Administrativo e Telemetria (`/admin`)

### 4.1 Acesso Restrito e Navegação Geral

Por questão de segurança e separação de perfis, a tela inicial do Totem não exibe nenhum botão ou link para a área administrativa. O acesso é restrito à **rota direta `/admin`** na URL do navegador.

O cabeçalho superior fixo (`AdminHeader.tsx`) disponibiliza:
* Botão **`← Voltar ao Totem`** (navega de volta para `/`).
* Identificação **`Painel do Gestor Técnico • Vila Cachos Tricologia & IA`**.
* Indicador dinâmico de conectividade (**`Operacional`** em verde quando conectado à API FastAPI, ou **`Modo Resiliente`** em âmbar quando operando com dados locais de contingência).
* Botão **`Sincronizar`**, que reexecuta `GET /health` e `GET /catalogo` sob demanda.

Logo abaixo, `AdminNavigation.tsx` organiza o painel em **4 abas principais**, carregadas sob demanda (*lazy loading*):
1. `1. Visão Geral (Dashboard)` (`Macro`)
2. `2. Telemetria & RNF-12` (`K=4`)
3. `3. Catálogo & Fórmulas` (`27`)
4. `4. Simulador Clínico (XAI)` (`Auditoria`)

---

### 4.2 Aba 1 — Visão Geral / Dashboard Executivo (`DashboardGeralTab.tsx`)

Tela inicial do `/admin`, projetada para oferecer ao gestor técnico um resumo imediato do sistema:

* **Banner Executivo (*Hero*):** apresenta o título *`Visão Executiva & Funil de Inteligência Capilar`* acompanhado de três selos operacionais à direita (`Backend Conectado (Render)` ou `Operação Resiliente Local`, `Inferência Ultrarrápida < 20ms` e `Memória Restrita 512MB RAM`).
* **4 Macro KPIs Clicáveis (`Indicadores Globais de Performance & Salão`):**
  1. **Histórico de Atendimentos:** exibe o total real de registros na base (ex.: `1084 clientes reais`) com atalho para a aba *Telemetria*.
  2. **Acervo Canônico 2024:** exibe `27 cosméticos` homologados *No/Low-Poo* nas 4 marcas parceiras, com atalho para o *Catálogo*.
  3. **Robustez RNF-12 (Silhouette):** exibe o `silhouette_score` retornado por `GET /health` (ex.: `0.231` na base atual de 1.084 registros, acompanhado do selo de referência de projeto `Robusto (>0.40)`), com atalho para auditar as 4 personas na *Telemetria*.
  4. **Média Bayesiana do Salão:** exibe a `media_satisfacao_global` calculada dinamicamente (ex.: `3.39 ★ ★ ★ ★ ★`), com atalho para o *Simulador Clínico*.
* **Funil de Recomendação em 5 Estágios:** cartões sequenciais (`Etapa 01` a `Etapa 05`) cobrindo *Anamnese & Queixas*, *Visão IA (YOLOv8)*, *K-Means Clustering*, *Ponderação Híbrida* e *Prescrição Personalizada*, cada um com botão de navegação direta para a aba correspondente.
* **Cobertura por Curvatura (Walker) e Mix de Marcas Parceiras:** barras proporcionais mostrando a cobertura do acervo (`Tipo 2 • Ondulados`: 20 cosméticos / 74%; `Tipo 3 • Cacheados`: 26 cosméticos / 96%; `Tipo 4 • Crespos`: 23 cosméticos / 85%) e a participação das 4 marcas (`Curly Care`: 8 fórmulas / 30%; `Arvensis`: 8 fórmulas / 30%; `Deva Curl`: 7 fórmulas / 26%; `Kah-Noa`: 4 fórmulas / 15%).
* **Cosméticos Carro-Chefe da Matriz:** destaque visual de 4 fórmulas estratégicas (`PROD_01`, `PROD_02`, `PROD_03` e `PROD_06`), cada uma com o botão **`Inspecionar Ficha`** para abrir o modal de detalhes.
* **Aprofundar nos Módulos Especialistas:** três cartões finais de atalho direto para os Módulos 02, 03 e 04.

![Aba 1 do Painel Admin — Visão Geral Executiva](screenshots/09_admin_dashboard.png)

---

### 4.3 Aba 2 — Telemetria & RNF-12 (`TelemetriaTab.tsx`)

Dedicada à auditoria científica do motor de Aprendizado de Máquina e ao atendimento do requisito não funcional **RNF-12**:

* **Indicadores em Tempo Real (`GET /health`):** exibe *Estado do Motor* (`Operacional`), *Base de Atendimentos* (`total_clientes_historico`), *Média Bayesiana Salão* (`media_satisfacao_global` com amortecedor de Laplace `C=5.0`) e *Silhouette Score (RNF-12)* (`silhouette_score`), além do selo `Inferência < 20ms (ONNX)`.
* **Métricas Formais de Clusterização (Silhouette e Inércia WCSS):** no backend (`VilaCachosRecommender.avaliar_qualidade_clusters()` em `recommender_engine.py`), o motor aplica o `StandardScaler` às 8 variáveis do histórico e computa:
  * **Coeficiente Silhouette (`silhouette_score`):** mede simultaneamente a coesão intra-cluster e a separabilidade entre os 4 grupos clínicos, sendo exposto em tempo real no card verde em destaque do painel.
  * **Inércia Intra-Cluster (`inercia_intra_cluster` / WCSS):** extraída de `kmeans.inertia_` (soma das distâncias euclidianas quadráticas das amostras até seus centróides), usada na calibração e validação científica para confirmar o ponto de inflexão (*método do cotovelo*) em $K=4$.
* **Clusters Clínicos de Anamnese (`K = 4 Perfis Clínicos`):** apresenta os quatro perfis identificados pelo K-Means, suas curvaturas-alvo, descrição clínica e cosméticos de referência:
  * `Persona 0 • Cachos Naturais` — Curvatura 3 (`3A / 3B / 3C`): *Arvensis Ativador*, *Curly Care Marshmallow*, *Arvensis Geleia*.
  * `Persona 1 • Ondas e Cachos Leves` — Curvatura 2 e 3 (`2A / 2B / 2C / 3A`): *Deva Curl Delight*, *Kah-Noa Super Light*, *Arvensis Suave*.
  * `Persona 2 • Alta Porosidade & Dano Químico` — Curvatura 2, 3 e 4 com Química: *Curly Care ACID-C*, *Deva Heaven in Hair*, *Curly Be Free*.
  * `Persona 3 • Crespos & Crespíssimos` — Curvatura 4 (`4A / 4B / 4C`): *Curly Care Manteiga*, *Arvensis Máscara 4*, *Deva Decadence*.
* **Metadados de Infraestrutura:** exibe no rodapé o `Endpoint Backend` ativo (`API_URL`) e os limites operacionais do servidor (`Render Cloud (512MB RAM Ceiling) • Concorrência Limitada (50 sockets) • Garbage Collection Forçada`).

![Aba 2 do Painel Admin — Telemetria Tricológica e RNF-12](screenshots/10_admin_telemetria.png)

---

### 4.4 Aba 3 — Catálogo & Fórmulas (`CatalogoTab.tsx` e `ProductDetailModal.tsx`)

Permite consultar, filtrar e inspecionar todo o acervo oficial de **27 cosméticos** (`PROD_01` a `PROD_27`) definidos em `catalog.py` e espelhados em `totem-ui/src/lib/catalogo-oficial.ts`:

* **Controles e Filtros Combináveis:**
  * **Alternador de Visualização:** **`Cards`** (grade responsiva com miniatura do frasco, metadados e top 3 afinidades) ou **`Tabela`** (tabela técnica comparativa com colunas *ID*, *Cosmético*, *Marca*, *Categoria*, *Curvaturas*, *Peso* e *Ações*).
  * **Busca Textual:** filtra em tempo real por nome do cosmético, marca ou categoria terapêutica.
  * **Filtro por Curvatura:** botões `Todas`, `Tipo 2`, `Tipo 3`, `Tipo 4`.
  * **Filtro por Marca:** botões `Todas (27)`, `Arvensis (8)`, `Curly Care (8)`, `Deva Curl (7)`, `Kah-Noa (4)`.
  * **Contador e Limpeza:** exibe `Exibindo X de 27 cosméticos catalogados` e o botão `Limpar todos os filtros` quando há filtros ativos.

![Aba 3 do Painel Admin — Catálogo Oficial com 27 Cosméticos e Filtros](screenshots/11_admin_catalogo.png)

#### Relação Completa dos 27 Cosméticos Oficiais do Acervo

| ID | Nome do Cosmético | Marca | Categoria | Curvaturas | Peso no Fio |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PROD_01` | Curly Care ACID-C (Acidificante Antiporosidade) | Curly Care | Tratamento Acidificante | 2, 3, 4 | Leve |
| `PROD_02` | Curly Care Manteiga Nutritiva | Curly Care | Máscara de Nutrição | 3, 4 | Pesado |
| `PROD_03` | Arvensis Geleia Forte Fixação | Arvensis | Finalizador Fixação | 2, 3, 4 | Médio |
| `PROD_04` | Arvensis Ativador de Cachos e Crespos | Arvensis | Finalizador Definição | 3, 4 | Médio |
| `PROD_05` | Arvensis Co-Wash Suave Cachos Naturais | Arvensis | Higienizador Condicionante | 2, 3, 4 | Leve |
| `PROD_06` | Deva Curl Delight (Volume e Leveza) | Deva Curl | Finalizador Leve | 2, 3 | Leve |
| `PROD_07` | Arvensis Shampoo Cachos Naturais | Arvensis | Shampoo Suave | 2, 3, 4 | Leve |
| `PROD_08` | Arvensis Condicionador Cachos Naturais | Arvensis | Condicionador | 2, 3, 4 | Leve |
| `PROD_09` | Arvensis Ativador de Cacheados e Ondulados | Arvensis | Finalizador Definição | 2, 3 | Leve |
| `PROD_10` | Arvensis Máscara de Crespo e Crespíssimo | Arvensis | Máscara de Nutrição | 4 | Pesado |
| `PROD_11` | Arvensis Geleia Suave Fixação | Arvensis | Finalizador Fixação Leve | 2, 3 | Leve |
| `PROD_12` | Kah-Noa Shampoo Gentleman | Kah-Noa | Shampoo Hidratante | 2, 3, 4 | Leve |
| `PROD_13` | Kah-Noa Keep Me Softly (Condicionador Limpante) | Kah-Noa | Higienizador Condicionante | 2, 3, 4 | Leve |
| `PROD_14` | Kah-Noa Geleia Mister Jelly | Kah-Noa | Finalizador Fixação | 2, 3, 4 | Médio |
| `PROD_15` | Kah-Noa Leave-in Super Light | Kah-Noa | Finalizador Leve | 2, 3 | Leve |
| `PROD_16` | Curly Care SPUME! Shampoo Hidratante | Curly Care | Shampoo Suave | 2, 3, 4 | Leve |
| `PROD_17` | Curly Care NO SPUME! Co-Wash Nutritivo | Curly Care | Higienizador Condicionante | 3, 4 | Médio |
| `PROD_18` | Curly Care HIGH CONDITION Condicionador | Curly Care | Condicionador | 2, 3, 4 | Médio |
| `PROD_19` | Curly Care Máscara Inteligente MARSHMALLOW | Curly Care | Máscara Multifuncional | 2, 3, 4 | Médio |
| `PROD_20` | Curly Care Creme BE FREE (Hidratação e Definição) | Curly Care | Finalizador Definição | 3, 4 | Pesado |
| `PROD_21` | Curly Care Gelatina FIX U | Curly Care | Finalizador Fixação | 2, 3, 4 | Médio |
| `PROD_22` | Deva Curl Shampoo No-Poo Original | Deva Curl | Shampoo Suave | 2, 3, 4 | Leve |
| `PROD_23` | Deva Curl Condicionador One Condition Original | Deva Curl | Condicionador | 2, 3, 4 | Médio |
| `PROD_24` | Deva Curl Shampoo No-Poo Decadence | Deva Curl | Shampoo Nutritivo | 3, 4 | Médio |
| `PROD_25` | Deva Curl Ativador Supercream | Deva Curl | Finalizador Definição | 3, 4 | Médio |
| `PROD_26` | Deva Curl Máscara Heaven in Hair | Deva Curl | Máscara de Nutrição | 2, 3, 4 | Pesado |
| `PROD_27` | Deva Curl Gel Finalizador Angéll | Deva Curl | Finalizador Fixação | 2, 3, 4 | Leve |

#### Modal de Detalhes Técnicos (`ProductDetailModal.tsx`)

Ao clicar em **`Inspecionar Ficha & Afinidades`** (no modo *Cards* ou no *Dashboard*), ou em **`Ver Detalhes`** (no modo *Tabela*), abre-se o modal acessível (`role="dialog"`, `aria-modal="true"`), travando temporariamente o *scroll* da página ao fundo e exibindo:
* Identificador (`PROD_XX`), categoria, nome, marca e imagem do frasco.
* **`DESCRIÇÃO OFICIAL DO SALÃO`**.
* **`Curvaturas Indicadas`** (destacando em verde os tipos compatíveis entre `Tipo 2`, `Tipo 3` e `Tipo 4`) e **`Peso no Fio`** (`Leve`, `Medio` ou `Pesado`).
* **`AFINIDADE TERAPÊUTICA (0 A 1.0)`** com barras proporcionais e valores exatos de `0.0` a `1.0` para todas as 5 queixas da matriz heurística (*Ressecamento e Opacidade*, *Porosidade / Dano Químico*, *Frizz / Falta de Definição*, *Transição Capilar* e *Couro Cabeludo Sensível*).
* **Fechamento acessível:** o modal pode ser fechado pressionando a **tecla `Esc`**, clicando fora da caixa do modal (**clique no *backdrop***), ou clicando nos botões **`X`** e **`Fechar Detalhes`**.

![Modal de Detalhes Técnicos e Afinidade Terapêutica do Produto](screenshots/12_admin_catalogo_modal.png)

---

### 4.5 Aba 4 — Simulador Clínico (XAI) (`SimuladorTab.tsx`)

Permite que o gestor ou profissional teste o motor híbrido em tempo real sem passar pelas telas sequenciais do totem:

* **Painel Esquerdo (`PARÂMETROS DO FIO & ANAMNESE`):**
  * *Curvatura Capilar (Walker):* `2 • Ondulado`, `3 • Cacheado`, `4 • Crespo`.
  * *Grau de Porosidade:* `Baixa`, `Média`, `Alta`.
  * *Histórico Químico:* `100% Natural`, `Transição`, `Com Química`.
  * *Queixas Relatadas:* caixas de seleção para `Frizz & Falta de Definição`, `Ressecamento & Pontas Secas` e `Couro Cabeludo Sensível / Oleoso`.
  * Botão **`Disparar Recomendação`**: envia o perfil para `POST /recommend?top_k=3`.
* **Painel Direito (Auditoria XAI):**
  * Exibe o badge do cluster atribuído (ex.: `Cluster Clínico #0`), o **Equilíbrio Híbrido** exato calculado pelo motor para aquele cluster (ex.: `Matriz Especialista 40% • Feedback de Salão 60%`) e o texto descritivo da Persona.
  * Lista o **`TOP 3 COSMÉTICOS PRESCRITOS COM JUSTIFICATIVA XAI:`** ordenados de 1 a 3, mostrando categoria, `Justificativa XAI:`, `Score` híbrido com 3 casas decimais (ex.: `Score: 0.871`) e nota estimada em estrelas (ex.: `4.5 ★`).

![Aba 4 do Painel Admin — Simulador Clínico e Auditoria XAI em Tempo Real](screenshots/13_admin_simulador.png)

---

## 5. Tratamento de Erros e Códigos de Resposta

A API RESTful FastAPI implementa validação estrita de contratos, controle de taxa por IP real (suportando *proxy* reverso via cabeçalho `X-Forwarded-For` em `dependencies.py`) e tratamento global de exceções sem exposição de *stack traces* (`api.py`).

| Código HTTP | Origem / Endpoint | Condição que Dispara o Erro | Comportamento da API e Resposta no Frontend |
| :--- | :--- | :--- | :--- |
| **429** *Too Many Requests* | `POST /recommend`, `POST /feedback`, `POST /diagnostico/imagem` | Excesso de requisições pelo mesmo IP via `slowapi` (`10/minute` em `/recommend` e `/feedback`; `20/minute` em `/diagnostico/imagem`). | A API bloqueia temporariamente a origem com mensagem de *Rate Limit* excedido. No Totem (`TotemFlow.tsx`), eventual falha em `/recommend` aciona o *fallback* local `recomendacaoDemo()` para não interromper o atendimento. |
| **422** *Unprocessable Entity* | `POST /recommend`, `POST /feedback`, `POST /diagnostico/imagem` | **1)** Violação de esquema Pydantic (`ClienteProfile` com `curvatura` fora de `{2,3,4}`, `porosidade` fora de `{1,2,3}`, *flags* fora de `{0,1}`; ou `FeedbackInput` com `nota_satisfacao` fora de `1..5` ou `nome_produto > 200` chars).<br>**2)** Falha na validação binária de *magic bytes* (`verificar_magic_bytes_imagem`) ou decodificação da imagem em `/diagnostico/imagem`. | A API retorna JSON detalhando o campo inválido ou a mensagem `"Conteúdo binário não corresponde a uma imagem válida (JPEG, PNG ou WebP)."`. Na tela de visão computacional, erros HTTP disparam o alerta amigável permitindo envio de outra foto ou seleção manual. |
| **400** *Bad Request* | `POST /feedback` | O campo `nome_produto` enviado não corresponde a nenhum dos 27 produtos cadastrados em `CATALOGO_PRODUTOS`. | A API responde com `detail: "Produto '<nome>' não encontrado no catálogo oficial da Vila Cachos."`, evitando poluição da base histórica CSV. |
| **413** *Payload Too Large* / **415** *Unsupported Media Type* | `POST /diagnostico/imagem` | Arquivo maior que `10 MB` (`MAX_UPLOAD_BYTES = 10 * 1024 * 1024`) ou `content_type` diferente de `image/jpeg`, `image/png`, `image/webp` e `image/jpg`. | Rejeição imediata antes da inferência ONNX, protegendo a memória do servidor (teto de 512 MB RAM no Render). |
| **503** *Service Unavailable* | `GET /health`, `POST /recommend`, `POST /feedback` | Motor `VilaCachosRecommender` ainda não ajustado (`is_fitted == False`) ou repositório CSV indisponível (`get_motor()` / `get_repository()` em `dependencies.py`). | A API retorna HTTP 503 com detalhe operacional. No frontend (`totem-ui/src/lib/api.ts`), timeouts (> 3,5 s) ou HTTP ≥ 500 ativam automaticamente o **Modo Resiliente**: `obterHealth()` retorna métricas de contingência, `obterCatalogo()` entrega `CATALOGO_OFICIAL_27` e `TotemFlow.tsx` utiliza `recomendacaoDemo()`. |
| **500** *Internal Server Error* | Qualquer rota (`api.py`) | Exceção inesperada em tempo de execução. | Interceptada por `global_exception_handler`, registra o log interno e devolve mensagem genérica segura (`"Ocorreu um erro interno no servidor ao processar a requisição."`). |
