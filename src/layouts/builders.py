"""Layout Builders - 4가지 슬라이드 유형별 레이아웃"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from typing import Optional, Tuple
from ..design_tokens import DesignTokens
from ..content_extractor import SourceSlide


def hex_to_rgb(hex_color: str) -> RGBColor:
    """HEX 색상을 RGBColor로 변환"""
    hex_color = hex_color.lstrip("#")
    return RGBColor(int(hex_color[0:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16))


class LayoutBuilder:
    """레이아웃 빌더 기본 클래스"""
    
    def __init__(self, prs: Presentation, tokens: DesignTokens):
        self.prs = prs
        self.tokens = tokens
    
    def _add_title(
        self, 
        slide, 
        text: str, 
        left: int, 
        top: int, 
        width: int, 
        height: int,
        font_size: int = 44,
        color: str = None,
        bold: bool = True,
    ) -> None:
        """표준 제목 추가"""
        if not text:
            return
        
        textbox = slide.shapes.add_textbox(
            Inches(left / 914400),  # EMU to Inches
            Inches(top / 914400),
            Inches(width / 914400),
            Inches(height / 914400),
        )
        text_frame = textbox.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = hex_to_rgb(color or self.tokens.colors.text_primary)
    
    def _add_body_text(
        self,
        slide,
        text: str,
        left: int,
        top: int,
        width: int,
        height: int,
        font_size: int = 18,
        color: str = None,
    ) -> None:
        """본문 텍스트 추가"""
        if not text:
            return
        
        textbox = slide.shapes.add_textbox(
            Inches(left / 914400),
            Inches(top / 914400),
            Inches(width / 914400),
            Inches(height / 914400),
        )
        text_frame = textbox.text_frame
        text_frame.word_wrap = True
        text_frame.vertical_anchor = MSO_ANCHOR.TOP
        
        p = text_frame.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.color.rgb = hex_to_rgb(color or self.tokens.colors.text_primary)
    
    def _add_background_shape(self, slide, color: str, left: int = 0, top: int = 0, 
                             width: int = None, height: int = None) -> None:
        """배경 도형 추가"""
        if width is None:
            width = int(self.prs.slide_width)
        if height is None:
            height = int(self.prs.slide_height)
        
        shape = slide.shapes.add_shape(
            1,  # MSO_SHAPE.RECTANGLE
            Inches(left / 914400),
            Inches(top / 914400),
            Inches(width / 914400),
            Inches(height / 914400),
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = hex_to_rgb(color)
        shape.line.fill.background()  # 테두리 제거


class CoverLayout(LayoutBuilder):
    """COVER 슬라이드 레이아웃"""
    
    def build(self, slide, source_slide: SourceSlide) -> None:
        """커버 슬라이드 구성"""
        
        # 배경: 주조색 풀블리드
        self._add_background_shape(slide, self.tokens.colors.primary)
        
        # 제목: 가운데 정렬, 큰 글씨, 흰색
        slide_width = int(self.prs.slide_width)
        slide_height = int(self.prs.slide_height)
        
        title_box = slide.shapes.add_textbox(
            Inches(0.5),
            Inches(2),
            Inches(9),
            Inches(3),
        )
        text_frame = title_box.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = source_slide.title
        p.font.size = Pt(54)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER
        
        # 부제목 (있으면)
        if source_slide.subtitle:
            subtitle_box = slide.shapes.add_textbox(
                Inches(0.5),
                Inches(5),
                Inches(9),
                Inches(1.5),
            )
            subtitle_frame = subtitle_box.text_frame
            p = subtitle_frame.paragraphs[0]
            p.text = source_slide.subtitle
            p.font.size = Pt(24)
            p.font.color.rgb = RGBColor(255, 255, 255)
            p.alignment = PP_ALIGN.CENTER


class AgendaLayout(LayoutBuilder):
    """AGENDA 슬라이드 레이아웃"""
    
    def build(self, slide, source_slide: SourceSlide) -> None:
        """어젠다 슬라이드 구성"""
        
        # 제목 영역: 주조색 배경
        title_height = int(self.prs.slide_height * 0.12)
        self._add_background_shape(slide, self.tokens.colors.primary, height=title_height)
        
        # 제목 텍스트 (흰색)
        title_box = slide.shapes.add_textbox(
            Inches(0.5),
            Inches(0.3),
            Inches(9),
            Inches(0.8),
        )
        text_frame = title_box.text_frame
        p = text_frame.paragraphs[0]
        p.text = source_slide.title or "Agenda"
        p.font.size = Pt(44)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        
        # 본문 영역: 리스트 형태로 본문 추가
        body_text = "\n".join([shape.text for shape in source_slide.shapes if shape.text])
        
        body_box = slide.shapes.add_textbox(
            Inches(0.75),
            Inches(1.2),
            Inches(8.5),
            Inches(5),
        )
        text_frame = body_box.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = body_text if body_text else "[일정 내용]"
        p.font.size = Pt(20)
        p.font.color.rgb = hex_to_rgb(self.tokens.colors.text_primary)
        p.space_before = Pt(6)
        p.space_after = Pt(6)


class ConceptLayout(LayoutBuilder):
    """CONCEPT 슬라이드 레이아웃 (1~2단 레이아웃)"""
    
    def build(self, slide, source_slide: SourceSlide) -> None:
        """개념 슬라이드 구성"""
        
        # 제목 영역
        title_box = slide.shapes.add_textbox(
            Inches(0.5),
            Inches(0.4),
            Inches(9),
            Inches(0.7),
        )
        text_frame = title_box.text_frame
        p = text_frame.paragraphs[0]
        p.text = source_slide.title
        p.font.size = Pt(40)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(self.tokens.colors.primary)
        
        # 구분선 (간단한 사각형으로 표현)
        # line 객체의 color.rgb 설정이 안 되므로 생략
        
        # 본문 영역
        body_text = "\n".join([shape.text for shape in source_slide.shapes if shape.text])
        
        body_box = slide.shapes.add_textbox(
            Inches(0.75),
            Inches(1.5),
            Inches(8.5),
            Inches(4.8),
        )
        text_frame = body_box.text_frame
        text_frame.word_wrap = True
        text_frame.vertical_anchor = MSO_ANCHOR.TOP
        
        p = text_frame.paragraphs[0]
        p.text = body_text if body_text else "[학습 내용]"
        p.font.size = Pt(18)
        p.font.color.rgb = hex_to_rgb(self.tokens.colors.text_primary)
        p.space_before = Pt(4)
        p.space_after = Pt(4)


class ActivityLayout(LayoutBuilder):
    """ACTIVITY 슬라이드 레이아웃"""
    
    def build(self, slide, source_slide: SourceSlide) -> None:
        """활동 슬라이드 구성"""
        
        # 배경: 연한 강조색
        bg_color = self.tokens.colors.accent
        # HEX 컬러를 RGB 튜플로 변환
        hex_color = bg_color.lstrip("#")
        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)
        light_accent = RGBColor(
            min(r + 200, 255),
            min(g + 200, 255),
            min(b + 200, 255),
        )
        
        bg_shape = slide.shapes.add_shape(
            1,  # RECTANGLE
            Inches(0),
            Inches(0),
            Inches(10),
            Inches(7.5),
        )
        bg_shape.fill.solid()
        bg_shape.fill.fore_color.rgb = light_accent
        # 테두리 제거
        bg_shape.line.fill.background()
        slide.shapes._spTree.remove(bg_shape._element)
        slide.shapes._spTree.insert(2, bg_shape._element)
        
        # 제목
        title_box = slide.shapes.add_textbox(
            Inches(0.5),
            Inches(0.5),
            Inches(9),
            Inches(1),
        )
        text_frame = title_box.text_frame
        p = text_frame.paragraphs[0]
        p.text = source_slide.title
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = hex_to_rgb(self.tokens.colors.primary)
        
        # 본문: 큰 글씨로 활동 안내
        body_text = "\n".join([shape.text for shape in source_slide.shapes if shape.text])
        
        body_box = slide.shapes.add_textbox(
            Inches(1),
            Inches(1.8),
            Inches(8),
            Inches(5),
        )
        text_frame = body_box.text_frame
        text_frame.word_wrap = True
        
        p = text_frame.paragraphs[0]
        p.text = body_text if body_text else "[활동 진행 안내]"
        p.font.size = Pt(20)
        p.font.color.rgb = hex_to_rgb(self.tokens.colors.text_primary)
        p.space_before = Pt(8)
        p.space_after = Pt(8)


def apply_layout(
    slide,
    prs: Presentation,
    tokens: DesignTokens,
    source_slide: SourceSlide,
    slide_type: str,
) -> None:
    """슬라이드 유형에 맞는 레이아웃 적용"""
    
    if slide_type == "COVER":
        builder = CoverLayout(prs, tokens)
    elif slide_type == "AGENDA":
        builder = AgendaLayout(prs, tokens)
    elif slide_type == "CONCEPT":
        builder = ConceptLayout(prs, tokens)
    elif slide_type == "ACTIVITY":
        builder = ActivityLayout(prs, tokens)
    else:
        # 기본값: CONCEPT
        builder = ConceptLayout(prs, tokens)
    
    builder.build(slide, source_slide)
