"""Layout Builder — 단일 단순 레이아웃 (제목 + 실선 + 본문 + 로고)

현대자동차 샘플 슬라이드 스타일을 기반으로 한 미니멀 템플릿.
모든 슬라이드 유형(COVER/AGENDA/CONCEPT/ACTIVITY)에 동일하게 적용.

요소 위치 (16:9 wide, 13.333" × 7.5"):
  - 제목         좌상단, primary color, 굵게
  - 가로 실선    제목 아래, 연한 회색, 본문 영역 폭 전체
  - 본문         원본 슬라이드 텍스트 보존
  - 로고         우하단, 작게
"""

from pathlib import Path
from typing import Optional

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt

from ..content_extractor import SourceSlide
from ..design_tokens import DesignTokens


# 16:9 wide 기준 좌표 (인치)
TITLE_LEFT = 0.5
TITLE_TOP = 0.35
TITLE_WIDTH = 12.3
TITLE_HEIGHT = 0.7

LINE_LEFT = 0.5
LINE_TOP = 1.05
LINE_RIGHT = 12.83  # 13.333 - 0.5

BODY_LEFT = 0.7
BODY_TOP = 1.30
BODY_WIDTH = 11.9
BODY_HEIGHT = 5.4

LOGO_RIGHT_MARGIN = 0.5
LOGO_BOTTOM_MARGIN = 0.4
LOGO_HEIGHT = 0.55  # 폭은 원본 비율 유지


def hex_to_rgb(hex_color: str) -> RGBColor:
    """HEX → RGBColor"""
    h = hex_color.lstrip("#")
    return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _add_title(slide, text: str, primary_hex: str) -> None:
    if not text:
        text = ""  # 빈 제목도 자리는 만들어 둠
    box = slide.shapes.add_textbox(
        Inches(TITLE_LEFT), Inches(TITLE_TOP),
        Inches(TITLE_WIDTH), Inches(TITLE_HEIGHT),
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = hex_to_rgb(primary_hex)


def _add_underline(slide) -> None:
    """제목 아래 가로 실선 — 연한 회색"""
    line = slide.shapes.add_connector(
        1,  # MSO_CONNECTOR_TYPE.STRAIGHT
        Inches(LINE_LEFT), Inches(LINE_TOP),
        Inches(LINE_RIGHT), Inches(LINE_TOP),
    )
    line.line.color.rgb = RGBColor(0xD0, 0xD0, 0xD0)
    line.line.width = Pt(0.75)


def _collect_body(source_slide: SourceSlide) -> str:
    """원본 슬라이드 본문 텍스트 수집 — 제목·중복은 제거"""
    parts: list[str] = []
    seen: set[str] = set()
    title_norm = (source_slide.title or "").strip()
    if title_norm:
        seen.add(title_norm)

    if source_slide.subtitle:
        s = source_slide.subtitle.strip()
        if s and s not in seen:
            parts.append(s)
            seen.add(s)

    for shape in source_slide.shapes:
        t = (shape.text or "").strip()
        if t and t not in seen:
            parts.append(t)
            seen.add(t)

    return "\n".join(parts)


def _add_body(slide, text: str, color_hex: str) -> None:
    if not text:
        return
    box = slide.shapes.add_textbox(
        Inches(BODY_LEFT), Inches(BODY_TOP),
        Inches(BODY_WIDTH), Inches(BODY_HEIGHT),
    )
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    color = hex_to_rgb(color_hex)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(16)
        p.font.color.rgb = color
        p.space_before = Pt(2)
        p.space_after = Pt(2)


def _add_logo(slide, prs: Presentation, logo_path: Optional[str]) -> None:
    if not logo_path:
        return
    p = Path(logo_path)
    if not p.exists():
        return

    slide_w_in = prs.slide_width / 914400  # EMU → inch
    slide_h_in = prs.slide_height / 914400

    try:
        # 높이 고정, 폭은 원본 비율 자동
        pic = slide.shapes.add_picture(
            str(p),
            Inches(0),  # 임시
            Inches(0),
            height=Inches(LOGO_HEIGHT),
        )
        pic_w_in = pic.width / 914400
        pic.left = Inches(slide_w_in - LOGO_RIGHT_MARGIN - pic_w_in)
        pic.top = Inches(slide_h_in - LOGO_BOTTOM_MARGIN - LOGO_HEIGHT)
    except Exception:
        # 로고 삽입 실패는 슬라이드 생성을 막지 않음
        pass


def apply_layout(
    slide,
    prs: Presentation,
    tokens: DesignTokens,
    source_slide: SourceSlide,
    slide_type: str,  # 받기만 하고 무시 (단일 레이아웃)
    logo_path: Optional[str] = None,
) -> None:
    """슬라이드 유형 무관하게 동일한 미니멀 템플릿 적용."""
    _add_title(slide, source_slide.title, tokens.colors.primary)
    _add_underline(slide)
    _add_body(slide, _collect_body(source_slide), tokens.colors.text_primary)
    _add_logo(slide, prs, logo_path)
