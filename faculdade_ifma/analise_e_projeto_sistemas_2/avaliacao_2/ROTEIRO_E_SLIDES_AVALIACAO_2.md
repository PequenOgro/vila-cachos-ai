# Roteiro de Apresentação e Guia dos Slides — Avaliação 2 (APS II)

**Instituição:** Instituto Federal do Maranhão (IFMA) — Campus Monte Castelo  
**Disciplina:** Análise e Projeto de Sistemas II  
**Docente:** Profª. Eveline de Jesus Viana Sá  
**Projeto:** Vila Cachos AI — Totem Inteligente de Diagnóstico Capilar & Recomendação Híbrida Explicável  
**Apresentação:** [`APRESENTACAO_AVALIACAO_2_ANALISE_II.pptx`](APRESENTACAO_AVALIACAO_2_ANALISE_II.pptx) | [`APRESENTACAO_AVALIACAO_2_ANALISE_II.pdf`](APRESENTACAO_AVALIACAO_2_ANALISE_II.pdf) (14 slides, 16:9)

---

## 1. Divisão Geral da Equipe (14 Slides • ~13 minutos)

| Bloco | Apresentador | Slides | Foco Principal | Tempo Estimado |
| :--- | :--- | :---: | :--- | :---: |
| **Bloco 1** | **Marcos Vinícius** | **01 a 05** | Capa, Novas Funcionalidades pós-Av. 1, Reconciliações Documentais e Arquitetura Atualizada (`SOFTWARE_ARCHITECTURE.md`) | ~4–5 min |
| **Bloco 2** | **Jordan** | **06 a 09** | Manual do Totem (`/`, `/totem`), Visão YOLOv8 ONNX + Anti-Outlier + Fallback Manual, Passos 2–4 + `RNF-06` (15 min) e XAI/WhatsApp/QR/Feedback | ~4 min |
| **Bloco 3** | **Rafael** | **10 a 14** | Manual do Painel `/admin` (4 abas), **Codificação da UML** (Diagrama de Classes + Sequências `UC-03`/`UC-05`), Qualidade/Testes e Conclusão | ~4–5 min |

---

## 2. Mensagem Pronta para Alinhamento no WhatsApp

```text
Fala pessoal (Marcos, Jordan e Rafael)! Fechamos os 14 slides da Avaliação 2 de APS II (Profa. Eveline) com os prints reais do Totem/Admin e o mapeamento literal UML -> Código.

Divisão equilibrada (~13 min no total):
1️⃣ Marcos (Slides 1–5 | ~4–5 min): Capa, novidades pós-Av.1 (painel /admin 4 abas, 27 cosméticos reais, RNF-06, ONNX 4 classes, Keep-Alive, 95 testes E2E), reconciliação dos UCs/RNFs (documento à parte) e arquitetura full-stack atualizada.
2️⃣ Jordan (Slides 6–9 | ~4 min): Manual do Totem (/ e /totem) com os prints reais — acolhimento sem botão admin, Passo 1 (YOLOv8 ONNX + filtro anti-outlier + fallback manual), Passos 2–4 (regra de manutenção preventiva + timeout 15 min RNF-06) e Resultado XAI + QR/WhatsApp + Feedback 1–5★.
3️⃣ Rafael (Slides 10–14 | ~4–5 min): Manual do /admin (4 abas com prints reais), Codificação da UML (Classes em schemas/recommender/repository + Sequências UC-03 e UC-05 com linhas exatas), testes (Vitest 5/5, ESLint 0 erros, OWASP 8/8, 95 E2E) e fechamento.

Dica rápida: cada slide já está com notas do orador no PPTX. Na transição: Marcos passa pro Jordan no slide 6 ("operação do Totem"), e Jordan passa pro Rafael no slide 10 ("Painel Admin e Codificação da UML"). Bora revisar! 🚀
```

---

## 3. Roteiro Detalhado Slide a Slide

### Bloco 1 — Marcos Vinícius (Slides 01 a 05)

#### Slide 01 — Capa & Contexto da Entrega (Avaliação 2)
* **Visual:** Imagem principal do totem ([`hero.webp`](../../../totem-ui/src/assets/hero.webp)) à direita; identificação institucional e cartão com a divisão dos 3 apresentadores à esquerda.
* **Pontos-chave:** Transição da *baseline* da Avaliação 1 (`29/10/2026`, commit `4fdb8b6`) até a consolidação final (`b774b23`) com os 3 entregáveis exigidos (Manual, Codificação da UML e Documento à Parte).
* **Fala sugerida:** *"Boa noite, Professora Eveline e colegas. Na Avaliação 1 apresentamos a modelagem completa do Vila Cachos AI. Hoje, na Avaliação 2, entregamos o sistema full-stack em produção, o Manual de Funcionamento validado com capturas reais, a Codificação da UML rastreada linha a linha e o Documento à Parte de Novas Funcionalidades e Alterações. Eu abro com a evolução e a arquitetura (Slides 1 a 5), o Jordan demonstra o Totem (Slides 6 a 9) e o Rafael fecha com o Painel Admin, a codificação da UML e os testes (Slides 10 a 14)."*

#### Slide 02 — Novas Funcionalidades Pós-Av. 1 (1/2): Painel `/admin` & Catálogo Real
* **Visual:** Linha do tempo `4fdb8b6` → `2c8df49` → `b774b23` + 3 cards (*Painel `/admin` em 4 Abas*, *Catálogo Oficial Real (27)*, *Segurança & Timeout `RNF-06`*).
* **Pontos-chave:** Tema *Dark Luxury Salon Atelier*, carregamento em `0 ms` com `CATALOGO_OFICIAL_27` + `React.lazy`, 27 cosméticos reais (`PROD_01`..`PROD_27`) de 4 marcas com 25 `.webp` + `ProductDetailModal.tsx` (`Esc`/backdrop), remoção do botão admin de `Inicio.tsx` e timeout de 15 min (`TotemFlow.tsx`).
* **Fala sugerida:** *"Após a Avaliação 1, evoluímos além dos diagramas originais. Primeiro, construímos um painel administrativo completo em `/admin` com 4 abas e carregamento instantâneo. Segundo, substituímos o catálogo inicial pelos 27 cosméticos reais do salão com fotos WebP e modal acessível por tecla Esc. Terceiro, isolamos a tela inicial do totem removendo o acesso admin e implementamos o timeout RNF-06 de 15 minutos."*

#### Slide 03 — Novas Funcionalidades Pós-Av. 1 (2/2): Visão ONNX, Keep-Alive & E2E
* **Visual:** 3 cards (*Visão YOLOv8 ONNX 4 Classes*, *Compartilhamento & Keep-Alive*, *Suíte E2E Opaque-Box 95 Testes*).
* **Pontos-chave:** `YoloHairClassifier` com `assets/best.onnx` (4 classes incluindo `careca_sem_cabelo`), filtro biológico de 8 critérios + `topoPareceCalvo()` no frontend, compartilhamento WhatsApp/QR Code (`Resultado.tsx`), Keep-Alive em 4 camadas (`/api/keep-alive`, `__root.tsx`, GitHub Actions `*/10 * * * *`, `scripts/keep_alive_render.py`) e suíte E2E de 95 cenários (40+41+8+6) protegida por `CsvBackupGuard`.
* **Fala sugerida:** *"Em Visão Computacional, migramos para ONNX Runtime com 4 classes e um filtro biológico de 8 critérios contra outliers. No resultado, incluímos envio por WhatsApp e QR Code, além de 4 camadas Keep-Alive contra hibernação no Render. Para garantir estabilidade, criamos uma suíte E2E de 95 cenários protegida por verificação SHA-256 do CSV histórico."*

#### Slide 04 — Alterações & Reconciliações Documentais (Documento à Parte)
* **Visual:** Tabela comparativa da padronização `UC-01`..`UC-07` + 2 cards inferiores (*Expansão Formal do Escopo/Atores* e *Expansão & Padronização de `RF-01`..`22` e `RNF-01`..`12`*).
* **Pontos-chave:** Reconciliação explícita entre `docs/modelagem_uml.md`, `CONTEUDO_SLIDES_CANVA_AVALIACAO_1.md` e `diagramas/sequencias.drawio` / `diagramas/*.mermaid`; inclusão formal do YOLOv8 ONNX (antes fora de escopo em `contexto_atores_casos_uso.md`), ampliação do Gestor para `/admin` 4 abas e unificação de `RNF-03` (*Rate Limit*) e `RNF-06` (*Timeout 15 min*).
* **Fala sugerida:** *"No documento à parte registramos todas as reconciliações entre a Avaliação 1 e o sistema final. Haviam divergências de numeração entre o PDF antigo e os diagramas draw.io — padronizamos tudo em UC-01 a UC-07, formalizamos a entrada da Visão YOLOv8 e das 4 abas do Gestor e unificamos RNF-03 e RNF-06."*

#### Slide 05 — Arquitetura Atualizada Full-Stack (Clean Architecture, BCE & DIP)
* **Visual:** Diagrama em 4 camadas (*Boundary Vercel*, *Controller Render*, *Entity/Domain*, *Persistence DIP*).
* **Pontos-chave:** Atualização de [`docs/architecture/SOFTWARE_ARCHITECTURE.md`](../../../docs/architecture/SOFTWARE_ARCHITECTURE.md) com o 5º *Bounded Context* (`totem-ui`), pipeline de recomendação em 6 estágios (*Source → Hydrator → Filter → Scorer → Selector → SideEffect*), ONNX Runtime e DIP via `FeedbackRepository` (`ABC`).
* **Fala sugerida:** *"Fechando meu bloco, este diagrama resume `SOFTWARE_ARCHITECTURE.md`: na camada Boundary (Vercel) isolamos o Totem e o Admin; no Controller (Render/FastAPI) aplicamos OWASP, SlowAPI e Pydantic; no Domínio rodam o K-Means com Média Bayesiana e o YOLOv8 ONNX; e na Persistência aplicamos Inversão de Dependência com `FeedbackRepository`. Passo agora ao Jordan para o Manual do Totem."*

---

### Bloco 2 — Jordan (Slides 06 a 09)

#### Slide 06 — Manual do Totem (`/`, `/totem`): Acolhimento & Resiliência
* **Visual:** Screenshot real [`01_totem_inicio.png`](screenshots/01_totem_inicio.png) + card explicativo de `Inicio.tsx` e `TotemFlow.tsx`.
* **Pontos-chave:** Máquina de estados (`inicio` → `anamnese` → `processando` → `resultado`), selos metodológicos, ausência de botão `/admin`, pré-aquecimento em `__root.tsx` e *fallback* offline (`fetchWithTimeout` 3,5 s + `recomendacaoDemo()`).
* **Fala sugerida:** *"Obrigado, Marcos. No Manual de Funcionamento começamos pelo fluxo público do Totem em `/` e `/totem`. Esta é a captura real da tela inicial (`Inicio.tsx`). Por segurança, não existe acesso ao painel admin aqui. Enquanto a cliente inicia, o sistema pré-aquece a API e garante contingência com `recomendacaoDemo` caso a rede falhe."*

#### Slide 07 — Manual do Totem — Passo 1: Visão YOLOv8 ONNX, Anti-Outlier & Fallback
* **Visual:** Screenshot real [`02_totem_curvatura.png`](screenshots/02_totem_curvatura.png) + card *Diagnóstico Visual + Human-in-the-Loop*.
* **Pontos-chave:** Upload `multipart/form-data` para `POST /diagnostico/imagem`, classificação em 4 classes via `assets/best.onnx`, rejeição anti-outlier (8 critérios no backend + `topoPareceCalvo()` em `api.ts`) e seleção manual obrigatória desbloqueada (Ondulado 2, Cacheado 3, Crespo 4).
* **Fala sugerida:** *"No Passo 1 (`PassoCurvatura.tsx`), aplicamos o paradigma Human-in-the-Loop: a cliente pode enviar foto da mecha para o YOLOv8 ONNX de 4 classes. Se enviar uma foto inválida, papel ou couro cabeludo sem cabelo, o filtro biológico e o `topoPareceCalvo()` bloqueiam o falso positivo com aviso amigável, mantendo os 3 cartões manuais sempre disponíveis."*

#### Slide 08 — Manual do Totem — Passos 2–4, Vetor 8D, Manutenção & Timeout `RNF-06`
* **Visual:** Grid 2×2 (*Passo 2 Porosidade*, *Passo 3 Histórico Químico*, *Passo 4 Queixas & Manutenção*, *Segurança Timeout `RNF-06`*).
* **Pontos-chave:** Mapeamento do vetor $\mathbb{R}^8$ (incluindo `alta_porosidade_quimica = 1` quando `quimica === 2 && porosidade === 3`), **Regra de Manutenção Preventiva** (0 queixas → `score_terapeutico = 0.5`, `"Uso geral de manutenção"`), tela `Processando.tsx` (3.800 ms) e `RNF-06` em `TotemFlow.tsx` (L65–87: 6 eventos, 15 min → `reiniciar()`).
* **Fala sugerida:** *"Nos passos 2, 3 e 4 coletamos porosidade, química e queixas. Se nenhuma queixa for marcada, o motor aplica a regra de manutenção preventiva com score 0.5. E pensando em equipamento compartilhado no salão, o RNF-06 monitora 6 eventos de interação e reinicia a sessão após 15 minutos de inatividade para proteger a privacidade da cliente."*

#### Slide 09 — Manual do Totem — Resultado XAI, WhatsApp/QR Code & Feedback (`UC-05`)
* **Visual:** Screenshots reais [`07_totem_resultado_xai.png`](screenshots/07_totem_resultado_xai.png) e [`08_totem_feedback_sucesso.png`](screenshots/08_totem_feedback_sucesso.png) + card resumo.
* **Pontos-chave:** Persona K-Means #2, barra de composição híbrida (Matriz Especialista vs. Média Bayesiana $C=5.0$), Top 3 com `"POR QUE PARA VOCÊ?"`, exportação por QR Code / WhatsApp (`Resultado.tsx`) e avaliação 1–5★ (`ProdutoCard.tsx`) recalibrando o cluster via `POST /feedback`.
* **Fala sugerida:** *"Na tela final, o Totem mostra a Persona K-Means, a barra XAI e o Top 3 com a justificativa clínica de cada cosmético. Na direita, vemos o retorno visual imediato da avaliação 5 estrelas gravando no histórico e recalibrando o cluster, além dos botões de QR Code e WhatsApp. Passo agora ao Rafael para o Painel Admin e a Codificação da UML."*

---

### Bloco 3 — Rafael (Slides 10 a 14)

#### Slide 10 — Manual Admin (`/admin`) — Abas 1 e 2: Dashboard Executivo & Telemetria
* **Visual:** Screenshots reais [`09_admin_dashboard.png`](screenshots/09_admin_dashboard.png) (visão superior) e [`10_admin_telemetria.png`](screenshots/10_admin_telemetria.png) + 2 cards descritivos.
* **Pontos-chave:** Acesso direto `/admin`, `AdminHeader` (*Operacional* vs. *Modo Resiliente*), Aba 1 (4 KPIs clicáveis, funil de 5 estágios, cobertura Walker e marcas) e Aba 2 (telemetria real de `GET /health`, *Silhouette Score*, Inércia WCSS e 4 Personas K-Means sob limite de 512 MB RAM).
* **Fala sugerida:** *"Obrigado, Jordan. No Painel Administrativo `/admin`, o gestor tem quatro abas. Na Aba 1 (Visão Geral), acompanha os 4 macro KPIs e o funil de 5 estágios. Na Aba 2 (Telemetria & RNF-12), audita em tempo real os dados do `/health`, o Silhouette Score e a Inércia WCSS calculados por `avaliar_qualidade_clusters()`, além das 4 Personas do K-Means."*

#### Slide 11 — Manual Admin (`/admin`) — Abas 3 e 4: Catálogo (27) & Simulador XAI
* **Visual:** Screenshots reais [`11_admin_catalogo.png`](screenshots/11_admin_catalogo.png) (visão superior) e [`13_admin_simulador.png`](screenshots/13_admin_simulador.png) + 2 cards descritivos.
* **Pontos-chave:** Aba 3 (`CatalogoTab.tsx`): 27 produtos oficiais, alternância Cards/Tabela, filtros por curvatura e marca, `ProductDetailModal.tsx` (`Esc`/backdrop); Aba 4 (`SimuladorTab.tsx`): simulação direta em `POST /recommend?top_k=3` exibindo cluster, pesos adaptativos reais e scores em 3 casas decimais.
* **Fala sugerida:** *"Na Aba 3, o gestor pesquisa e filtra os 27 cosméticos reais e inspeciona a matriz de afinidade terapêutica no modal acessível por tecla Esc. Na Aba 4 (Simulador Clínico XAI), testamos qualquer perfil contra o motor real para auditar o cluster e os pesos adaptativos antes de prescrever no salão."*

#### Slide 12 — Codificação da UML (1/2): Diagrama de Classes → Código em Produção
* **Visual:** 3 blocos de código literal extraídos de `schemas/recommendation.py` (L10–95), `recommender_engine.py` (L24–49) e `repositories/feedback_repository.py` (L37–93) + faixa de rastreabilidade.
* **Pontos-chave:** Correspondência exata com `docs/modelagem_dados_classes.md`: estereótipos `<<Pydantic Schema>>`, `<<Service Engine>>` (`VilaCachosRecommender`) e `<<Interface / ABC>>` (`FeedbackRepository` / `CsvFeedbackRepository` via DIP).
* **Fala sugerida:** *"Entrando na Codificação da UML, mostramos como o Diagrama de Classes foi materializado: os contratos Pydantic validam entrada e saída com tipos literais; `VilaCachosRecommender` encapsula `StandardScaler`, `KMeans(K=4)` e o prior bayesiano `C=5.0`; e `FeedbackRepository` (ABC) desacopla a persistência em CSV do núcleo de domínio."*

#### Slide 13 — Codificação da UML (2/2): Sequências `UC-03` e `UC-05` → Código Real
* **Visual:** 2 painéis lado a lado com o fluxo BCE e trechos literais de código para `UC-03` (`TotemFlow.tsx`, `routers/recommendation.py`, `recommender_engine.py`) e `UC-05` (`ProdutoCard.tsx`, `register_feedback`, `registrar_feedback`, `salvar_feedback`).
* **Pontos-chave:** Rastreabilidade das mensagens e fluxos alternativos (`429` SlowAPI, `422` Pydantic, `503` `get_motor`, `400` catálogo em `POST /feedback`), cálculo de $\alpha = \min(0.60, n_{\text{cluster}}/100)$ e sanitização `sanitizar_campo_csv()` (OWASP A03).
* **Fala sugerida:** *"Aqui mapeamos os diagramas de sequência UC-03 e UC-05 para o código real. Em UC-03, `finalizarAnamnese` aciona `POST /recommend` protegido por SlowAPI e executa o loop híbrido sobre os 27 produtos. Em UC-05, o clique nas estrelas em `ProdutoCard.tsx` valida o produto no catálogo oficial, atualiza a média em memória e grava no CSV com proteção contra CSV Injection."*

#### Slide 14 — Qualidade, Testes Automatizados & Conclusão da Avaliação 2
* **Visual:** 3 cards (*Frontend, Lint & Chrome*, *Backend Pytest, Segurança & E2E*, *Entregáveis Consolidados*) + banner final da equipe.
* **Pontos-chave:** `vitest` **5/5**, `eslint` **0 erros**, Chrome headless (`0` console/page errors), `test_security_matrix.py` **8/8**, `test_repository.py` **1/1**, `tests/e2e/` **95 cenários** (com menção honesta a `test_api.py` 4/5 onde 1 teste de imagem aguarda dataset local ausente), e os 3 PDFs A4 + 13 screenshots + Apresentação.
* **Fala sugerida:** *"Para encerrar, todo o sistema passou por verificação automatizada rigorosa: 5/5 no Vitest e 0 erros no ESLint no frontend, 8/8 na matriz de segurança OWASP, 1/1 no repositório DIP, 95 cenários E2E e validação real em Chrome sem erros de console. Todos os documentos em PDF, códigos e capturas estão entregues no repositório. Muito obrigado, Professora Eveline e colegas — estamos prontos para as perguntas!"*

---

## 4. Perguntas Prováveis da Banca (Cola Rápida)

1. **Por que a numeração dos Casos de Uso mudou em relação a alguns documentos da Avaliação 1?**  
   *Resposta (Marcos):* Na Avaliação 1 havia divergência interna entre `docs/modelagem_uml.md` e os diagramas em `diagramas/sequencias.drawio`. Na Avaliação 2 consolidamos o padrão canônico `UC-01`..`UC-07` e registramos a tabela completa de equivalência no Documento à Parte (`DOCUMENTO_NOVAS_FUNCIONALIDADES_E_ALTERACOES.md`).
2. **O que acontece se a cliente enviar uma foto sem cabelo ou o servidor estiver offline?**  
   *Resposta (Jordan):* O `vision_engine.py` (ONNX 4 classes + 8 critérios morfológicos) e a função `topoPareceCalvo()` em `api.ts` rejeitam o *outlier* com aviso amigável e mantêm os 3 cartões manuais sempre ativos (*Human-in-the-Loop*). Se `/recommend` cair ou passar de 3,5 s, o Totem aciona `recomendacaoDemo()`.
3. **Como o Diagrama de Classes garante que trocar o CSV por PostgreSQL não quebrará o motor de IA?**  
   *Resposta (Rafael):* Pela Inversão de Dependência (`FeedbackRepository` ABC em `repositories/feedback_repository.py`). Tanto `routers/recommendation.py` quanto `dependencies.py` operam sobre a interface abstrata, bastando injetar uma nova classe concreta SQL sem alterar `VilaCachosRecommender`.
