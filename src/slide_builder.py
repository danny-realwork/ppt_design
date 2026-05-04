"""SlideBuilder - 최종 PPTX 생성"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from typing import List, Dict, Optional
from .content_extractor import SourceSlide
from .design_tokens import DesignTokens
from .classifier import SlideType
from .layouts.builders import apply_layout


class SlideBuilder:
    """원본 슬라이드와 토큰, 분류 결과를 바탕으로 새 PPTX 생성"""
    
    def __init__(self, tokens: DesignTokens):
        """
        Args:
            tokens: DesignTokens 인스턴스
        """
        self.tokens = tokens
    
    def build(
        self,
        source_slides: List[SourceSlide],
        classification: Dict[int, SlideType],
        output_path: str,
    ) -> None:
        """
        최종 PPTX 생성 및 저장
        
        Args:
            source_slides: 원본 슬라이드 리스트
            classification: 슬라이드별 분류 결과 {slide_index: type}
            output_path: 출력 파일 경로
        """
        # 빈 프레젠테이션 생성
        prs = Presentation()
        
        # 슬라이드 크기 설정 (16:9, 기본값)
        prs.slide_width = Inches(10)
        prs.slide_height = Inches(7.5)
        
        # 각 슬라이드 생성
        for source_slide in source_slides:
            slide_type = classification.get(source_slide.slide_index, "CONCEPT")
            
            # 빈 슬라이드 추가
            blank_slide_layout = prs.slide_layouts[6]  # 6 = Blank layout
            slide = prs.slides.add_slide(blank_slide_layout)
            
            # 슬라이드 배경: 흰색
            background = slide.background
            fill = background.fill
            fill.solid()
            fill.fore_color.rgb = RGBColor(255, 255, 255)
            
            # 레이아웃 적용
            apply_layout(slide, prs, self.tokens, source_slide, slide_type)
        
        # 파일 저장
        prs.save(output_path)
        print(f"✓ PPTX 생성 완료: {output_path}")
