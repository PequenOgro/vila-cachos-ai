"""
scripts/gerar_entregaveis_avaliacao_2_pdf.py
Compila os 3 documentos Markdown da Avaliação 2 (Análise e Projeto de Sistemas II — IFMA)
em 3 PDFs institucionais A4 com estilização ReportLab, tabelas responsivas, blocos de código
monoespaçados sem overflow e screenshots escalados proporcionalmente.
"""

from __future__ import annotations

import os
import re
import html
from typing import List, Tuple, Optional, Dict

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from pypdf import PdfReader


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AVALIACAO_2_DIR = os.path.join(
    BASE_DIR, "faculdade_ifma", "analise_e_projeto_sistemas_2", "avaliacao_2"
)

# Paleta institucional (alinhada a gerar_documentacao_analise_2_pdf.py)
COLOR_PRIMARY = colors.HexColor("#1b4332")
COLOR_SECONDARY = colors.HexColor("#2d6a4f")
COLOR_ACCENT = colors.HexColor("#40916c")
COLOR_TEXT = colors.HexColor("#222222")
COLOR_MUTED = colors.HexColor("#555555")
COLOR_GRID = colors.HexColor("#CCCCCC")
COLOR_ROW_ALT = colors.HexColor("#F9FBF9")
COLOR_SOFT_BG = colors.HexColor("#f0fdf4")
COLOR_CODE_BG = colors.HexColor("#131d18")
COLOR_CODE_TEXT = colors.HexColor("#e6f4ea")
COLOR_FRAME_BORDER = colors.HexColor("#CBD5E1")

PAGE_W, PAGE_H = A4
MARGIN_LEFT = 54
MARGIN_RIGHT = 54
MARGIN_TOP = 62
MARGIN_BOTTOM = 56
CONTENT_WIDTH = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT - 12  # ~475 pt dentro do frame


def register_fonts() -> Dict[str, str]:
    """Registra fontes TTF com suporte completo a acentuação PT-BR e símbolos técnicos."""
    sans_dir = "/usr/share/fonts/liberation-sans-fonts"
    mono_dir = "/usr/share/fonts/liberation-mono-fonts"
    sym2_path = "/usr/share/fonts/google-noto/NotoSansSymbols2-Regular.ttf"

    font_map = {
        "sans": "Helvetica",
        "sans_bold": "Helvetica-Bold",
        "sans_italic": "Helvetica-Oblique",
        "sans_bold_italic": "Helvetica-BoldOblique",
        "mono": "Courier",
        "mono_bold": "Courier-Bold",
        "sym2": None,
    }

    lib_sans = {
        "LibSans": os.path.join(sans_dir, "LiberationSans-Regular.ttf"),
        "LibSans-Bold": os.path.join(sans_dir, "LiberationSans-Bold.ttf"),
        "LibSans-Italic": os.path.join(sans_dir, "LiberationSans-Italic.ttf"),
        "LibSans-BoldItalic": os.path.join(sans_dir, "LiberationSans-BoldItalic.ttf"),
    }
    if all(os.path.exists(p) for p in lib_sans.values()):
        for name, path in lib_sans.items():
            pdfmetrics.registerFont(TTFont(name, path))
        pdfmetrics.registerFontFamily(
            "LibSans",
            normal="LibSans",
            bold="LibSans-Bold",
            italic="LibSans-Italic",
            boldItalic="LibSans-BoldItalic",
        )
        font_map["sans"] = "LibSans"
        font_map["sans_bold"] = "LibSans-Bold"
        font_map["sans_italic"] = "LibSans-Italic"
        font_map["sans_bold_italic"] = "LibSans-BoldItalic"

    lib_mono = {
        "LibMono": os.path.join(mono_dir, "LiberationMono-Regular.ttf"),
        "LibMono-Bold": os.path.join(mono_dir, "LiberationMono-Bold.ttf"),
        "LibMono-Italic": os.path.join(mono_dir, "LiberationMono-Italic.ttf"),
        "LibMono-BoldItalic": os.path.join(mono_dir, "LiberationMono-BoldItalic.ttf"),
    }
    if all(os.path.exists(p) for p in lib_mono.values()):
        for name, path in lib_mono.items():
            pdfmetrics.registerFont(TTFont(name, path))
        pdfmetrics.registerFontFamily(
            "LibMono",
            normal="LibMono",
            bold="LibMono-Bold",
            italic="LibMono-Italic",
            boldItalic="LibMono-BoldItalic",
        )
        font_map["mono"] = "LibMono"
        font_map["mono_bold"] = "LibMono-Bold"

    if os.path.exists(sym2_path):
        pdfmetrics.registerFont(TTFont("NotoSym2", sym2_path))
        font_map["sym2"] = "NotoSym2"

    return font_map


FONTS = register_fonts()


def make_canvas_class(header_title: str):
    """Cria subclasse de Canvas com cabeçalho institucional específico por documento."""

    class NumberedCanvas(canvas.Canvas):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._saved_page_states = []

        def showPage(self):
            self._saved_page_states.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            num_pages = len(self._saved_page_states)
            for state in self._saved_page_states:
                self.__dict__.update(state)
                self.draw_page_decorations(num_pages)
                super().showPage()
            super().save()

        def draw_page_decorations(self, page_count: int):
            if self._pageNumber == 1:
                return  # Capa limpa sem cabeçalho/rodapé
            self.saveState()
            self.setFont(FONTS["sans"], 8)
            self.setFillColor(COLOR_MUTED)
            # Cabeçalho
            self.drawString(MARGIN_LEFT, PAGE_H - 40, header_title)
            self.drawRightString(PAGE_W - MARGIN_RIGHT, PAGE_H - 40, "IFMA • Análise e Projeto de Sistemas II")
            self.setStrokeColor(COLOR_GRID)
            self.setLineWidth(0.5)
            self.line(MARGIN_LEFT, PAGE_H - 48, PAGE_W - MARGIN_RIGHT, PAGE_H - 48)
            # Rodapé
            self.line(MARGIN_LEFT, 45, PAGE_W - MARGIN_RIGHT, 45)
            self.drawString(
                MARGIN_LEFT,
                32,
                "Equipe: Marcos Vinícius, Jordan, Rafael | Docente: Profª. Eveline Viana",
            )
            self.drawRightString(
                PAGE_W - MARGIN_RIGHT,
                32,
                f"Página {self._pageNumber} de {page_count}",
            )
            self.restoreState()

    return NumberedCanvas


def build_styles() -> Dict[str, ParagraphStyle]:
    """Cria estilos tipográficos consistentes para corpo, títulos, tabelas e código."""
    base = getSampleStyleSheet()
    sans = FONTS["sans"]
    sans_b = FONTS["sans_bold"]
    sans_i = FONTS["sans_italic"]
    mono = FONTS["mono"]

    return {
        "inst": ParagraphStyle(
            "Inst",
            parent=base["Normal"],
            alignment=1,
            fontName=sans_b,
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#333333"),
        ),
        "dept": ParagraphStyle(
            "Dept",
            parent=base["Normal"],
            alignment=1,
            fontName=sans,
            fontSize=9,
            leading=13,
            textColor=COLOR_MUTED,
        ),
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=22,
            leading=27,
            textColor=COLOR_PRIMARY,
            alignment=1,
            spaceAfter=14,
        ),
        "cover_subtitle": ParagraphStyle(
            "CoverSubtitle",
            parent=base["Normal"],
            fontName=sans,
            fontSize=11.5,
            leading=16,
            textColor=COLOR_SECONDARY,
            alignment=1,
            spaceAfter=22,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=base["Normal"],
            fontName=sans,
            fontSize=10,
            leading=14.5,
            textColor=colors.HexColor("#333333"),
            alignment=1,
        ),
        "cover_scope": ParagraphStyle(
            "CoverScope",
            parent=base["Normal"],
            fontName=sans,
            fontSize=9.2,
            leading=13.5,
            textColor=COLOR_TEXT,
            backColor=COLOR_SOFT_BG,
            borderPadding=10,
            borderColor=COLOR_SECONDARY,
            borderWidth=0.6,
            alignment=0,
        ),
        "h1": ParagraphStyle(
            "H1",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=14.5,
            leading=19,
            textColor=COLOR_PRIMARY,
            spaceBefore=14,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=11.8,
            leading=15.5,
            textColor=COLOR_SECONDARY,
            spaceBefore=11,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "H3",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=10.2,
            leading=14,
            textColor=COLOR_ACCENT,
            spaceBefore=8,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName=sans,
            fontSize=9.3,
            leading=13.8,
            textColor=COLOR_TEXT,
            spaceAfter=5,
            splitLongWords=1,
        ),
        "caption": ParagraphStyle(
            "Caption",
            parent=base["Normal"],
            fontName=sans_i,
            fontSize=8.4,
            leading=11.5,
            textColor=COLOR_MUTED,
            alignment=1,
            spaceBefore=4,
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=8.0,
            leading=10.5,
            textColor=colors.whitesmoke,
            splitLongWords=1,
        ),
        "th_center": ParagraphStyle(
            "THCenter",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=8.0,
            leading=10.5,
            textColor=colors.whitesmoke,
            alignment=1,
            splitLongWords=1,
        ),
        "th_right": ParagraphStyle(
            "THRight",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=8.0,
            leading=10.5,
            textColor=colors.whitesmoke,
            alignment=2,
            splitLongWords=1,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName=sans,
            fontSize=7.8,
            leading=10.4,
            textColor=COLOR_TEXT,
            splitLongWords=1,
        ),
        "td_center": ParagraphStyle(
            "TDCenter",
            parent=base["Normal"],
            fontName=sans,
            fontSize=7.8,
            leading=10.4,
            textColor=COLOR_TEXT,
            alignment=1,
            splitLongWords=1,
        ),
        "td_right": ParagraphStyle(
            "TDRight",
            parent=base["Normal"],
            fontName=sans,
            fontSize=7.8,
            leading=10.4,
            textColor=COLOR_TEXT,
            alignment=2,
            splitLongWords=1,
        ),
        "code_header": ParagraphStyle(
            "CodeHeader",
            parent=base["Normal"],
            fontName=sans_b,
            fontSize=7.5,
            leading=10,
            textColor=colors.whitesmoke,
        ),
        "code_line": ParagraphStyle(
            "CodeLine",
            parent=base["Normal"],
            fontName=mono,
            fontSize=7.1,
            leading=9.4,
            textColor=COLOR_CODE_TEXT,
            splitLongWords=1,
        ),
    }


def wrap_special_symbols(escaped_text: str) -> str:
    """Envolve símbolos BMP ausentes na LiberationSans/Mono em NotoSym2 e normaliza emojis astrais."""
    sym2 = FONTS.get("sym2")
    # Evita glifos fora do BMP (> U+FFFF) que geram hex ímpar no ToUnicode CMap do ReportLab
    out = escaped_text.replace("📷", "[Foto]").replace(" 🌿", "").replace("🌿", "")
    if sym2:
        out = re.sub(r"([★✓⚠])", rf'<font name="{sym2}">\1</font>', out)
    else:
        out = out.replace("★", "*").replace("✓", "[v]").replace("⚠", "[!]")
    return out


def render_latex_inline(expr: str) -> str:
    """Converte expressões matemáticas LaTeX simples em XML limpo para ReportLab."""
    s = expr.strip()
    l_tokens: Dict[str, str] = {}
    idx = 0

    def ltok(val: str) -> str:
        nonlocal idx
        k = f"\uE003{idx}\uE004"
        idx += 1
        l_tokens[k] = val
        return k

    s = s.replace(r"\mathbb{R}", ltok("<b>R</b>"))
    s = s.replace(r"\alpha", "α")
    s = s.replace(r"\min", ltok("min"))
    s = re.sub(r"\\text\{([^}]*)\}", lambda m: ltok(html.escape(m.group(1))), s)

    def _sub_rep(m: re.Match) -> str:
        inner = m.group(1)
        for k, v in l_tokens.items():
            inner = inner.replace(k, v)
        return ltok(f"<sub>{inner}</sub>")

    def _sup_rep(m: re.Match) -> str:
        inner = m.group(1)
        for k, v in l_tokens.items():
            inner = inner.replace(k, v)
        return ltok(f"<super>{inner}</super>")

    s = re.sub(r"_\{([^}]*)\}", _sub_rep, s)
    s = re.sub(r"\^\{([^}]*)\}", _sup_rep, s)
    s = re.sub(r"\^([A-Za-z0-9]+)", _sup_rep, s)
    # Variáveis matemáticas de 1 letra em itálico (tokens protegidos usam delimitadores numéricos)
    s = re.sub(r"(?<![A-Za-z\uE003])([A-Za-z])(?![A-Za-z\uE004])", r"<i>\1</i>", s)
    for k, v in l_tokens.items():
        s = s.replace(k, v)
    return s


def format_inline(raw_text: str, code_color: str = "#1b4332") -> str:
    """
    Converte formatação inline Markdown (links, código inline com \\` escapado,
    LaTeX $...$, negrito, itálico, <br>, símbolos Unicode) para XML seguro do ReportLab.
    """
    text = raw_text.replace("\uFE0F", "")
    tokens: Dict[str, str] = {}
    counter = 0

    def new_token(xml_val: str) -> str:
        nonlocal counter
        key = f"\uE001TOK{counter}\uE002"
        counter += 1
        tokens[key] = xml_val
        return key

    # 1. Links Markdown [label](url) — preserva código/formatação interna no label
    def _replace_link(match: re.Match) -> str:
        label = match.group(1)
        url = match.group(2)
        if url.startswith("http://") or url.startswith("https://"):
            inner = format_inline(label, code_color=code_color)
            return new_token(f'<a href="{html.escape(url)}" color="#1b4332"><u>{inner}</u></a>')
        # Links locais file:/// e âncoras internas #... viram apenas o texto/código limpo
        return label

    text = re.sub(
        r"\[([^\]]+)\]\(((?:https?://|file:///|#)[^\s)]+)\)",
        _replace_link,
        text,
    )

    # 2. Quebras de linha HTML <br> / <br/>
    text = re.sub(r"<br\s*/?>", lambda _: new_token("<br/>"), text, flags=re.IGNORECASE)

    # 3. Código inline `...` (suportando \` e \$ escapados)
    mono = FONTS["mono"]

    def _replace_code(match: re.Match) -> str:
        inner = match.group(1).replace(r"\`", "`").replace(r"\$", "$")
        escaped = wrap_special_symbols(html.escape(inner))
        return new_token(f'<font name="{mono}" color="{code_color}">{escaped}</font>')

    text = re.sub(r"`((?:\\`|[^`])+)`", _replace_code, text)

    # 4. Expressões LaTeX inline $...$ (apenas fora de trechos de código)
    def _replace_math(match: re.Match) -> str:
        return new_token(render_latex_inline(match.group(1)))

    text = re.sub(r"\$([^$\n]+?)\$", _replace_math, text)

    # 5. Escapa XML restante e aplica símbolos Unicode especiais
    text = html.escape(text)
    text = wrap_special_symbols(text)

    # 6. Negrito+Itálico, Negrito e Itálico (com tokens protegidos intactos dentro)
    text = re.sub(r"(?<!\*)\*\*\*(?!\s)([^\n*]+?)(?<!\s)\*\*\*(?!\*)", r"<b><i>\1</i></b>", text)
    text = re.sub(r"\*\*(?!\s)([^\n]+?)(?<!\s)\*\*(?!\*)", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*(?!\s)([^*\n]+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", text)

    # 7. Restaura todos os tokens XML
    for _ in range(3):
        changed = False
        for k, v in tokens.items():
            if k in text:
                text = text.replace(k, v)
                changed = True
        if not changed:
            break

    return text


def format_code_line(line: str) -> str:
    """Formata uma linha de bloco de código mantendo indentação sem overflow."""
    expanded = line.expandtabs(4)
    if not expanded.strip():
        return "&nbsp;"
    leading = len(expanded) - len(expanded.lstrip(" "))
    escaped = wrap_special_symbols(html.escape(expanded.lstrip(" ")))
    # Preserva múltiplos espaços internos também quando necessário
    escaped = re.sub(r"  +", lambda m: "&nbsp;" * len(m.group(0)), escaped)
    prefix = "&nbsp;" * leading
    return f"{prefix}{escaped}"


def strip_markdown_for_width(cell: str) -> str:
    """Extrai texto visível aproximado de uma célula para cálculo proporcional de colunas."""
    s = re.sub(r"\[([^\]]+)\]\((?:https?://|file:///|#)[^\s)]+\)", r"\1", cell)
    s = re.sub(r"<br\s*/?>", " ", s, flags=re.IGNORECASE)
    s = s.replace("`", "").replace("**", "").replace("*", "").replace("$", "")
    return s.strip()


def split_table_row(line: str) -> List[str]:
    """Divide uma linha Markdown de tabela em células."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [c.strip() for c in stripped.split("|")]


def is_table_separator(line: str) -> bool:
    """Verifica se a linha é um separador de cabeçalho Markdown (| :--- | :---: |)."""
    stripped = line.strip()
    if not stripped.startswith("|"):
        return False
    cells = split_table_row(stripped)
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in cells)


def parse_alignments(sep_line: str) -> List[str]:
    """Extrai alinhamentos ('left', 'center', 'right') da linha separadora da tabela."""
    aligns = []
    for c in split_table_row(sep_line):
        tok = c.replace(" ", "")
        if tok.startswith(":") and tok.endswith(":"):
            aligns.append("center")
        elif tok.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def compute_col_widths(rows: List[List[str]], total_width: float) -> List[float]:
    """Calcula larguras equilibradas por coluna evitando quebras artificiais de palavras."""
    num_cols = len(rows[0])
    base_min = 38.0 if num_cols >= 6 else 48.0
    col_scores = []
    col_mins = []
    for c in range(num_cols):
        lengths = [len(strip_markdown_for_width(r[c])) if c < len(r) else 0 for r in rows]
        lengths.sort()
        header_len = len(strip_markdown_for_width(rows[0][c])) if c < len(rows[0]) else 0
        p85 = lengths[int(0.85 * (len(lengths) - 1))] if lengths else 4
        avg = sum(lengths) / max(1, len(lengths))
        score = max(4.0, 0.55 * p85 + 0.30 * avg + 0.15 * header_len)
        col_scores.append(score ** 0.72)

        # Garante largura mínima para a maior palavra natural (sem _ ou /) da coluna
        max_word_w = base_min
        for r in rows:
            if c >= len(r):
                continue
            plain = strip_markdown_for_width(r[c])
            for token in plain.split():
                if "_" in token or "/" in token:
                    continue
                clean_tok = token.strip(".,;:()[]{}\"'")
                if clean_tok:
                    w = pdfmetrics.stringWidth(clean_tok, FONTS["sans_bold"], 8.0) + 10.0
                    if w > max_word_w:
                        max_word_w = w
        col_mins.append(min(max_word_w, 84.0))

    sum_scores = sum(col_scores) or 1.0
    widths = [max(col_mins[i], total_width * (col_scores[i] / sum_scores)) for i in range(num_cols)]
    # Distribui apenas o excedente acima dos mínimos para respeitar col_mins e somar total_width
    if sum(widths) > total_width:
        excess = sum(widths) - total_width
        flex = [max(0.0, widths[i] - col_mins[i]) for i in range(num_cols)]
        sum_flex = sum(flex)
        if sum_flex > 0:
            widths = [widths[i] - excess * (flex[i] / sum_flex) for i in range(num_cols)]
        else:
            scale = total_width / sum(widths)
            widths = [w * scale for w in widths]
    else:
        scale = total_width / sum(widths)
        widths = [w * scale for w in widths]
    return widths


def build_table_flowable(
    header: List[str],
    aligns: List[str],
    body_rows: List[List[str]],
    styles: Dict[str, ParagraphStyle],
) -> Table:
    """Constrói uma Table ReportLab estilizada com repetição de cabeçalho."""
    all_raw = [header] + body_rows
    num_cols = len(header)
    normalized_rows = [r + [""] * (num_cols - len(r)) for r in all_raw]
    col_widths = compute_col_widths(normalized_rows, CONTENT_WIDTH)

    table_data = []
    # Cabeçalho
    th_row = []
    for idx, cell in enumerate(normalized_rows[0]):
        al = aligns[idx] if idx < len(aligns) else "left"
        st = styles["th_center"] if al == "center" else (styles["th_right"] if al == "right" else styles["th"])
        th_row.append(Paragraph(format_inline(cell, code_color="#d8f3dc"), st))
    table_data.append(th_row)

    # Linhas de dados
    for row in normalized_rows[1:]:
        td_row = []
        for idx, cell in enumerate(row):
            al = aligns[idx] if idx < len(aligns) else "left"
            st = styles["td_center"] if al == "center" else (styles["td_right"] if al == "right" else styles["td"])
            td_row.append(Paragraph(format_inline(cell), st))
        table_data.append(td_row)

    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), COLOR_PRIMARY),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("GRID", (0, 0), (-1, -1), 0.5, COLOR_GRID),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_ROW_ALT]),
            ]
        )
    )
    return tbl


def build_code_block_flowable(
    lang: str,
    code_lines: List[str],
    styles: Dict[str, ParagraphStyle],
) -> Table:
    """Constrói bloco de código monoespaçado escuro que quebra entre páginas sem overflow."""
    label = (lang or "código").strip().upper()
    if label == "MERMAID":
        label = "MERMAID — DIAGRAMA DE ARQUITETURA"
    elif label == "TSX":
        label = "TSX (REACT / TYPESCRIPT)"
    elif label == "TS":
        label = "TYPESCRIPT"

    rows: List[List[Paragraph]] = [[Paragraph(html.escape(label), styles["code_header"])]]
    for line in code_lines:
        rows.append([Paragraph(format_code_line(line), styles["code_line"])])

    if len(rows) == 1:
        rows.append([Paragraph("&nbsp;", styles["code_line"])])

    tbl = Table(rows, colWidths=[CONTENT_WIDTH], repeatRows=1)
    last_row = len(rows) - 1
    style_cmds = [
        ("BACKGROUND", (0, 0), (0, 0), COLOR_PRIMARY),
        ("TOPPADDING", (0, 0), (0, 0), 3.5),
        ("BOTTOMPADDING", (0, 0), (0, 0), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 1), (0, last_row), COLOR_CODE_BG),
        ("TOPPADDING", (0, 1), (0, last_row), 0.5),
        ("BOTTOMPADDING", (0, 1), (0, last_row), 0.5),
        ("TOPPADDING", (0, 1), (0, 1), 5),
        ("BOTTOMPADDING", (0, last_row), (0, last_row), 5),
        ("LINEBEFORE", (0, 0), (0, last_row), 2.5, COLOR_SECONDARY),
        ("BOX", (0, 0), (0, last_row), 0.5, COLOR_SECONDARY),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    tbl.setStyle(TableStyle(style_cmds))
    return tbl


def build_image_flowable(
    img_abs_path: str,
    caption: str,
    fig_num: int,
    styles: Dict[str, ParagraphStyle],
) -> KeepTogether:
    """Escala imagem PNG proporcionalmente respeitando largura e altura máximas da página A4."""
    with PILImage.open(img_abs_path) as im:
        iw, ih = im.size
    _ = ImageReader(img_abs_path)

    max_w = CONTENT_WIDTH - 24  # ~451 pt
    max_h = 540.0  # reserva espaço confortável para legenda e margens sem estourar o frame
    scale = min(max_w / float(iw), max_h / float(ih))
    draw_w = iw * scale
    draw_h = ih * scale

    img_flow = Image(img_abs_path, width=draw_w, height=draw_h)
    img_flow.hAlign = "CENTER"
    cap_p = Paragraph(
        f"<b>Figura {fig_num}:</b> {format_inline(caption)}",
        styles["caption"],
    )

    card_w = max(draw_w + 16, min(CONTENT_WIDTH, 320.0))
    card = Table([[img_flow], [cap_p]], colWidths=[card_w])
    card.hAlign = "CENTER"
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), COLOR_ROW_ALT),
                ("BOX", (0, 0), (-1, -1), 0.6, COLOR_FRAME_BORDER),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TOPPADDING", (0, 0), (0, 0), 7),
                ("BOTTOMPADDING", (0, 0), (0, 0), 3),
                ("TOPPADDING", (0, 1), (0, 1), 2),
                ("BOTTOMPADDING", (0, 1), (0, 1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
                ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return KeepTogether([Spacer(1, 4), card, Spacer(1, 8)])


def extract_cover_metadata(lines: List[str]) -> Tuple[str, Dict[str, str], int]:
    """Extrai o título H1 e os metadados iniciais antes da primeira linha '---'."""
    title = ""
    meta: Dict[str, str] = {}
    start_idx = 0

    for idx, line in enumerate(lines):
        s = line.strip()
        if not s:
            continue
        if s.startswith("# ") and not title:
            title = s[2:].strip()
            continue
        m = re.match(r"^\*\*([^*]+):\*\*\s*(.+)$", s)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            continue
        if s == "---":
            start_idx = idx + 1
            break
        start_idx = idx
        break

    return title, meta, start_idx


def build_cover_story(
    title: str,
    subtitle: str,
    meta: Dict[str, str],
    styles: Dict[str, ParagraphStyle],
) -> List[object]:
    """Gera a capa institucional padrão IFMA para o documento."""
    story: List[object] = [
        Spacer(1, 36),
        Paragraph("INSTITUTO FEDERAL DE EDUCAÇÃO, CIÊNCIA E TECNOLOGIA DO MARANHÃO", styles["inst"]),
        Paragraph("DEPARTAMENTO DE COMPUTAÇÃO — CURSO DE SISTEMAS DE INFORMAÇÃO", styles["dept"]),
        Paragraph("DISCIPLINA: ANÁLISE E PROJETO DE SISTEMAS II — 2026.2", styles["inst"]),
        Spacer(1, 68),
        Paragraph(format_inline(title), styles["cover_title"]),
        Paragraph(format_inline(subtitle), styles["cover_subtitle"]),
        HRFlowable(width="60%", thickness=1.5, color=COLOR_SECONDARY, spaceAfter=26),
    ]

    projeto = meta.get(
        "Projeto",
        "Vila Cachos AI — Totem Inteligente de Diagnóstico Capilar & Recomendação Personalizada de Cosméticos",
    )
    docente = meta.get("Docente", "Profª. Eveline de Jesus Viana Sá")
    equipe = meta.get("Equipe", "Marcos Vinícius, Jordan, Rafael")

    story.append(Paragraph(f"<b>SISTEMA:</b> {format_inline(projeto)}", styles["cover_meta"]))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"<b>DOCENTE RESPONSÁVEL:</b> {format_inline(docente)}", styles["cover_meta"]))
    story.append(Spacer(1, 10))
    story.append(
        Paragraph(
            f"<b>EQUIPE DE DESENVOLVIMENTO:</b><br/>{format_inline(equipe)}",
            styles["cover_meta"],
        )
    )

    if "Escopo do Documento" in meta:
        story.append(Spacer(1, 22))
        story.append(
            Paragraph(
                f"<b>Escopo do Documento:</b> {format_inline(meta['Escopo do Documento'])}",
                styles["cover_scope"],
            )
        )
        story.append(Spacer(1, 36))
    else:
        story.append(Spacer(1, 74))

    story.append(Paragraph("São Luís — MA<br/>Dezembro de 2026", styles["cover_meta"]))
    story.append(PageBreak())
    return story


def parse_markdown_to_story(
    md_path: str,
    subtitle: str,
    styles: Dict[str, ParagraphStyle],
) -> List[object]:
    """Converte um arquivo Markdown completo em uma lista de Flowables ReportLab."""
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    md_dir = os.path.dirname(md_path)
    title, meta, i = extract_cover_metadata(lines)
    story: List[object] = build_cover_story(title, subtitle, meta, styles)

    n = len(lines)
    fig_counter = 0

    def flush_paragraph(buf: List[str]):
        if not buf:
            return
        # Preserva quebras explícitas com dois espaços no fim da linha
        parts = []
        for idx_b, b_line in enumerate(buf):
            if idx_b < len(buf) - 1 and b_line.endswith("  "):
                parts.append(b_line.rstrip() + "<br/>")
            else:
                parts.append(b_line.strip())
        joined = " ".join(parts).replace("<br/> ", "<br/>")
        story.append(Paragraph(format_inline(joined), styles["body"]))
        buf.clear()

    para_buf: List[str] = []

    while i < n:
        raw = lines[i]
        stripped = raw.strip()

        # Linha em branco
        if not stripped:
            flush_paragraph(para_buf)
            i += 1
            continue

        # Bloco de código cercado (```)
        if stripped.startswith("```"):
            flush_paragraph(para_buf)
            lang = stripped[3:].strip()
            i += 1
            code_lines: List[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1  # pula fechamento ```
            story.append(Spacer(1, 3))
            story.append(build_code_block_flowable(lang, code_lines, styles))
            story.append(Spacer(1, 7))
            continue

        # Régua horizontal
        if re.fullmatch(r"-{3,}", stripped):
            flush_paragraph(para_buf)
            story.append(Spacer(1, 4))
            story.append(HRFlowable(width="100%", thickness=0.6, color=colors.HexColor("#D1D5DB"), spaceAfter=8))
            i += 1
            continue

        # Cabeçalhos
        m_head = re.match(r"^(#{1,4})\s+(.+)$", stripped)
        if m_head:
            flush_paragraph(para_buf)
            lvl = len(m_head.group(1))
            txt = format_inline(m_head.group(2).strip())
            if lvl == 1:
                story.append(Paragraph(txt, styles["h1"]))
            elif lvl == 2:
                story.append(Paragraph(txt, styles["h1"]))
            elif lvl == 3:
                story.append(Paragraph(txt, styles["h2"]))
            else:
                story.append(Paragraph(txt, styles["h3"]))
            i += 1
            continue

        # Imagem em linha própria: ![alt](path)
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", stripped)
        if m_img:
            flush_paragraph(para_buf)
            caption = m_img.group(1).strip()
            rel_path = m_img.group(2).strip()
            abs_img = os.path.normpath(os.path.join(md_dir, rel_path))
            if not os.path.exists(abs_img):
                raise FileNotFoundError(f"Imagem referenciada não encontrada: {abs_img}")
            fig_counter += 1
            story.append(build_image_flowable(abs_img, caption, fig_counter, styles))
            i += 1
            continue

        # Tabela Markdown
        if stripped.startswith("|") and i + 1 < n and is_table_separator(lines[i + 1]):
            flush_paragraph(para_buf)
            header = split_table_row(raw)
            aligns = parse_alignments(lines[i + 1])
            i += 2
            body_rows: List[List[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                body_rows.append(split_table_row(lines[i]))
                i += 1
            story.append(Spacer(1, 3))
            story.append(build_table_flowable(header, aligns, body_rows, styles))
            story.append(Spacer(1, 8))
            continue

        # Listas (bullets * / - ou numeradas 1. / 2.) com suporte a indentação aninhada
        m_list = re.match(r"^(\s*)(?:([*-])|(\d+)\.)\s+(.+)$", raw)
        if m_list:
            flush_paragraph(para_buf)
            indent_spaces = len(m_list.group(1).replace("\t", "    "))
            bullet_char = m_list.group(2)
            num_str = m_list.group(3)
            content = m_list.group(4).strip()

            # Captura linhas de continuação indentadas do mesmo item de lista
            i += 1
            while i < n:
                nxt = lines[i]
                nxt_s = nxt.strip()
                if not nxt_s:
                    break
                if (
                    nxt_s.startswith("```")
                    or nxt_s.startswith("|")
                    or re.match(r"^(#{1,4})\s+", nxt_s)
                    or re.fullmatch(r"-{3,}", nxt_s)
                    or re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", nxt_s)
                    or re.match(r"^(\s*)(?:[*-]|\d+\.)\s+", nxt)
                ):
                    break
                content += " " + nxt_s
                i += 1

            level = min(3, indent_spaces // 2)
            left_indent = 14 + level * 14
            if bullet_char is not None:
                marker = "•" if level == 0 else "–"
                marker_color = "#2d6a4f" if level == 0 else "#40916c"
                first_indent = -10
                prefix_xml = f'<font color="{marker_color}"><b>{marker}</b></font> '
            else:
                first_indent = -14 if len(num_str) == 1 else -18
                prefix_xml = f'<font color="#1b4332"><b>{num_str}.</b></font> '

            item_style = ParagraphStyle(
                f"ListItem_L{level}",
                parent=styles["body"],
                leftIndent=left_indent,
                firstLineIndent=first_indent,
                spaceAfter=3,
            )
            story.append(Paragraph(prefix_xml + format_inline(content), item_style))
            continue

        # Linha comum -> acumula no buffer de parágrafo
        para_buf.append(raw)
        i += 1

    flush_paragraph(para_buf)
    return story


def compile_document(
    md_filename: str,
    pdf_filename: str,
    header_title: str,
    subtitle: str,
    styles: Dict[str, ParagraphStyle],
) -> Tuple[str, int, int]:
    """Compila um documento Markdown para PDF A4 e retorna (caminho, páginas, bytes)."""
    md_path = os.path.join(AVALIACAO_2_DIR, md_filename)
    pdf_path = os.path.join(AVALIACAO_2_DIR, pdf_filename)

    if not os.path.exists(md_path):
        raise FileNotFoundError(f"Arquivo Markdown de origem não encontrado: {md_path}")

    story = parse_markdown_to_story(md_path, subtitle, styles)

    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=MARGIN_LEFT,
        rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP,
        bottomMargin=MARGIN_BOTTOM,
        title=header_title,
        author="Equipe Vila Cachos AI — IFMA",
    )
    doc.build(story, canvasmaker=make_canvas_class(header_title))

    reader = PdfReader(pdf_path)
    num_pages = len(reader.pages)
    size_bytes = os.path.getsize(pdf_path)
    if num_pages == 0 or size_bytes == 0:
        raise RuntimeError(f"PDF gerado inválido ou vazio: {pdf_path}")

    return pdf_path, num_pages, size_bytes


def main():
    styles = build_styles()
    deliverables = [
        (
            "MANUAL_FUNCIONAMENTO_SISTEMA.md",
            "MANUAL_DE_FUNCIONAMENTO_VILA_CACHOS_AI.pdf",
            "Vila Cachos AI — Manual de Funcionamento do Sistema",
            "Guia Operacional Completo do Totem Web App (/) e do Painel Administrativo (/admin)",
        ),
        (
            "CODIFICACAO_UML_E_ARQUITETURA.md",
            "CODIFICACAO_UML_E_ARQUITETURA_VILA_CACHOS_AI.pdf",
            "Vila Cachos AI — Codificação da UML e Arquitetura",
            "Rastreabilidade Código–Modelo: Diagrama de Classes, Sequência (UC-03 / UC-05) e Arquitetura Full-Stack",
        ),
        (
            "DOCUMENTO_NOVAS_FUNCIONALIDADES_E_ALTERACOES.md",
            "NOVAS_FUNCIONALIDADES_E_ALTERACOES_DOC_AVALIACAO_2.pdf",
            "Vila Cachos AI — Novas Funcionalidades e Alterações (Avaliação 2)",
            "Documento Complementar de Evolução entre a Avaliação 1 e a Entrega Final da Avaliação 2",
        ),
    ]

    for md_name, pdf_name, header_title, subtitle in deliverables:
        pdf_path, num_pages, size_bytes = compile_document(
            md_name, pdf_name, header_title, subtitle, styles
        )
        print(
            f"[OK] {pdf_name} | {num_pages} páginas | {size_bytes:,} bytes | {pdf_path}"
        )


if __name__ == "__main__":
    main()
