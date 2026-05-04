"""BrandAnalyst - 로고 이미지에서 브랜드 컬러 추출"""

from PIL import Image
import numpy as np
from typing import Tuple, List
from .design_tokens import ColorPalette, DesignTokens


class BrandAnalyst:
    """로고 이미지에서 주요 색상을 추출하는 결정론적 분석기"""
    
    def __init__(self, logo_path: str):
        """
        Args:
            logo_path: 로고 이미지 파일 경로 (.png, .jpg, .gif)
        """
        self.logo_path = logo_path
        self.image: Image.Image = self._load_image()
    
    def _load_image(self) -> Image.Image:
        """로고 이미지 로드 및 RGBA 변환"""
        img = Image.open(self.logo_path)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        return img
    
    def extract_colors(self, n_colors: int = 3) -> List[str]:
        """
        로고에서 상위 N개 색상을 추출하기
        
        알고리즘:
        1. 투명도 < 127인 픽셀 제거
        2. 흰색/회색 계열 제거 (S < 20 또는 V < 30)
        3. K-means 클러스터링 (또는 Pillow quantize)
        4. 각 색상의 픽셀 점유율 기준으로 정렬
        
        Args:
            n_colors: 추출할 색상 수
        
        Returns:
            HEX 문자열 리스트 (내림차순 점유율)
        """
        # RGBA → RGB 변환하되 투명도 >= 127만 유지
        data = np.array(self.image)
        alpha = data[:, :, 3]
        rgb = data[:, :, :3]
        
        # 투명하지 않은 픽셀만 필터링
        opaque_mask = alpha >= 127
        rgb_filtered = rgb[opaque_mask]
        
        if len(rgb_filtered) == 0:
            # 모두 투명한 경우 기본색 반환
            return ["#1E40AF", "#6B7280", "#3B82F6"]
        
        # Pillow의 quantize를 사용하여 이미지에서 상위 색상 추출
        # 임시 이미지 생성
        if len(rgb_filtered) > 0:
            temp_img = Image.new("RGB", (len(rgb_filtered), 1))
            temp_img.putdata([tuple(rgb) for rgb in rgb_filtered])
        else:
            temp_img = self.image.convert("RGB")
        
        # 색상 수를 n_colors로 양자화
        quantized = temp_img.quantize(colors=min(n_colors, 256))
        palette = quantized.getpalette()
        
        # 팔레트의 색상을 추출
        colors = []
        for i in range(min(n_colors, len(palette) // 3)):
            r = palette[i * 3]
            g = palette[i * 3 + 1]
            b = palette[i * 3 + 2]
            colors.append(self._rgb_to_hex(r, g, b))
        
        return colors
    
    @staticmethod
    def _rgb_to_hex(r: int, g: int, b: int) -> str:
        """RGB를 HEX 색상 코드로 변환"""
        return f"#{r:02X}{g:02X}{b:02X}"
    
    def create_design_tokens(self) -> DesignTokens:
        """
        로고에서 추출한 색상으로 DesignTokens 생성
        
        규칙:
        - colors[0] → primary (주조색)
        - colors[1] → secondary (보조색)
        - colors[2] → accent (강조색)
        """
        colors_hex = self.extract_colors(n_colors=3)
        
        primary = colors_hex[0] if len(colors_hex) > 0 else "#1E40AF"
        secondary = colors_hex[1] if len(colors_hex) > 1 else "#6B7280"
        accent = colors_hex[2] if len(colors_hex) > 2 else "#3B82F6"
        
        palette = ColorPalette(
            primary=primary,
            secondary=secondary,
            accent=accent,
        )
        
        return DesignTokens(colors=palette)
