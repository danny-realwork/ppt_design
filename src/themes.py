"""색상 테마 프리셋 - 미리 정의된 디자인 테마"""

from .design_tokens import ColorPalette, Typography, Spacing, DesignTokens


class ColorThemes:
    """미리 정의된 색상 테마"""
    
    # 파란색 테마 (기본)
    BLUE = ColorPalette(
        primary="#1E40AF",
        secondary="#6B7280",
        accent="#3B82F6",
    )
    
    # 초록색 테마 (eco-friendly)
    GREEN = ColorPalette(
        primary="#059669",
        secondary="#F59E0B",
        accent="#10B981",
    )
    
    # 빨간색 테마 (에너지)
    RED = ColorPalette(
        primary="#DC2626",
        secondary="#6B7280",
        accent="#F87171",
    )
    
    # 보라색 테마 (프리미엄)
    PURPLE = ColorPalette(
        primary="#7C3AED",
        secondary="#EC4899",
        accent="#A78BFA",
    )
    
    # 검정색 테마 (고급스러움)
    BLACK = ColorPalette(
        primary="#1F2937",
        secondary="#6B7280",
        accent="#F3F4F6",
    )
    
    # 주황색 테마 (따뜻함)
    ORANGE = ColorPalette(
        primary="#EA580C",
        secondary="#FBBF24",
        accent="#FB923C",
    )
    
    # 청록색 테마 (현대적)
    TEAL = ColorPalette(
        primary="#0891B2",
        secondary="#06B6D4",
        accent="#14B8A6",
    )


class TypographyThemes:
    """미리 정의된 타이포그래피 테마"""
    
    # 표준 (기본)
    STANDARD = Typography(
        title_size=54,
        heading_size=32,
        body_size=18,
        caption_size=12,
    )
    
    # 큰 타이포 (드라마틱)
    LARGE = Typography(
        title_size=72,
        heading_size=44,
        body_size=22,
        caption_size=14,
    )
    
    # 작은 타이포 (정보 많음)
    SMALL = Typography(
        title_size=40,
        heading_size=24,
        body_size=14,
        caption_size=10,
    )


class SpacingThemes:
    """미리 정의된 여백 테마"""
    
    # 표준 (기본)
    STANDARD = Spacing(
        margin_xl=48,
        margin_lg=32,
        margin_md=24,
        margin_sm=16,
        margin_xs=8,
        padding_lg=40,
        padding_md=24,
        padding_sm=16,
    )
    
    # 여유로운 (프리미엄 느낌)
    GENEROUS = Spacing(
        margin_xl=64,
        margin_lg=40,
        margin_md=28,
        margin_sm=20,
        margin_xs=12,
        padding_lg=48,
        padding_md=32,
        padding_sm=20,
    )
    
    # 촘촘한 (정보 집약)
    COMPACT = Spacing(
        margin_xl=24,
        margin_lg=16,
        margin_md=12,
        margin_sm=8,
        margin_xs=4,
        padding_lg=20,
        padding_md=16,
        padding_sm=8,
    )


def create_theme(
    color_name: str = "BLUE",
    typography_name: str = "STANDARD",
    spacing_name: str = "STANDARD",
) -> DesignTokens:
    """
    이름으로 미리 정의된 테마 조합을 생성합니다.
    
    Args:
        color_name: 색상 테마 (BLUE, GREEN, RED, PURPLE, BLACK, ORANGE, TEAL)
        typography_name: 타이포 테마 (STANDARD, LARGE, SMALL)
        spacing_name: 여백 테마 (STANDARD, GENEROUS, COMPACT)
    
    Returns:
        DesignTokens 인스턴스
    
    Examples:
        >>> tokens = create_theme("GREEN", "LARGE", "GENEROUS")
        >>> tokens = create_theme("PURPLE")  # 나머지는 기본값
    """
    
    colors = getattr(ColorThemes, color_name, ColorThemes.BLUE)
    typography = getattr(TypographyThemes, typography_name, TypographyThemes.STANDARD)
    spacing = getattr(SpacingThemes, spacing_name, SpacingThemes.STANDARD)
    
    return DesignTokens(
        colors=colors,
        typography=typography,
        spacing=spacing,
    )


# 쉬운 이름으로 테마 정의
THEMES = {
    "blue": lambda: create_theme("BLUE"),
    "green": lambda: create_theme("GREEN"),
    "red": lambda: create_theme("RED"),
    "purple": lambda: create_theme("PURPLE"),
    "black": lambda: create_theme("BLACK"),
    "orange": lambda: create_theme("ORANGE"),
    "teal": lambda: create_theme("TEAL"),
    
    # 조합된 프리셋
    "premium": lambda: create_theme("PURPLE", "LARGE", "GENEROUS"),
    "eco": lambda: create_theme("GREEN", "STANDARD", "GENEROUS"),
    "corporate": lambda: create_theme("BLACK", "STANDARD", "STANDARD"),
    "modern": lambda: create_theme("TEAL", "LARGE", "GENEROUS"),
    "energetic": lambda: create_theme("RED", "LARGE", "COMPACT"),
}


def list_themes() -> None:
    """사용 가능한 모든 테마 출력"""
    print("사용 가능한 테마:")
    print("\n[색상 테마]")
    for name in dir(ColorThemes):
        if not name.startswith("_"):
            print(f"  - {name}")
    
    print("\n[타이포그래피 테마]")
    for name in dir(TypographyThemes):
        if not name.startswith("_"):
            print(f"  - {name}")
    
    print("\n[여백 테마]")
    for name in dir(SpacingThemes):
        if not name.startswith("_"):
            print(f"  - {name}")
    
    print("\n[프리셋 조합]")
    for name in THEMES.keys():
        print(f"  - {name}")


if __name__ == "__main__":
    list_themes()
