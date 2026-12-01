"""
scripts/gerar_slides_avaliacao_2_pptx.py
Gera a apresentação executiva (14 slides widescreen 16:9) da Avaliação 2
da disciplina de Análise e Projeto de Sistemas II (IFMA — Profª. Eveline Sá).

Divisão equilibrada entre os 3 integrantes:
- Marcos Vinícius (Slides 1 a 5): Capa, Novas Funcionalidades, Reconciliações e Arquitetura Atualizada
- Jordan (Slides 6 a 9): Manual do Totem (/, /totem), Visão YOLOv8/Fallback, Anamnese, RNF-06 e XAI/Feedback
- Rafael (Slides 10 a 14): Manual Painel /admin (4 abas), Codificação UML (Classes + UC-03/UC-05), Testes e Conclusão
"""

import io
import os
import pptx
from PIL import Image
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AV2_DIR = os.path.join(
    BASE_DIR, "faculdade_ifma", "analise_e_projeto_sistemas_2", "avaliacao_2"
)
SCREENSHOTS_DIR = os.path.join(AV2_DIR, "screenshots")
OUTPUT_PPTX = os.path.join(AV2_DIR, "APRESENTACAO_AVALIACAO_2_ANALISE_II.pptx")

# Paleta Visual Executiva (Dark Slate + Vila Cachos Emerald)
COLOR_BG_DARK = RGBColor(15, 23, 42)        # Slate 900 (#0F172A)
COLOR_CARD_DARK = RGBColor(30, 41, 59)      # Slate 800 (#1E293B)
COLOR_CODE_BG = RGBColor(11, 18, 15)        # Dark Luxury Surface (#0B120F)
COLOR_BORDER = RGBColor(51, 65, 85)         # Slate 700 (#334155)
COLOR_EMERALD = RGBColor(16, 185, 129)      # Emerald 500 (#10B981)
COLOR_GREEN_DARK = RGBColor(27, 67, 50)     # Forest Green (#1B4332)
COLOR_CYAN = RGBColor(56, 189, 248)         # Sky 400 (#38BDF8)
COLOR_AMBER = RGBColor(245, 158, 11)        # Amber 500 (#F59E0B)
COLOR_WHITE = RGBColor(248, 250, 252)       # Slate 50 (#F8FAFC)
COLOR_MUTED = RGBColor(148, 163, 184)       # Slate 400 (#94A3B8)
COLOR_CODE_TXT = RGBColor(209, 250, 229)    # Emerald 100 (#D1FAE5)

SLIDE_W = 13.333
SLIDE_H = 7.5


def set_slide_background(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = COLOR_BG_DARK


def add_header(slide, title, category, speaker_name, speaker_num, slide_num, total_slides=14):
    # Tag de Categoria + Speaker Badge
    tb_tag = slide.shapes.add_textbox(Inches(0.65), Inches(0.30), Inches(10.5), Inches(0.32))
    tf_tag = tb_tag.text_frame
    tf_tag.word_wrap = True
    tf_tag.margin_left = tf_tag.margin_right = tf_tag.margin_top = tf_tag.margin_bottom = 0
    p_tag = tf_tag.paragraphs[0]

    r_cat = p_tag.add_run()
    r_cat.text = f"{category.upper()}   |   "
    r_cat.font.name = "Arial"
    r_cat.font.size = Pt(9.5)
    r_cat.font.bold = True
    r_cat.font.color.rgb = COLOR_CYAN

    r_spk = p_tag.add_run()
    r_spk.text = f"APRESENTADOR {speaker_num}: {speaker_name.upper()}"
    r_spk.font.name = "Arial"
    r_spk.font.size = Pt(9.5)
    r_spk.font.bold = True
    r_spk.font.color.rgb = COLOR_EMERALD

    # Badge numérico no canto direito
    tb_num = slide.shapes.add_textbox(Inches(11.3), Inches(0.30), Inches(1.38), Inches(0.32))
    tf_num = tb_num.text_frame
    tf_num.margin_left = tf_num.margin_right = tf_num.margin_top = tf_num.margin_bottom = 0
    p_num = tf_num.paragraphs[0]
    p_num.alignment = PP_ALIGN.RIGHT
    r_num = p_num.add_run()
    r_num.text = f"SLIDE {slide_num:02d}/{total_slides:02d}"
    r_num.font.name = "Arial"
    r_num.font.size = Pt(9.5)
    r_num.font.bold = True
    r_num.font.color.rgb = COLOR_MUTED

    # Título Principal
    tb_title = slide.shapes.add_textbox(Inches(0.65), Inches(0.62), Inches(12.03), Inches(0.55))
    tf_title = tb_title.text_frame
    tf_title.word_wrap = True
    tf_title.margin_left = tf_title.margin_right = tf_title.margin_top = tf_title.margin_bottom = 0
    p_title = tf_title.paragraphs[0]
    p_title.text = title
    p_title.font.name = "Arial"
    p_title.font.size = Pt(20)
    p_title.font.bold = True
    p_title.font.color.rgb = COLOR_WHITE

    # Linha divisória
    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(1.22), Inches(12.03), Pt(1.5)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = COLOR_EMERALD
    line.line.color.rgb = COLOR_EMERALD


def add_footer(slide, left_text="Vila Cachos AI • IFMA Análise e Projeto de Sistemas II (Avaliação 2)"):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(7.14), Inches(12.03), Inches(0.24))
    tf = tb.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = left_text
    p.font.name = "Arial"
    p.font.size = Pt(8)
    p.font.color.rgb = COLOR_MUTED


def add_notes(slide, notes_text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text


def add_card(slide, x, y, w, h, bg=COLOR_CARD_DARK, border=COLOR_BORDER, border_pt=1.0):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = bg
    card.line.color.rgb = border
    card.line.width = Pt(border_pt)
    return card


def add_bullets_box(slide, x, y, w, h, heading, heading_color, items, heading_size=11, body_size=9.2, space_after=5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    p.text = heading
    p.font.name = "Arial"
    p.font.size = Pt(heading_size)
    p.font.bold = True
    p.font.color.rgb = heading_color
    p.space_after = Pt(7)

    for item in items:
        p = tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, desc = item
            r1 = p.add_run()
            r1.text = lead
            r1.font.name = "Arial"
            r1.font.bold = True
            r1.font.size = Pt(body_size)
            r1.font.color.rgb = COLOR_WHITE

            r2 = p.add_run()
            r2.text = desc
            r2.font.name = "Arial"
            r2.font.size = Pt(body_size - 0.3)
            r2.font.color.rgb = COLOR_MUTED
        else:
            r = p.add_run()
            r.text = item
            r.font.name = "Arial"
            r.font.size = Pt(body_size)
            r.font.color.rgb = COLOR_WHITE
    return tb


def add_code_box(slide, x, y, w, h, title, code_text, title_color=COLOR_CYAN, font_size=7.6):
    add_card(slide, x, y, w, h, bg=COLOR_CODE_BG, border=COLOR_BORDER, border_pt=1.0)
    tb = slide.shapes.add_textbox(Inches(x + 0.14), Inches(y + 0.10), Inches(w - 0.28), Inches(h - 0.20))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = "Arial"
    p0.font.size = Pt(8.8)
    p0.font.bold = True
    p0.font.color.rgb = title_color
    p0.space_after = Pt(4)

    p1 = tf.add_paragraph()
    p1.text = code_text
    p1.font.name = "DejaVu Sans Mono"
    p1.font.size = Pt(font_size)
    p1.font.color.rgb = COLOR_CODE_TXT


def add_image_fit(slide, img_path, box_x, box_y, box_w, box_h, crop_box=None, border_color=COLOR_BORDER):
    """
    Insere uma imagem preservando rigorosamente a proporção dentro da caixa (box_w, box_h),
    com suporte a recorte (left, top, right, bottom) em pixels e conversão WebP -> PNG em memória.
    """
    with Image.open(img_path) as im:
        if crop_box is not None:
            im = im.crop(crop_box)
        if im.mode not in ("RGB", "RGBA"):
            im = im.convert("RGB")
        iw, ih = im.size
        bio = io.BytesIO()
        im.save(bio, format="PNG")
        bio.seek(0)

    ratio_img = iw / ih
    ratio_box = box_w / box_h
    if ratio_img >= ratio_box:
        draw_w = box_w
        draw_h = box_w / ratio_img
    else:
        draw_h = box_h
        draw_w = box_h * ratio_img

    draw_x = box_x + (box_w - draw_w) / 2.0
    draw_y = box_y + (box_h - draw_h) / 2.0

    # Moldura sutil atrás da imagem
    frame = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(draw_x - 0.03),
        Inches(draw_y - 0.03),
        Inches(draw_w + 0.06),
        Inches(draw_h + 0.06),
    )
    frame.fill.solid()
    frame.fill.fore_color.rgb = COLOR_CODE_BG
    frame.line.color.rgb = border_color
    frame.line.width = Pt(1.0)

    slide.shapes.add_picture(bio, Inches(draw_x), Inches(draw_y), Inches(draw_w), Inches(draw_h))


def build_presentation():
    prs = pptx.Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    blank = prs.slide_layouts[6]

    hero_webp = os.path.join(BASE_DIR, "totem-ui", "src", "assets", "hero.webp")
    s01 = os.path.join(SCREENSHOTS_DIR, "01_totem_inicio.png")
    s02 = os.path.join(SCREENSHOTS_DIR, "02_totem_curvatura.png")
    s07 = os.path.join(SCREENSHOTS_DIR, "07_totem_resultado_xai.png")
    s08 = os.path.join(SCREENSHOTS_DIR, "08_totem_feedback_sucesso.png")
    s09 = os.path.join(SCREENSHOTS_DIR, "09_admin_dashboard.png")
    s10 = os.path.join(SCREENSHOTS_DIR, "10_admin_telemetria.png")
    s11 = os.path.join(SCREENSHOTS_DIR, "11_admin_catalogo.png")
    s13 = os.path.join(SCREENSHOTS_DIR, "13_admin_simulador.png")

    # =========================================================================
    # SLIDE 1: CAPA & CONTEXTO DA ENTREGA (MARCOS VINÍCIUS)
    # =========================================================================
    sl1 = prs.slides.add_slide(blank)
    set_slide_background(sl1)

    if os.path.exists(hero_webp):
        add_image_fit(sl1, hero_webp, 8.65, 0.75, 4.05, 5.95, border_color=COLOR_EMERALD)

    tb1 = sl1.shapes.add_textbox(Inches(0.65), Inches(0.95), Inches(7.7), Inches(3.3))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    tf1.margin_left = tf1.margin_right = tf1.margin_top = tf1.margin_bottom = 0

    p = tf1.paragraphs[0]
    p.text = "INSTITUTO FEDERAL DO MARANHÃO — CAMPUS MONTE CASTELO\nANÁLISE E PROJETO DE SISTEMAS II  •  DOCENTE: PROFª. EVELINE DE JESUS VIANA SÁ"
    p.font.name = "Arial"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = COLOR_CYAN
    p.space_after = Pt(14)

    p = tf1.add_paragraph()
    p.text = "Vila Cachos AI"
    p.font.name = "Arial"
    p.font.size = Pt(40)
    p.font.bold = True
    p.font.color.rgb = COLOR_EMERALD
    p.space_after = Pt(4)

    p = tf1.add_paragraph()
    p.text = "Totem Inteligente de Diagnóstico Capilar & Recomendação Híbrida Explicável"
    p.font.name = "Arial"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    p.space_after = Pt(10)

    p = tf1.add_paragraph()
    p.text = "AVALIAÇÃO 2 — SISTEMA IMPLEMENTADO, MANUAL DE FUNCIONAMENTO, CODIFICAÇÃO DA UML & DOCUMENTO DE EVOLUÇÃO"
    p.font.name = "Arial"
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_AMBER

    add_card(sl1, 0.65, 4.45, 7.7, 2.25, bg=COLOR_CARD_DARK, border=COLOR_BORDER)
    add_bullets_box(
        sl1,
        0.88,
        4.60,
        7.25,
        1.98,
        "DIVISÃO DA APRESENTAÇÃO & CONTEXTO DA ENTREGA",
        COLOR_EMERALD,
        [
            ("• Bloco 1 — Marcos Vinícius (Slides 1–5): ", "Novas funcionalidades pós-Av. 1 (29/10/2026), reconciliações documentais e arquitetura atualizada."),
            ("• Bloco 2 — Jordan (Slides 6–9): ", "Manual do Totem (/, /totem), visão YOLOv8 ONNX + fallback manual, timeout RNF-06 e XAI/Feedback."),
            ("• Bloco 3 — Rafael (Slides 10–14): ", "Painel /admin (4 abas), Codificação da UML (Classes + UC-03/UC-05), qualidade/testes e conclusão."),
        ],
        heading_size=10.5,
        body_size=9.5,
        space_after=6,
    )
    add_footer(sl1, "Baseline Avaliação 1 (4fdb8b6, 09/11/2026) → Entrega Final Avaliação 2 • Equipe: Marcos Vinícius, Jordan e Rafael")
    add_notes(
        sl1,
        "ROTEIRO (Marcos Vinícius):\n"
        "'Boa noite, Professora Eveline e colegas. Na Avaliação 1 apresentamos a modelagem completa do Vila Cachos AI. "
        "Hoje, na Avaliação 2, entregamos o sistema full-stack em produção, o Manual de Funcionamento validado com capturas reais, "
        "a Codificação da UML rastreada linha a linha e o Documento à Parte de Novas Funcionalidades e Alterações. "
        "Eu começo com a evolução e a arquitetura (Slides 1 a 5), o Jordan demonstra a operação do Totem (Slides 6 a 9) e o Rafael fecha com o Painel Admin, a codificação da UML e os testes (Slides 10 a 14).'",
    )

    # =========================================================================
    # SLIDE 2: NOVAS FUNCIONALIDADES PÓS-AVALIAÇÃO 1 (PARTE 1) (MARCOS)
    # =========================================================================
    sl2 = prs.slides.add_slide(blank)
    set_slide_background(sl2)
    add_header(
        sl2,
        "Novas Funcionalidades Pós-Av. 1 (1/2): Painel /admin & Catálogo Real",
        "Evolução do Sistema",
        "Marcos Vinícius",
        "1",
        2,
    )

    # Faixa superior: Linha do Tempo resumida
    add_card(sl2, 0.65, 1.38, 12.03, 0.78, bg=COLOR_GREEN_DARK, border=COLOR_EMERALD)
    tb_tl = sl2.shapes.add_textbox(Inches(0.85), Inches(1.47), Inches(11.6), Inches(0.60))
    tf_tl = tb_tl.text_frame
    tf_tl.word_wrap = True
    tf_tl.margin_left = tf_tl.margin_right = tf_tl.margin_top = tf_tl.margin_bottom = 0
    p = tf_tl.paragraphs[0]
    p.text = "LINHA DO TEMPO DE IMPLEMENTAÇÃO (BASELINE 4fdb8b6 • 09/11/2026 → CONSOLIDAÇÃO b774b23 • 30/11/2026)"
    p.font.name = "Arial"
    p.font.size = Pt(9.5)
    p.font.bold = True
    p.font.color.rgb = COLOR_EMERALD
    p = tf_tl.add_paragraph()
    p.text = "4fdb8b6 YOLO 4 classes  →  c366e6c ONNX Runtime  →  1323f53/c7f3964 Rota /admin isolada  →  ffeae5c Keep-Alive  →  c126515/114275a 27 cosméticos + Dark Luxury  →  f7a7179 Dashboard  →  2c8df49 RNF-06 + 95 E2E"
    p.font.name = "Arial"
    p.font.size = Pt(8.8)
    p.font.color.rgb = COLOR_WHITE

    cols = [
        (
            "1. PAINEL /admin EM 4 ABAS",
            COLOR_EMERALD,
            [
                ("• Dark Luxury Salon Atelier: ", "Tema dedicado (#0b120f / #131d18) em totem-ui/src/routes/admin.tsx (114275a, f7a7179)."),
                ("• Carregamento 0 ms + Lazy: ", "Inicializa com CATALOGO_OFICIAL_27 local e sincroniza /health e /catalogo em paralelo; abas via React.lazy."),
                ("• Aba 1 Visão Geral: ", "4 macro KPIs, funil de 5 estágios, cobertura Walker e 4 produtos carro-chefe."),
                ("• Abas 2, 3 e 4: ", "Telemetria & RNF-12 (Silhouette/WCSS), Catálogo & Fórmulas (Cards/Tabela) e Simulador Clínico XAI."),
            ],
        ),
        (
            "2. CATÁLOGO OFICIAL REAL (27)",
            COLOR_CYAN,
            [
                ("• Acervo Homologado: ", "PROD_01 a PROD_27 em catalog.py e catalogo-oficial.ts, cobrindo 5 eixos de TAXONOMIA_QUEIXAS."),
                ("• 4 Marcas Parceiras: ", "Arvensis (8), Curly Care (8), Deva Curl (7) e Kah-Noa (4), todas No/Low-Poo."),
                ("• Assets .webp Otimizados: ", "25 fotos de produtos + hero.webp mapeadas por getImagemProduto() em product-images.ts."),
                ("• Modal Acessível: ", "ProductDetailModal.tsx (role=\"dialog\", aria-modal) exibe afinidades 0–1.0 e fecha com Esc ou backdrop."),
            ],
        ),
        (
            "3. SEGURANÇA & TIMEOUT RNF-06",
            COLOR_AMBER,
            [
                ("• Segregação Estrita de Rotas: ", "Botão administrativo removido de Inicio.tsx (c7f3964); clientes acessam apenas / e /totem."),
                ("• Code-Splitting Isolado: ", "Verificado por testes automatizados em app-routing.test.tsx (TanStack Router)."),
                ("• Timeout de 15 Minutos: ", "useEffect em TotemFlow.tsx (L65–87, 2c8df49) monitora 6 eventos (mouse, teclado, toque, scroll)."),
                ("• Privacidade no Totem: ", "Expirado o tempo (TEMPO_INATIVIDADE_MS), reiniciar() limpa anamnese e resultado em memória."),
            ],
        ),
    ]

    for idx, (tit, col, items) in enumerate(cols):
        x = 0.65 + idx * 4.08
        add_card(sl2, x, 2.34, 3.87, 4.62, bg=COLOR_CARD_DARK, border=col, border_pt=1.3)
        add_bullets_box(sl2, x + 0.18, 2.50, 3.51, 4.30, tit, col, items, heading_size=10.5, body_size=9.0, space_after=7)

    add_footer(sl2)
    add_notes(
        sl2,
        "ROTEIRO (Marcos Vinícius):\n"
        "'Entre a baseline da Avaliação 1 e a entrega atual, o sistema evoluiu além dos diagramas originais. "
        "Primeiro, criamos o Painel Administrativo completo em /admin com 4 abas e carregamento instantâneo em 0 ms. "
        "Segundo, substituímos os dados sintéticos pelo Catálogo Oficial Real de 27 cosméticos de 4 marcas parceiras, com fotos .webp e modal acessível por tecla Esc. "
        "Terceiro, isolamos a área administrativa removendo qualquer atalho da tela inicial do Totem e implementamos o timeout de segurança RNF-06 de 15 minutos.'",
    )

    # =========================================================================
    # SLIDE 3: NOVAS FUNCIONALIDADES PÓS-AVALIAÇÃO 1 (PARTE 2) (MARCOS)
    # =========================================================================
    sl3 = prs.slides.add_slide(blank)
    set_slide_background(sl3)
    add_header(
        sl3,
        "Novas Funcionalidades Pós-Av. 1 (2/2): Visão ONNX, Keep-Alive & E2E",
        "Evolução do Sistema",
        "Marcos Vinícius",
        "1",
        3,
    )

    cols3 = [
        (
            "4. VISÃO YOLOv8 ONNX (4 CLASSES)",
            COLOR_EMERALD,
            [
                ("• Inferência Leve em Produção: ", "YoloHairClassifier prioriza assets/best.onnx via onnxruntime (CPUExecutionProvider, 1 thread) para caber nos 512 MB do Render."),
                ("• 4 Classes Neurais: ", "0: careca_sem_cabelo, 1: tipo_2_ondulado, 2: tipo_3_cacheado, 3: tipo_4_crespo (rejeita se p_careca >= 0.20 ou p_cabelo_total < 0.50)."),
                ("• Filtro Biológico (8 Critérios): ", "Bloqueia superfícies lisas, pele, cores não biológicas, papéis, grades ortogonais e ruído extremo."),
                ("• Defesa em Profundidade: ", "Magic bytes + limite 10 MB em routers/vision.py; topoPareceCalvo() em api.ts e fallback manual em PassoCurvatura.tsx."),
            ],
        ),
        (
            "5. COMPARTILHAMENTO & KEEP-ALIVE",
            COLOR_CYAN,
            [
                ("• Rotina no Celular (UC-05): ", "Resultado.tsx gera link direto https://api.whatsapp.com/send?text=... com Persona, Top 3 e justificativas XAI."),
                ("• QR Code no Totem: ", "Botão 'Exibir QR Code' permite capturar a prescrição sem digitar telefone em equipamento compartilhado."),
                ("• Anti-Hibernação (4 Camadas): ", "1) Interceptador SSR /api/keep-alive (server.ts); 2) Ping na abertura + a cada 60s (__root.tsx);"),
                ("• Automação Externa: ", "3) GitHub Actions (*/10 * * * * em keep_alive_render.yml); 4) Daemon CLI (scripts/keep_alive_render.py)."),
            ],
        ),
        (
            "6. SUÍTE E2E OPAQUE-BOX (95 TESTES)",
            COLOR_AMBER,
            [
                ("• Orquestração tests/e2e/run_e2e.py: ", "95 cenários independentes em 4 tiers com proteção SHA-256 CsvBackupGuard."),
                ("• Tier 1 (40 testes): ", "Comportamentos positivos F1–F8 (/health, 27 itens em /catalogo, K-Means, visão e feedback)."),
                ("• Tier 2 (41 testes): ", "Fronteiras, entradas inválidas (400/405/413/415/422), rejeição de pele/banner/grade e segurança."),
                ("• Tiers 3 & 4 (8 + 6 testes): ", "Recalibração bayesiana cruzada pós-feedback e fluxos ponta a ponta em navegador headless (CDP)."),
            ],
        ),
    ]

    for idx, (tit, col, items) in enumerate(cols3):
        x = 0.65 + idx * 4.08
        add_card(sl3, x, 1.45, 3.87, 5.50, bg=COLOR_CARD_DARK, border=col, border_pt=1.3)
        add_bullets_box(sl3, x + 0.18, 1.62, 3.51, 5.18, tit, col, items, heading_size=10.5, body_size=9.1, space_after=8)

    add_footer(sl3)
    add_notes(
        sl3,
        "ROTEIRO (Marcos Vinícius):\n"
        "'Continuando as novidades: em Visão Computacional, migramos a inferência de produção para ONNX Runtime com 4 classes — incluindo detecção explícita de ausência de cabelo — "
        "combinada a um filtro biológico de 8 critérios e defesa no frontend. No resultado, adicionamos compartilhamento via WhatsApp e QR Code, além de uma estratégia Keep-Alive em 4 camadas para evitar hibernação no Render. "
        "Por fim, estruturamos uma suíte E2E de 95 cenários em 4 tiers protegida por verificação SHA-256 do CSV histórico.'",
    )

    # =========================================================================
    # SLIDE 4: ALTERAÇÕES E RECONCILIAÇÕES NA DOCUMENTAÇÃO (MARCOS)
    # =========================================================================
    sl4 = prs.slides.add_slide(blank)
    set_slide_background(sl4)
    add_header(
        sl4,
        "Alterações & Reconciliações Documentais (Documento à Parte)",
        "Rastreabilidade Av. 1 → Av. 2",
        "Marcos Vinícius",
        "1",
        4,
    )

    # Tabela comparativa UC-01..UC-07
    add_card(sl4, 0.65, 1.40, 12.03, 3.30, bg=COLOR_CARD_DARK, border=COLOR_BORDER)
    tb_cap = sl4.shapes.add_textbox(Inches(0.85), Inches(1.48), Inches(11.6), Inches(0.28))
    tf_cap = tb_cap.text_frame
    tf_cap.margin_left = tf_cap.margin_top = 0
    p_cap = tf_cap.paragraphs[0]
    p_cap.text = "1. PADRONIZAÇÃO CANÔNICA DOS CASOS DE USO (RECONCILIAÇÃO ENTRE ARTEFATOS DA AVALIAÇÃO 1)"
    p_cap.font.name = "Arial"
    p_cap.font.size = Pt(10)
    p_cap.font.bold = True
    p_cap.font.color.rgb = COLOR_CYAN

    rows_uc = [
        ("Funcionalidade", "docs/modelagem_uml.md", "Slides Canva Av. 1", "Padrão Canônico Av. 2 (diagramas/*.mermaid)"),
        ("Acolhimento inicial", "Implícito em UC-01", "UC-01: Iniciar Atendimento", "UC-01: Acolhimento no Totem (Inicio.tsx)"),
        ("Anamnese + Foto/Fallback", "UC-01: Realizar Anamnese", "UC-02 (Foto) + UC-03 (Form)", "UC-02: Anamnese + YOLOv8 + Fallback Manual"),
        ("Motor Híbrido (K-Means)", "UC-02: Gerar Diagnóstico", "UC-04: Gerar Recomendação", "UC-03: Gerar recomendação híbrida (/recommend)"),
        ("Exibição Top 3 + XAI", "UC-03: Visualizar Top 3", "UC-05: Visualizar Rotina/QR", "UC-04: Visualizar diagnóstico (Resultado.tsx)"),
        ("Avaliação + WhatsApp/QR", "UC-04 + UC-05 (Bayes)", "UC-06: Avaliar Recomendação", "UC-05: Feedback (/feedback) + Compartilhamento"),
        ("Catálogo / Saúde / Timeout", "UC-07, UC-06 e Exceção FE-01", "UC-07, Implícito e RNF-03", "UC-06 (Catálogo), UC-07 (Saúde) e RNF-06 (15 min)"),
    ]
    tbl_shape = sl4.shapes.add_table(len(rows_uc), 4, Inches(0.82), Inches(1.80), Inches(11.68), Inches(2.75))
    tbl = tbl_shape.table
    col_widths = [Inches(2.35), Inches(2.65), Inches(2.70), Inches(3.98)]
    for i, cw in enumerate(col_widths):
        tbl.columns[i].width = cw

    for r_idx, row in enumerate(rows_uc):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = COLOR_GREEN_DARK
            elif r_idx % 2 == 1:
                cell.fill.fore_color.rgb = COLOR_CODE_BG
            else:
                cell.fill.fore_color.rgb = COLOR_CARD_DARK
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.03)
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Arial"
            p.font.size = Pt(8.3 if r_idx > 0 else 8.8)
            p.font.bold = (r_idx == 0 or c_idx == 3)
            p.font.color.rgb = COLOR_EMERALD if (r_idx > 0 and c_idx == 3) else COLOR_WHITE

    # Cards inferiores: Expansão de Escopo e Reconciliação de Requisitos
    add_card(sl4, 0.65, 4.86, 5.90, 2.12, bg=COLOR_CARD_DARK, border=COLOR_EMERALD)
    add_bullets_box(
        sl4,
        0.85,
        4.98,
        5.50,
        1.90,
        "2. EXPANSÃO FORMAL DO ESCOPO E DOS ATORES",
        COLOR_EMERALD,
        [
            ("• Visão Computacional Incorporada: ", "No escopo inicial (contexto_atores_casos_uso.md), imagens estavam fora; evoluiu para YOLOv8 ONNX 4 classes no UC-02."),
            ("• Ator Gestor Técnico Ampliado: ", "De leitura passiva em /health para operação completa de /admin em 4 abas (UC-06, UC-07 e Simulador XAI)."),
            ("• Atualização de SOFTWARE_ARCHITECTURE.md: ", "Inclusão do 5º Bounded Context (totem-ui), pipeline de 6 estágios e saneamento da árvore do repositório."),
        ],
        heading_size=10,
        body_size=8.8,
        space_after=4,
    )

    add_card(sl4, 6.78, 4.86, 5.90, 2.12, bg=COLOR_CARD_DARK, border=COLOR_AMBER)
    add_bullets_box(
        sl4,
        6.98,
        4.98,
        5.50,
        1.90,
        "3. EXPANSÃO & PADRONIZAÇÃO DE RF-01..22 E RNF-01..12",
        COLOR_AMBER,
        [
            ("• Detalhamento Funcional (RF-01..RF-22): ", "Inclui integridade referencial no feedback (RF-14), re-predição de cluster (RF-15), CSV (RF-16) e reinício de sessão (RF-19)."),
            ("• Reconciliação de Identificadores RNF: ", "Timeout 15 min unificado como RNF-06 (antes RNF-03 nos slides); Rate Limiting padronizado como RNF-03 (antes RNF-04/02)."),
            ("• Métricas Formais: ", "RNF-01 (<1,5s/2s), RNF-08 (/health), RNF-11 (catálogo isolado) e RNF-12 (Silhouette > 0.40)."),
        ],
        heading_size=10,
        body_size=8.8,
        space_after=4,
    )

    add_footer(sl4)
    add_notes(
        sl4,
        "ROTEIRO (Marcos Vinícius):\n"
        "'Como exigido no documento à parte da Avaliação 2, registramos com transparência todas as reconciliações feitas na documentação. "
        "Na Avaliação 1 havia divergência de numeração entre o PDF de requisitos e os diagramas draw.io — por exemplo, o motor híbrido era UC-02 em um arquivo e UC-04 em outro. "
        "Padronizamos tudo de UC-01 a UC-07 conforme o padrão do draw.io/Mermaid, formalizamos a entrada da Visão YOLOv8 e das 4 abas do Gestor, e unificamos RNF-03 (Rate Limit) e RNF-06 (Timeout 15 min).'",
    )

    # =========================================================================
    # SLIDE 5: ARQUITETURA ATUALIZADA DO SISTEMA (MARCOS)
    # =========================================================================
    sl5 = prs.slides.add_slide(blank)
    set_slide_background(sl5)
    add_header(
        sl5,
        "Arquitetura Atualizada Full-Stack (Clean Architecture, BCE & DIP)",
        "Arquitetura do Sistema",
        "Marcos Vinícius",
        "1",
        5,
    )

    # Diagrama em 4 camadas horizontais limpas
    layers = [
        (
            "BOUNDARY  •  VERCEL (totem-ui / React 19 + TanStack Start)",
            COLOR_CYAN,
            1.40,
            1.28,
            [
                "• Rotas Públicas (/ e /totem): TotemFlow.tsx (máquina de estados + RNF-06 15 min) → PassoCurvatura.tsx → Anamnese.tsx → Resultado.tsx + ProdutoCard.tsx",
                "• Rota Restrita (/admin): 4 abas lazy-loaded + CATALOGO_OFICIAL_27 local (0 ms) + cliente HTTP resiliente (api.ts com timeout 3,5 s e topoPareceCalvo)",
                "• Keep-Alive SSR: src/server.ts (/api/keep-alive) + __root.tsx (ping 60s) + GitHub Actions (*/10 * * * *) + scripts/keep_alive_render.py",
            ],
        ),
        (
            "CONTROLLER  •  RENDER (FastAPI Gateway: api.py, dependencies.py & routers/)",
            COLOR_EMERALD,
            2.82,
            1.25,
            [
                "• Segurança & Middleware (api.py): SecurityHeadersMiddleware (OWASP), CORSMiddleware, SlowAPI (10/min recommend/feedback; 20/min visão) e global_exception_handler",
                "• Injeção Thread-Safe (dependencies.py): ensure_motor_and_repo, get_motor (HTTP 503 se is_fitted=False), get_repository e get_client_ip (X-Forwarded-For)",
                "• Roteadores & Contratos Pydantic: health.py (/health), catalog.py (/catalogo), recommendation.py (/recommend, /feedback), vision.py (/diagnostico/imagem)",
            ],
        ),
        (
            "ENTITY / DOMAIN  •  MOTORES DE IA & CATÁLOGO (5 Bounded Contexts)",
            COLOR_AMBER,
            4.21,
            1.42,
            [
                "• VilaCachosRecommender (recommender_engine.py): KMeans(K=4) + StandardScaler (R⁸) e Pipeline de 6 Estágios: Source → Hydrator → Filter → Scorer → Selector → SideEffect",
                "• Ponderação Adaptativa & Laplace (C=5.0): α = min(0.60, n_cluster / 100); Score Híbrido = (1-α)·Conteúdo + α·Bayes + justificativa XAI semântica",
                "• YoloHairClassifier (vision_engine.py): ONNX Runtime (assets/best.onnx, 4 classes), filtro biológico de 8 critérios, fallback PyTorch/OpenCV + catalog.py (27 itens)",
            ],
        ),
        (
            "PERSISTENCE (DIP)  •  REPOSITÓRIO DESACOPLADO (repositories/feedback_repository.py)",
            COLOR_MUTED,
            5.77,
            1.15,
            [
                "• Inversão de Dependência: Controladores dependem da interface abstrata FeedbackRepository (ABC) — pronta para migração SQL sem tocar no domínio",
                "• CsvFeedbackRepository: Persistência em data/dataset_historico_vila_cachos.csv protegida por threading.RLock e sanitizar_campo_csv (OWASP A03 CSV Injection)",
            ],
        ),
    ]

    for title_l, col_l, y_l, h_l, bullets_l in layers:
        add_card(sl5, 0.65, y_l, 12.03, h_l, bg=COLOR_CARD_DARK, border=col_l, border_pt=1.3)
        add_bullets_box(sl5, 0.85, y_l + 0.08, 11.65, h_l - 0.14, title_l, col_l, bullets_l, heading_size=10, body_size=8.6, space_after=3)

    add_footer(sl5)
    add_notes(
        sl5,
        "ROTEIRO (Marcos Vinícius):\n"
        "'Este diagrama resume SOFTWARE_ARCHITECTURE.md após a atualização da Avaliação 2. "
        "Na camada Boundary na Vercel temos a fronteira React/TanStack separando / e /totem do painel /admin e do endpoint SSR /api/keep-alive. "
        "No Controller em FastAPI no Render ficam os middlewares OWASP, o SlowAPI e os 4 roteadores modulares validados por Pydantic. "
        "No núcleo de Domínio rodam o motor híbrido em 6 estágios (K-Means + Bayes + XAI) e a visão YOLOv8 ONNX. "
        "Na base, a persistência segue Inversão de Dependência via FeedbackRepository ABC. Agora passo a palavra ao Jordan para demonstrar o fluxo do Totem.'",
    )

    # =========================================================================
    # SLIDE 6: MANUAL DO TOTEM — ACOLHIMENTO & ARQUITETURA DE TELA (JORDAN)
    # =========================================================================
    sl6 = prs.slides.add_slide(blank)
    set_slide_background(sl6)
    add_header(
        sl6,
        "Manual do Sistema — Fluxo do Totem (/, /totem): Acolhimento & Resiliência",
        "Manual de Funcionamento",
        "Jordan",
        "2",
        6,
    )

    if os.path.exists(s01):
        add_image_fit(sl6, s01, 0.65, 1.45, 7.15, 5.45, border_color=COLOR_EMERALD)

    add_card(sl6, 8.00, 1.45, 4.68, 5.45, bg=COLOR_CARD_DARK, border=COLOR_BORDER)
    add_bullets_box(
        sl6,
        8.20,
        1.62,
        4.28,
        5.12,
        "TELA INICIAL (Inicio.tsx) & CONTROLE DE FLUXO",
        COLOR_EMERALD,
        [
            ("• Rotas do Totem: ", "Acessível em / e /totem, com máquina de estados em TotemFlow.tsx (inicio → anamnese → processando → resultado)."),
            ("• Identidade Slow Beauty: ", "Exibe os selos 100% Personalizado, IA Híbrida Especialista e Explicabilidade Tricológica; início pelo botão 'Iniciar Diagnóstico Capilar'."),
            ("• Isolamento Público: ", "Sem link ou botão para /admin na tela inicial, impedindo acesso indevido de clientes no salão."),
            ("• Pré-Aquecimento Transparente: ", "__root.tsx dispara ping GET / imediato + a cada 60s para mitigar cold start no Render."),
            ("• Modo Resiliente Offline: ", "api.ts usa timeout de 3,5 s (fetchWithTimeout); em falha de rede no /recommend, TotemFlow aciona recomendacaoDemo() sem travar o atendimento."),
        ],
        heading_size=10.5,
        body_size=9.2,
        space_after=8,
    )

    add_footer(sl6, "Screenshot real: 01_totem_inicio.png (1440×900 em Chrome headless, 0 erros de console)")
    add_notes(
        sl6,
        "ROTEIRO (Jordan):\n"
        "'Obrigado, Marcos. Agora entramos no Manual de Funcionamento pelo fluxo do cliente no Totem (/ e /totem). "
        "Esta é a captura real da tela de acolhimento (Inicio.tsx), pensada para uso tátil em menos de 1 minuto. "
        "Por segurança, removemos qualquer botão administrativo dessa tela. Enquanto a cliente lê a capa, o __root.tsx já pré-aquece a API no Render, "
        "e se houver queda de internet, o cliente HTTP em api.ts ativa o fallback demonstrativo após 3,5 segundos.'",
    )

    # =========================================================================
    # SLIDE 7: MANUAL DO TOTEM — PASSO 1: VISÃO YOLOv8 & FALLBACK (JORDAN)
    # =========================================================================
    sl7 = prs.slides.add_slide(blank)
    set_slide_background(sl7)
    add_header(
        sl7,
        "Manual do Totem — Passo 1: Visão YOLOv8 ONNX, Anti-Outlier & Fallback",
        "Manual de Funcionamento",
        "Jordan",
        "2",
        7,
    )

    if os.path.exists(s02):
        add_image_fit(sl7, s02, 0.65, 1.45, 7.15, 5.45, border_color=COLOR_CYAN)

    add_card(sl7, 8.00, 1.45, 4.68, 5.45, bg=COLOR_CARD_DARK, border=COLOR_BORDER)
    add_bullets_box(
        sl7,
        8.20,
        1.62,
        4.28,
        5.12,
        "DIAGNÓSTICO VISUAL + HUMAN-IN-THE-LOOP",
        COLOR_CYAN,
        [
            ("• Captura na Mecha (PassoCurvatura.tsx): ", "Botão 'Tirar ou enviar foto' envia JPEG/PNG/WebP (até 10 MB) para POST /diagnostico/imagem."),
            ("• Inferência YOLOv8 ONNX (4 Classes): ", "assets/best.onnx classifica Ondulado (2), Cacheado (3), Crespo (4) ou careca_sem_cabelo (0), retornando confiança %, frizz, porosidade e tempo (ms)."),
            ("• Rejeição Anti-Outlier (8 Critérios): ", "vision_engine.py bloqueia superfícies lisas, pele/calvície (p_careca >= 0.20), cores não biológicas, papéis e grades ortogonais; api.ts reforça com topoPareceCalvo()."),
            ("• Aviso Amigável sem Travamento: ", "Se cabelo_detectado=false ou rede offline, exibe alerta orientando outra foto."),
            ("• Fallback Manual Obrigatório: ", "Os 3 cartões (Ondulado 2, Cacheado 3, Crespo 4) permanecem sempre desbloqueados para seleção ou ajuste humano."),
        ],
        heading_size=10.5,
        body_size=9.0,
        space_after=7,
    )

    add_footer(sl7, "Screenshot real: 02_totem_curvatura.png • Rota POST /diagnostico/imagem (SlowAPI 20/min + Magic Bytes)")
    add_notes(
        sl7,
        "ROTEIRO (Jordan):\n"
        "'No Passo 1 de 4 (PassoCurvatura.tsx), aplicamos o conceito Human-in-the-Loop. A cliente pode enviar uma foto da mecha para o endpoint POST /diagnostico/imagem, "
        "que roda o modelo YOLOv8 em ONNX Runtime com 4 classes. Se a foto for de uma parede, documento ou couro cabeludo sem cabelo, tanto o filtro biológico do backend quanto a função topoPareceCalvo no frontend rejeitam o outlier. "
        "Mesmo em caso de rejeição ou queda de rede, os três cartões manuais de curvatura continuam liberados.'",
    )

    # =========================================================================
    # SLIDE 8: MANUAL DO TOTEM — PASSOS 2–4, PROCESSANDO & TIMEOUT RNF-06 (JORDAN)
    # =========================================================================
    sl8 = prs.slides.add_slide(blank)
    set_slide_background(sl8)
    add_header(
        sl8,
        "Manual do Totem — Passos 2–4, Vetor 8D, Manutenção & Timeout RNF-06",
        "Manual de Funcionamento",
        "Jordan",
        "2",
        8,
    )

    cards8 = [
        (
            "PASSO 2 • POROSIDADE (Anamnese.tsx)",
            COLOR_EMERALD,
            1.42,
            2.58,
            [
                ("• Pergunta: ", "'Como seus fios absorvem água?' (seleção única obrigatória)."),
                ("• Opções: ", "Baixa (1 — cutículas seladas), Média (2 — equilibrada), Alta (3 — fios ásperos/ressecam rápido)."),
                ("• Uso no Modelo: ", "Compõe a 2ª dimensão do vetor tricológico e ativa alta_porosidade_quimica quando combinada a dano químico."),
            ],
        ),
        (
            "PASSO 3 • HISTÓRICO QUÍMICO",
            COLOR_CYAN,
            1.42,
            2.58,
            [
                ("• Pergunta: ", "'Qual o histórico químico dos fios?' (seleção única)."),
                ("• Opções: ", "100% Natural (0), Transição Capilar (1 → transicao_capilar=1), Danificado (2 → dano_quimico=1)."),
                ("• Variável Composta: ", "Em TotemFlow.tsx, quimica===2 && porosidade===3 define automaticamente alta_porosidade_quimica = 1."),
            ],
        ),
        (
            "PASSO 4 • QUEIXAS & MANUTENÇÃO",
            COLOR_AMBER,
            4.20,
            2.75,
            [
                ("• Múltipla Escolha Opcional: ", "Frizz/definição, Ressecamento/pontas secas, Couro sensível/oleoso e Quebra ('Ver minha prescrição' sempre ativo)."),
                ("• Regra de Manutenção Preventiva: ", "Quando nenhuma queixa de TAXONOMIA_QUEIXAS é marcada, _calcular_score_conteudo (L164–166) aplica score_terapeutico = 0.5 e gera o motivo 'Uso geral de manutenção'."),
                ("• Processando.tsx (3.800 ms): ", "Monta o vetor de 8 dimensões, envia POST /recommend?top_k=3 e pré-carrega o chunk de Resultado."),
            ],
        ),
        (
            "SEGURANÇA • TIMEOUT RNF-06 (15 MINUTOS)",
            COLOR_EMERALD,
            4.20,
            2.75,
            [
                ("• Implementação em TotemFlow.tsx (L65–87): ", "Ativo sempre que etapa !== 'inicio' em equipamento compartilhado no salão."),
                ("• Monitoramento Contínuo: ", "useEffect observa 6 eventos de interação: mousedown, mousemove, keydown, scroll, touchstart e click."),
                ("• Expiração Automática (15 × 60 × 1000 ms): ", "Chama reiniciar(), descarta formulário, perfil e resultado em memória e retorna à tela inicial (Exceção E1 de UC-02)."),
            ],
        ),
    ]

    coords = [(0.65, 1.42, 5.90, 2.58), (6.78, 1.42, 5.90, 2.58), (0.65, 4.20, 5.90, 2.75), (6.78, 4.20, 5.90, 2.75)]
    for (tit, col, _, _, items), (cx, cy, cw, ch) in zip(cards8, coords):
        add_card(sl8, cx, cy, cw, ch, bg=COLOR_CARD_DARK, border=col, border_pt=1.3)
        add_bullets_box(sl8, cx + 0.18, cy + 0.14, cw - 0.36, ch - 0.24, tit, col, items, heading_size=10.2, body_size=9.0, space_after=6)

    add_footer(sl8)
    add_notes(
        sl8,
        "ROTEIRO (Jordan):\n"
        "'Nos passos 2, 3 e 4 coletamos Porosidade, Histórico Químico e Queixas. Um detalhe importante validado no código é a Regra de Manutenção Preventiva: "
        "o Passo 4 é opcional; se a cliente não marcar nenhuma queixa, o motor atribui score terapêutico neutro 0.5 com justificativa de uso geral de manutenção. "
        "Além disso, se uma cliente abandonar o totem no meio do processo, o requisito RNF-06 em TotemFlow.tsx monitora 6 eventos e reinicia toda a sessão após 15 minutos de inatividade.'",
    )

    # =========================================================================
    # SLIDE 9: MANUAL DO TOTEM — RESULTADO XAI, WHATSAPP/QR & FEEDBACK (JORDAN)
    # =========================================================================
    sl9 = prs.slides.add_slide(blank)
    set_slide_background(sl9)
    add_header(
        sl9,
        "Manual do Totem — Resultado XAI, WhatsApp/QR Code & Feedback (UC-05)",
        "Manual de Funcionamento",
        "Jordan",
        "2",
        9,
    )

    if os.path.exists(s07):
        add_image_fit(sl9, s07, 0.65, 1.42, 5.20, 5.50, border_color=COLOR_EMERALD)

    # Recorte focado na parte inferior de 08_totem_feedback_sucesso.png (cards + feedback 5★ + barra WhatsApp/QR)
    if os.path.exists(s08):
        add_image_fit(
            sl9,
            s08,
            6.10,
            1.42,
            6.58,
            3.70,
            crop_box=(0, 560, 1440, 1487),
            border_color=COLOR_CYAN,
        )

    add_card(sl9, 6.10, 5.26, 6.58, 1.66, bg=COLOR_CARD_DARK, border=COLOR_BORDER)
    add_bullets_box(
        sl9,
        6.28,
        5.35,
        6.22,
        1.50,
        "TRANSPARÊNCIA XAI, FIDELIZAÇÃO E APRENDIZADO CONTÍNUO",
        COLOR_EMERALD,
        [
            ("• Persona & Top 3 (Resultado.tsx): ", "Exibe o cluster K-Means, barra XAI (Matriz Especialista vs. Média Bayesiana C=5.0) e o motivo clínico de cada produto."),
            ("• Levar no Celular (UC-05): ", "'Exibir QR Code' ou 'Enviar no WhatsApp' exportam o cronograma sem coletar telefone no totem."),
            ("• Feedback 1–5★ (ProdutoCard.tsx): ", "POST /feedback grava no CSV e recalibra o cluster em tempo real ('Avaliação 5★ registrada... Pesos recalibrados!')."),
        ],
        heading_size=9.8,
        body_size=8.6,
        space_after=4,
    )

    add_footer(sl9, "Screenshots reais: 07_totem_resultado_xai.png & 08_totem_feedback_sucesso.png")
    add_notes(
        sl9,
        "ROTEIRO (Jordan):\n"
        "'Na tela final (07_totem_resultado_xai.png), o Totem apresenta a Persona do K-Means, a barra de transparência algorítmica separando regras especialistas e histórico do salão, e os 3 cosméticos com o bloco POR QUE PARA VOCÊ. "
        "Na captura da direita (08_totem_feedback_sucesso.png), vemos duas ações finais: a cliente pode levar sua rotina via QR Code ou WhatsApp e avaliar com 1 a 5 estrelas. "
        "Essa nota dispara o POST /feedback e recalibra os pesos do cluster imediatamente. Passo agora para o Rafael apresentar o Painel Administrativo e a Codificação da UML.'",
    )

    # =========================================================================
    # SLIDE 10: MANUAL ADMIN — VISÃO GERAL & TELEMETRIA RNF-12 (RAFAEL)
    # =========================================================================
    sl10 = prs.slides.add_slide(blank)
    set_slide_background(sl10)
    add_header(
        sl10,
        "Manual Admin (/admin) — Abas 1 e 2: Dashboard Executivo & Telemetria",
        "Painel do Gestor Técnico",
        "Rafael",
        "3",
        10,
    )

    # Recorte superior do Dashboard (1440 x 1060): header, 4 abas, banner, 4 KPIs e funil 5 estágios
    if os.path.exists(s09):
        add_image_fit(
            sl10,
            s09,
            0.65,
            1.42,
            5.90,
            4.10,
            crop_box=(0, 0, 1440, 1060),
            border_color=COLOR_EMERALD,
        )

    if os.path.exists(s10):
        add_image_fit(sl10, s10, 6.78, 1.42, 5.90, 4.10, border_color=COLOR_CYAN)

    add_card(sl10, 0.65, 5.64, 5.90, 1.32, bg=COLOR_CARD_DARK, border=COLOR_EMERALD)
    add_bullets_box(
        sl10,
        0.82,
        5.72,
        5.56,
        1.16,
        "ABA 1: VISÃO GERAL (DashboardGeralTab.tsx)",
        COLOR_EMERALD,
        [
            ("• Acesso Direto /admin: ", "AdminHeader exibe estado ('Operacional' vs. 'Modo Resiliente') e botão Sincronizar."),
            ("• KPIs & Funil 5 Estágios: ", "1.084 atendimentos, 27 cosméticos, Silhouette, Média Bayesiana, cobertura 2/3/4 e 4 marcas."),
        ],
        heading_size=9.5,
        body_size=8.4,
        space_after=4,
    )

    add_card(sl10, 6.78, 5.64, 5.90, 1.32, bg=COLOR_CARD_DARK, border=COLOR_CYAN)
    add_bullets_box(
        sl10,
        6.95,
        5.72,
        5.56,
        1.16,
        "ABA 2: TELEMETRIA & RNF-12 (TelemetriaTab.tsx)",
        COLOR_CYAN,
        [
            ("• Auditoria K-Means (GET /health): ", "Exibe Silhouette Score e Inércia WCSS (avaliar_qualidade_clusters()) para K=4."),
            ("• 4 Personas & Infra Render: ", "Detalha Personas 0–3, amortecedor Laplace C=5.0 e limites de 512 MB RAM / 50 sockets."),
        ],
        heading_size=9.5,
        body_size=8.4,
        space_after=4,
    )

    add_footer(sl10, "Screenshots reais: 09_admin_dashboard.png (visão superior) & 10_admin_telemetria.png")
    add_notes(
        sl10,
        "ROTEIRO (Rafael):\n"
        "'Obrigado, Jordan. No Painel Administrativo (/admin), o gestor técnico tem quatro abas isoladas do totem. "
        "Na Aba 1 (Visão Geral), vê-se o banner executivo, os 4 macro KPIs clicáveis (1.084 clientes, 27 cosméticos, Silhouette e Média Bayesiana) e o funil de 5 estágios. "
        "Na Aba 2 (Telemetria & RNF-12), auditamos em tempo real a saída de GET /health, as métricas formais Silhouette e Inércia WCSS calculadas em recommender_engine.py, e as 4 Personas clínicas do K-Means.'",
    )

    # =========================================================================
    # SLIDE 11: MANUAL ADMIN — CATÁLOGO 27 FÓRMULAS & SIMULADOR XAI (RAFAEL)
    # =========================================================================
    sl11 = prs.slides.add_slide(blank)
    set_slide_background(sl11)
    add_header(
        sl11,
        "Manual Admin (/admin) — Abas 3 e 4: Catálogo (27) & Simulador XAI",
        "Painel do Gestor Técnico",
        "Rafael",
        "3",
        11,
    )

    # Recorte superior do Catálogo (1440 x 980): stats, busca, filtros e primeira fileira de cards
    if os.path.exists(s11):
        add_image_fit(
            sl11,
            s11,
            0.65,
            1.42,
            5.90,
            4.10,
            crop_box=(0, 0, 1440, 980),
            border_color=COLOR_EMERALD,
        )

    if os.path.exists(s13):
        add_image_fit(sl11, s13, 6.78, 1.42, 5.90, 4.10, border_color=COLOR_AMBER)

    add_card(sl11, 0.65, 5.64, 5.90, 1.32, bg=COLOR_CARD_DARK, border=COLOR_EMERALD)
    add_bullets_box(
        sl11,
        0.82,
        5.72,
        5.56,
        1.16,
        "ABA 3: CATÁLOGO & FÓRMULAS (CatalogoTab.tsx + Modal)",
        COLOR_EMERALD,
        [
            ("• 27 Fórmulas Oficiais: ", "Alterna Cards/Tabela com busca textual e filtros combináveis por Curvatura (2/3/4) e Marca (4)."),
            ("• ProductDetailModal: ", "Exibe curvaturas, peso no fio, matriz terapêutica (0–1.0) e fecha via Esc ou clique no backdrop."),
        ],
        heading_size=9.5,
        body_size=8.4,
        space_after=4,
    )

    add_card(sl11, 6.78, 5.64, 5.90, 1.32, bg=COLOR_CARD_DARK, border=COLOR_AMBER)
    add_bullets_box(
        sl11,
        6.95,
        5.72,
        5.56,
        1.16,
        "ABA 4: SIMULADOR CLÍNICO XAI (SimuladorTab.tsx)",
        COLOR_AMBER,
        [
            ("• Auditoria Direta (POST /recommend?top_k=3): ", "Configura curvatura, porosidade, química e queixas sem percorrer o totem."),
            ("• Inspeção Híbrida Real: ", "Mostra Cluster #id, divisão real Matriz vs. Salão (α adaptativo) e Top 3 com Score (3 casas)."),
        ],
        heading_size=9.5,
        body_size=8.4,
        space_after=4,
    )

    add_footer(sl11, "Screenshots reais: 11_admin_catalogo.png (visão superior) & 13_admin_simulador.png")
    add_notes(
        sl11,
        "ROTEIRO (Rafael):\n"
        "'Na Aba 3 (Catálogo & Fórmulas), o gestor filtra os 27 produtos oficiais por marca ou curvatura em visão Cards ou Tabela e abre o modal técnico acessível via tecla Esc. "
        "Na Aba 4 (Simulador Clínico XAI), é possível testar qualquer perfil capilar diretamente contra POST /recommend?top_k=3, auditando o Cluster atribuído, "
        "o peso real entre conhecimento especialista e feedback do salão e a pontuação detalhada até a terceira casa decimal.'",
    )

    # =========================================================================
    # SLIDE 12: CODIFICAÇÃO DA UML (1/2): DIAGRAMA DE CLASSES -> CÓDIGO (RAFAEL)
    # =========================================================================
    sl12 = prs.slides.add_slide(blank)
    set_slide_background(sl12)
    add_header(
        sl12,
        "Codificação da UML (1/2): Diagrama de Classes → Código em Produção",
        "Rastreabilidade UML → Código",
        "Rafael",
        "3",
        12,
    )

    code_pydantic = (
        "class ClienteProfile(BaseModel):\n"
        "  curvatura: Literal[2, 3, 4]\n"
        "  porosidade: Literal[1, 2, 3]\n"
        "  dano_quimico: Literal[0, 1]\n"
        "  # + 5 queixas binárias (0|1)\n"
        "  def to_dict(self) -> Dict[str, Any]:\n"
        "    return self.model_dump()\n\n"
        "class FeedbackInput(BaseModel):\n"
        "  perfil_cliente: ClienteProfile\n"
        "  nome_produto: str = Field(..., max_length=200)\n"
        "  nota_satisfacao: int = Field(..., ge=1, le=5)\n\n"
        "class RecomendacaoResponse(BaseModel):\n"
        "  cluster_id: int; descricao_persona: str\n"
        "  peso_conhecimento_vs_feedback: Dict[str, float]\n"
        "  recomendacoes: List[RecomendacaoItem]"
    )

    code_engine = (
        "class VilaCachosRecommender:\n"
        "  def __init__(self, n_clusters: int = 4,\n"
        "               random_state: int = 42):\n"
        "    self.scaler = StandardScaler()\n"
        "    self.kmeans = KMeans(\n"
        "      n_clusters=n_clusters, n_init=10)\n"
        "    self.feature_cols = [\n"
        "      'curvatura', 'porosidade', 'dano_quimico',\n"
        "      'ressecamento_opacidade',\n"
        "      'alta_porosidade_quimica',\n"
        "      'frizz_falta_definicao',\n"
        "      'transicao_capilar', 'couro_sensivel_oleoso']\n"
        "    self.confianca_bayesiana_C: float = 5.0\n"
        "    self._lock = threading.RLock()"
    )

    code_repo = (
        "class FeedbackRepository(ABC):\n"
        "  @abstractmethod\n"
        "  def obter_historico(self) -> pd.DataFrame: ...\n"
        "  @abstractmethod\n"
        "  def salvar_feedback(self, perfil_cliente,\n"
        "    nome_produto: str, nota_satisfacao: int,\n"
        "    cluster_id: int) -> None: ...\n\n"
        "class CsvFeedbackRepository(FeedbackRepository):\n"
        "  def __init__(self, csv_path=None):\n"
        "    # data/dataset_historico_vila_cachos.csv\n"
        "    self._lock = threading.RLock()\n"
        "    self._carregar_ou_inicializar()\n"
        "  # sanitizar_campo_csv() previne CSV Injection"
    )

    add_code_box(sl12, 0.65, 1.42, 3.88, 4.35, "1. <<Pydantic Schema>> schemas/recommendation.py (L10–95)", code_pydantic, COLOR_CYAN, 7.9)
    add_code_box(sl12, 4.72, 1.42, 3.88, 4.35, "2. <<Service Engine>> recommender_engine.py (L24–49)", code_engine, COLOR_EMERALD, 7.9)
    add_code_box(sl12, 8.80, 1.42, 3.88, 4.35, "3. <<Interface DIP>> repositories/feedback_repository.py", code_repo, COLOR_AMBER, 7.9)

    # Rodapé de rastreabilidade
    add_card(sl12, 0.65, 5.92, 12.03, 1.04, bg=COLOR_CARD_DARK, border=COLOR_EMERALD)
    add_bullets_box(
        sl12,
        0.85,
        6.00,
        11.63,
        0.88,
        "CORRESPONDÊNCIA DIRETA COM docs/modelagem_dados_classes.md (ADR-001 CLEAN ARCHITECTURE)",
        COLOR_EMERALD,
        [
            ("• Contratos & Validação: ", "ClienteProfile, FeedbackInput, RecomendacaoItem (+ campo descricao para UI) e RecomendacaoResponse espelham os estereótipos <<Pydantic Schema>>."),
            ("• Desacoplamento DIP: ", "VilaCachosRecommender (fit, avaliar_qualidade_clusters, prever_cluster, recomendar, registrar_feedback) não faz I/O; CsvFeedbackRepository implementa FeedbackRepository (ABC)."),
        ],
        heading_size=9.5,
        body_size=8.4,
        space_after=3,
    )

    add_footer(sl12)
    add_notes(
        sl12,
        "ROTEIRO (Rafael):\n"
        "'Passando para a Codificação da UML — exigência central da Avaliação 2 — mostramos aqui o mapeamento literal do Diagrama de Classes para o Python. "
        "À esquerda, schemas/recommendation.py materializa os contratos Pydantic com validações estritas de faixa. No centro, recommender_engine.py encapsula o KMeans em 8 dimensões e a constante bayesiana C=5.0 sob RLock. "
        "À direita, repositories/feedback_repository.py concretiza o princípio da Inversão de Dependência com a classe abstrata FeedbackRepository e a implementação CsvFeedbackRepository.'",
    )

    # =========================================================================
    # SLIDE 13: CODIFICAÇÃO DA UML (2/2): SEQUÊNCIAS UC-03 E UC-05 (RAFAEL)
    # =========================================================================
    sl13 = prs.slides.add_slide(blank)
    set_slide_background(sl13)
    add_header(
        sl13,
        "Codificação da UML (2/2): Sequências UC-03 e UC-05 → Código Real",
        "Rastreabilidade UML → Código",
        "Rafael",
        "3",
        13,
    )

    # Coluna Esquerda: UC-03
    add_card(sl13, 0.65, 1.42, 5.90, 5.52, bg=COLOR_CARD_DARK, border=COLOR_CYAN, border_pt=1.3)
    add_bullets_box(
        sl13,
        0.82,
        1.54,
        5.56,
        1.45,
        "UC-03: GERAR RECOMENDAÇÃO HÍBRIDA (FLUXO BCE)",
        COLOR_CYAN,
        [
            ("1. Boundary (TotemFlow.tsx L94–127): ", "finalizarAnamnese() monta vetor 8D e chama recomendar() em api.ts (POST /recommend?top_k=3)."),
            ("2. Controller (routers/recommendation.py L19–33): ", "@limiter.limit('10/minute') (E2: 429) + ClienteProfile (E1: 422) + get_motor() (E3: 503)."),
        ],
        heading_size=10,
        body_size=8.6,
        space_after=4,
    )
    code_uc03 = (
        "# recommender_engine.py (L201-255) — motor.recomendar()\n"
        "cluster_cliente = self.prever_cluster(perfil_cliente)\n"
        "total_cluster = len(self.df_historico[\n"
        "    self.df_historico['cluster'] == cluster_cliente])\n"
        "alpha_feedback = min(0.60, total_cluster / 100.0)\n"
        "peso_conteudo = 1.0 - alpha_feedback\n"
        "for produto in CATALOGO_PRODUTOS:  # 27 itens\n"
        "  sc_cont, motivo = self._calcular_score_conteudo(...)\n"
        "  sc_bay, n = self._calcular_score_bayesiano(cluster_cliente, ...)\n"
        "  score_final = (peso_conteudo * sc_cont) + (alpha_feedback * sc_bay)\n"
        "candidatos.sort(key=lambda x: x['score_final'], reverse=True)\n"
        "return {'cluster_id': cluster_cliente, ..., 'recomendacoes': candidatos[:top_k]}"
    )
    add_code_box(sl13, 0.82, 2.95, 5.56, 3.82, "Entity: VilaCachosRecommender (recommender_engine.py L137–255)", code_uc03, COLOR_EMERALD, 8.0)

    # Coluna Direita: UC-05
    add_card(sl13, 6.78, 1.42, 5.90, 5.52, bg=COLOR_CARD_DARK, border=COLOR_EMERALD, border_pt=1.3)
    add_bullets_box(
        sl13,
        6.95,
        1.54,
        5.56,
        1.45,
        "UC-05: REGISTRAR FEEDBACK DE PRODUTO (ACTIVE LEARNING)",
        COLOR_EMERALD,
        [
            ("1. Boundary (ProdutoCard.tsx L42–53, 135–161): ", "Clique 1–5★ aciona handleAvaliar() → enviarFeedback() (POST /feedback em api.ts)."),
            ("2. Controller & Entity (recommendation.py L36–73): ", "Valida catálogo (HTTP 400 se ausente — RF-14), atualiza motor e persiste DIP."),
        ],
        heading_size=10,
        body_size=8.6,
        space_after=4,
    )
    code_uc05 = (
        "# routers/recommendation.py (L46-66) -> Engine & Repository\n"
        "nomes_validos = [p['nome'] for p in CATALOGO_PRODUTOS]\n"
        "if feedback.nome_produto not in nomes_validos:\n"
        "    raise HTTPException(status_code=400, detail=...)\n"
        "motor.registrar_feedback(dados_cliente, nome, nota)  # L257-282\n"
        "cluster_id = motor.prever_cluster(dados_cliente)\n"
        "repo.salvar_feedback(dados_cliente, nome, nota, cluster_id)\n\n"
        "# repositories/feedback_repository.py (L23-34, L124-147)\n"
        "# sanitizar_campo_csv() neutraliza '=','+','-','@' (OWASP A03)\n"
        "with self._lock:\n"
        "    self._df_cache = pd.concat([self._df_cache, df_novo])\n"
        "    self._df_cache.to_csv(self.csv_path, index=False)"
    )
    add_code_box(sl13, 6.95, 2.95, 5.56, 3.82, "Controller + Entity + DIP (recommendation.py & feedback_repository.py)", code_uc05, COLOR_AMBER, 8.0)

    add_footer(sl13)
    add_notes(
        sl13,
        "ROTEIRO (Rafael):\n"
        "'Aqui rastreamos os dois diagramas de sequência centrais até as linhas exatas do repositório. "
        "À esquerda, UC-03 parte de finalizarAnamnese em TotemFlow.tsx, passa pelo rate limiter de 10 req/min em recommendation.py e executa o loop sobre os 27 produtos combinando score de conteúdo e média bayesiana com peso adaptativo alpha. "
        "À direita, UC-05 captura a estrela em ProdutoCard.tsx, valida o nome do produto contra CATALOGO_PRODUTOS (retornando HTTP 400 se inválido), atualiza media_global_salao em memória e persiste em CSV com proteção contra CSV Formula Injection.'",
    )

    # =========================================================================
    # SLIDE 14: QUALIDADE, TESTES AUTOMATIZADOS & CONCLUSÃO (RAFAEL)
    # =========================================================================
    sl14 = prs.slides.add_slide(blank)
    set_slide_background(sl14)
    add_header(
        sl14,
        "Qualidade, Testes Automatizados & Conclusão da Avaliação 2",
        "Verificação e Encerramento",
        "Rafael",
        "3",
        14,
    )

    cards14 = [
        (
            "FRONTEND, LINT & VALIDAÇÃO EM CHROME",
            COLOR_CYAN,
            [
                ("• Vitest (app-routing.test.tsx): ", "5/5 testes passando (isolamento de /, /totem, /admin, code-splitting e mapeamento semântico das 27 imagens)."),
                ("• ESLint (npm run lint): ", "0 erros bloqueantes em React 19 + TypeScript."),
                ("• Chrome Headless E2E (1440×900): ", "Fluxo completo do Totem e das 4 abas do /admin validado com 0 erros de console, 0 page errors e HTTP 200 nas APIs."),
            ],
        ),
        (
            "BACKEND PYTEST, SEGURANÇA & SUÍTE E2E",
            COLOR_EMERALD,
            [
                ("• Segurança OWASP (test_security_matrix.py): ", "8/8 aprovados (headers HTTP, CSV Formula Injection, Path Traversal, magic bytes, limite 10 MB e SlowAPI)."),
                ("• Repositório DIP (test_repository.py): ", "1/1 aprovado (ciclo de vida e persistência CSV thread-safe)."),
                ("• Suíte E2E (tests/e2e/run_e2e.py): ", "95 cenários (40+41+8+6) com CsvBackupGuard (SHA-256). Nota: em test_api.py (4/5), 1 teste de imagem aguarda dataset local ausente."),
            ],
        ),
        (
            "ENTREGÁVEIS CONSOLIDADOS (AVALIAÇÃO 2)",
            COLOR_AMBER,
            [
                ("• Manual de Funcionamento (21 pág.): ", "13 screenshots reais em Chrome + Guia do Totem e Admin (MANUAL_DE_FUNCIONAMENTO_...pdf)."),
                ("• Codificação UML & Arquitetura (17 pág.): ", "Classes, UC-03/UC-05 e SOFTWARE_ARCHITECTURE.md (CODIFICACAO_UML_E_...pdf)."),
                ("• Documento à Parte & Slides (8 pág. + 14 sl.): ", "Evolução pós-Av. 1, reconciliação UC/RNF e roteiro (APRESENTACAO_AVALIACAO_2_...pdf)."),
            ],
        ),
    ]

    for idx, (tit, col, items) in enumerate(cards14):
        x = 0.65 + idx * 4.08
        add_card(sl14, x, 1.42, 3.87, 3.92, bg=COLOR_CARD_DARK, border=col, border_pt=1.3)
        add_bullets_box(sl14, x + 0.18, 1.56, 3.51, 3.64, tit, col, items, heading_size=10, body_size=8.9, space_after=7)

    # Banner final da equipe
    add_card(sl14, 0.65, 5.52, 12.03, 1.44, bg=COLOR_GREEN_DARK, border=COLOR_EMERALD, border_pt=1.5)
    tb_end = sl14.shapes.add_textbox(Inches(0.88), Inches(5.64), Inches(11.58), Inches(1.20))
    tf_end = tb_end.text_frame
    tf_end.word_wrap = True
    tf_end.margin_left = tf_end.margin_right = tf_end.margin_top = tf_end.margin_bottom = 0

    p = tf_end.paragraphs[0]
    p.text = "VILA CACHOS AI — PRONTO PARA DEMONSTRAÇÃO E AVALIAÇÃO DA BANCA"
    p.font.name = "Arial"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = COLOR_EMERALD
    p.space_after = Pt(5)

    p = tf_end.add_paragraph()
    p.text = "Equipe: Marcos Vinícius  •  Jordan  •  Rafael    |    Docente: Profª. Eveline de Jesus Viana Sá    |    IFMA — Campus Monte Castelo (APS II)"
    p.font.name = "Arial"
    p.font.size = Pt(10)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    p.space_after = Pt(4)

    p = tf_end.add_paragraph()
    p.text = "Obrigado pela atenção! Estamos à disposição para perguntas e demonstração ao vivo do Totem e do Painel Administrativo."
    p.font.name = "Arial"
    p.font.size = Pt(9.5)
    p.font.italic = True
    p.font.color.rgb = COLOR_CYAN

    add_footer(sl14)
    add_notes(
        sl14,
        "ROTEIRO (Rafael):\n"
        "'Para concluir, comprovamos que o Vila Cachos AI entrega software real, auditado e testado: 5 de 5 testes no Vitest e 0 erros no ESLint no frontend, "
        "8 de 8 na matriz de segurança OWASP, 1 de 1 no repositório DIP, 95 cenários na suíte E2E em 4 tiers e validação completa em Chrome real sem erros de console. "
        "Todos os três documentos em PDF, a arquitetura atualizada e os 13 screenshots estão consolidados no repositório. Agradecemos à Professora Eveline e aos colegas — estamos prontos para as perguntas!'",
    )

    os.makedirs(os.path.dirname(OUTPUT_PPTX), exist_ok=True)
    prs.save(OUTPUT_PPTX)
    print(f"[SUCCESS] Apresentação Avaliação 2 salva em: {OUTPUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_presentation()
