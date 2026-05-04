"""Design Tokens - 모든 색상, 폰트, 여백 결정의 단일 진실 공급원"""

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
import json


@dataclass
class ColorPalette:
    """브랜드 색상 팔레트"""
    primary: str  # 주조색 (로고에서 추출)
    secondary: str  # 보조색 (기본값: 회색)
    accent: str  # 강조색 (기본값: 파랑)
    background: str = "#FFFFFF"
    text_primary: str = "#000000"
    text_secondary: str = "#666666"
    border: str = "#E0E0E0"
    
    def to_dict(self) -> Dict[str, str]:
        return asdict(self)


@dataclass
class Typography:
    """한글 타이포그래피"""
    title_size: int = 54  # Pt
    heading_size: int = 32  # Pt
    body_size: int = 18  # Pt
    caption_size: int = 12  # Pt
    
    font_name: str = "Noto Sans KR"
    title_weight: str = "Bold"
    heading_weight: str = "SemiBold"
    body_weight: str = "Regular"
    caption_weight: str = "Regular"


@dataclass
class Spacing:
    """일관된 여백"""
    margin_xl: int = 48  # Pt
    margin_lg: int = 32  # Pt
    margin_md: int = 24  # Pt
    margin_sm: int = 16  # Pt
    margin_xs: int = 8   # Pt
    
    padding_lg: int = 40  # Pt
    padding_md: int = 24  # Pt
    padding_sm: int = 16  # Pt


class DesignTokens:
    """전체 디자인 토큰 통합 클래스"""
    
    def __init__(
        self,
        colors: Optional[ColorPalette] = None,
        typography: Optional[Typography] = None,
        spacing: Optional[Spacing] = None,
    ):
        self.colors = colors or ColorPalette(
            primary="#1E40AF",  # 기본 파랑
            secondary="#6B7280",  # 회색
            accent="#3B82F6",  # 밝은 파랑
        )
        self.typography = typography or Typography()
        self.spacing = spacing or Spacing()
    
    def to_dict(self) -> Dict[str, Any]:
        """JSON 직렬화 가능한 딕셔너리로 변환"""
        return {
            "colors": self.colors.to_dict(),
            "typography": asdict(self.typography),
            "spacing": asdict(self.spacing),
        }
    
    def to_json(self, filepath: str) -> None:
        """JSON 파일로 저장"""
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
    
    @classmethod
    def from_json(cls, filepath: str) -> "DesignTokens":
        """JSON 파일에서 로드"""
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        colors = ColorPalette(**data.get("colors", {}))
        typography = Typography(**data.get("typography", {}))
        spacing = Spacing(**data.get("spacing", {}))
        
        return cls(colors=colors, typography=typography, spacing=spacing)
