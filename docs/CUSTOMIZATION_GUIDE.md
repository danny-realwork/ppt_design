"""
레이아웃 커스터마이제이션 가이드

이 파일은 샘플 디자인을 바꾸는 다양한 방법을 보여줍니다.
"""

# ========================================
# 옵션 1: 색상만 바꾸기
# ========================================

# src/design_tokens.py의 ColorPalette를 수정하면 전체 디자인의 색상이 바뀝니다:

COLOR_CHANGE_EXAMPLES = """
# 예제 1: 파란색 테마
from src.design_tokens import ColorPalette, DesignTokens

colors = ColorPalette(
    primary="#0066CC",      # 진한 파랑
    secondary="#FF6B6B",    # 빨강
    accent="#4ECDC4",       # 청록색
)

tokens = DesignTokens(colors=colors)

# 예제 2: 초록색 테마 (eco-friendly)
colors = ColorPalette(
    primary="#27AE60",      # 초록색
    secondary="#F39C12",    # 주황색
    accent="#16A085",       # 어두운 청록색
)

# 예제 3: 검정/화이트 (고급스러운)
colors = ColorPalette(
    primary="#1A1A1A",      # 검정
    secondary="#808080",    # 회색
    accent="#FFFFFF",       # 흰색
)
"""

# ========================================
# 옵션 2: 타이포그래피 바꾸기
# ========================================

TYPOGRAPHY_EXAMPLES = """
# 폰트 사이즈 바꾸기 (src/design_tokens.py)

from src.design_tokens import Typography

# 큰 타이포그래피 (더 드라마틱한 느낌)
typography = Typography(
    title_size=72,          # 기본: 54pt
    heading_size=44,        # 기본: 32pt
    body_size=22,           # 기본: 18pt
    caption_size=14,        # 기본: 12pt
)

# 작은 타이포그래피 (더 정보 많이 담기)
typography = Typography(
    title_size=40,
    heading_size=24,
    body_size=14,
    caption_size=10,
)
"""

# ========================================
# 옵션 3: 레이아웃 변형 추가하기
# ========================================

LAYOUT_VARIANT_EXAMPLE = """
# src/layouts/builders.py에 새로운 레이아웃 변형 추가

class CoverLayoutModern(LayoutBuilder):
    '''COVER 슬라이드 모던 버전 (좌우 분할)'''
    
    def build(self, slide, source_slide: SourceSlide) -> None:
        # 왼쪽: 로고 영역 (보조색)
        left_shape = slide.shapes.add_shape(
            1,  # RECTANGLE
            Inches(0),
            Inches(0),
            Inches(3),
            Inches(7.5),
        )
        left_shape.fill.solid()
        left_shape.fill.fore_color.rgb = hex_to_rgb(self.tokens.colors.secondary)
        left_shape.line.fill.background()
        
        # 오른쪽: 제목 영역 (주조색)
        right_shape = slide.shapes.add_shape(
            1,
            Inches(3),
            Inches(0),
            Inches(7),
            Inches(7.5),
        )
        right_shape.fill.solid()
        right_shape.fill.fore_color.rgb = hex_to_rgb(self.tokens.colors.primary)
        right_shape.line.fill.background()
        
        # 제목
        title_box = slide.shapes.add_textbox(
            Inches(3.5),
            Inches(2),
            Inches(6),
            Inches(3.5),
        )
        text_frame = title_box.text_frame
        text_frame.word_wrap = True
        p = text_frame.paragraphs[0]
        p.text = source_slide.title
        p.font.size = Pt(48)
        p.font.bold = True
        p.font.color.rgb = RGBColor(255, 255, 255)
        p.alignment = PP_ALIGN.CENTER
"""

# ========================================
# 옵션 4: 한 슬라이드만 다른 디자인 적용
# ========================================

CONDITIONAL_DESIGN = """
# src/slide_builder.py의 build() 메서드 수정

def build(self, source_slides, classification, output_path):
    from src.layouts.builders import apply_layout, CoverLayoutModern
    
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    for source_slide in source_slides:
        slide_type = classification.get(source_slide.slide_index, "CONCEPT")
        blank_slide_layout = prs.slide_layouts[6]
        slide = prs.slides.add_slide(blank_slide_layout)
        
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(255, 255, 255)
        
        # COVER 슬라이드는 모던 버전 사용
        if slide_type == "COVER":
            builder = CoverLayoutModern(prs, self.tokens)
            builder.build(slide, source_slide)
        else:
            apply_layout(slide, prs, self.tokens, source_slide, slide_type)
    
    prs.save(output_path)
"""

# ========================================
# 옵션 5: 여러 변형 중 랜덤 선택
# ========================================

RANDOM_VARIANT = """
# src/layouts/builders.py

import random

class ConceptLayoutVariant:
    '''CONCEPT 슬라이드의 여러 변형'''
    
    VARIANTS = ["minimal", "bordered", "colored"]
    
    @staticmethod
    def get_variant():
        # 매번 같은 변형을 사용하려면 고정값 사용
        # return "minimal"
        
        # 랜덤하게 선택
        return random.choice(ConceptLayoutVariant.VARIANTS)
"""

# ========================================
# 옵션 6: 여백(Spacing) 변경
# ========================================

SPACING_EXAMPLES = """
# src/design_tokens.py

from src.design_tokens import Spacing

# 여유로운 여백 (프리미엄 느낌)
spacing = Spacing(
    margin_xl=64,   # 기본: 48pt
    margin_lg=40,   # 기본: 32pt
    margin_md=28,   # 기본: 24pt
    margin_sm=20,   # 기본: 16pt
    margin_xs=12,   # 기본: 8pt
    padding_lg=48,
    padding_md=32,
    padding_sm=20,
)

# 촘촘한 여백 (정보량 많음)
spacing = Spacing(
    margin_xl=24,
    margin_lg=16,
    margin_md=12,
    margin_sm=8,
    margin_xs=4,
    padding_lg=20,
    padding_md=16,
    padding_sm=8,
)
"""

# ========================================
# 실제 사용 예제
# ========================================

PRACTICAL_EXAMPLE = """
# 웹에서 변경된 디자인을 테스트하려면:

1. src/design_tokens.py 수정
2. 저장
3. 웹 서버 재시작 (Ctrl+C 후 다시 실행)
4. 브라우저 새로고침
5. 파일 업로드하여 테스트

# 또는 CLI에서:

PYTHONPATH=/Users/danny/Desktop/PPT초안어플:$PYTHONPATH python3 mvp/workshop_designer.py \\
    --input mvp/samples/sample_workshop.pptx \\
    --logo mvp/samples/sample_logo.png \\
    --output /tmp/test.pptx
"""

print(__doc__)
