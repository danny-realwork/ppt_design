"""SlideBuilder - 최종 PPTX 생성"""

from typing import Dict, List, Optional

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches

from .classifier import SlideType
from .content_extractor import SourceSlide
from .design_tokens import DesignTokens
from .layouts.builders import apply_layout


# 16:9 widescreen — 표준 PowerPoint Wide
SLIDE_WIDTH_IN = 13.333
SLIDE_HEIGHT_IN = 7.5


class SlideBuilder:
    """원본 슬라이드 + 토큰 + 분류 결과 → 새 PPTX 생성"""

    def __init__(self, tokens: DesignTokens, logo_path: Optional[str] = None):
        """
        Args:
            tokens: DesignTokens
            logo_path: 우하단에 삽입할 로고 이미지 경로 (없으면 로고 생략)
        """
        self.tokens = tokens
        self.logo_path = logo_path

    def build(
        self,
        source_slides: List[SourceSlide],
        classification: Dict[int, SlideType],
        output_path: str,
    ) -> None:
        prs = Presentation()
        # 16:9 widescreen
        prs.slide_width = Inches(SLIDE_WIDTH_IN)
        prs.slide_height = Inches(SLIDE_HEIGHT_IN)

        blank_layout = prs.slide_layouts[6]  # Blank

        for source_slide in source_slides:
            slide_type = classification.get(source_slide.slide_index, "CONCEPT")
            slide = prs.slides.add_slide(blank_layout)

            # 배경 흰색
            slide.background.fill.solid()
            slide.background.fill.fore_color.rgb = RGBColor(255, 255, 255)

            apply_layout(
                slide,
                prs,
                self.tokens,
                source_slide,
                slide_type,
                logo_path=self.logo_path,
            )

        prs.save(output_path)
        print(f"✓ PPTX 생성 완료: {output_path}")
