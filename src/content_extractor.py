"""ContentExtractor - PPTX 파일 파싱 및 구조화"""

from pptx import Presentation
from pptx.util import Pt
from typing import List, Optional, Dict, Any
from dataclasses import dataclass, asdict
import json


@dataclass
class Paragraph:
    """슬라이드 내 단락"""
    text: str
    level: int = 0  # 들여쓰기 레벨
    is_bold: bool = False
    is_italic: bool = False


@dataclass
class Shape:
    """슬라이드의 도형/텍스트박스"""
    shape_type: str  # "text_box", "picture", "table", etc.
    text: str = ""
    paragraphs: List[Paragraph] = None
    
    def __post_init__(self):
        if self.paragraphs is None:
            self.paragraphs = []


@dataclass
class SourceSlide:
    """원본 PPTX의 단일 슬라이드 구조"""
    slide_index: int
    title: str = ""
    subtitle: str = ""
    shapes: List[Shape] = None
    speaker_notes: str = ""
    
    def __post_init__(self):
        if self.shapes is None:
            self.shapes = []
    
    def to_dict(self) -> Dict[str, Any]:
        """JSON 직렬화 가능한 딕셔너리"""
        return {
            "slide_index": self.slide_index,
            "title": self.title,
            "subtitle": self.subtitle,
            "shapes": [
                {
                    "shape_type": s.shape_type,
                    "text": s.text,
                    "paragraphs": [
                        {
                            "text": p.text,
                            "level": p.level,
                            "is_bold": p.is_bold,
                            "is_italic": p.is_italic,
                        }
                        for p in s.paragraphs
                    ],
                }
                for s in self.shapes
            ],
            "speaker_notes": self.speaker_notes,
        }


class ContentExtractor:
    """PPTX 파일을 구조화된 JSON으로 변환"""
    
    def __init__(self, pptx_path: str):
        """
        Args:
            pptx_path: 원본 PPTX 파일 경로
        """
        self.pptx_path = pptx_path
        self.presentation: Presentation = Presentation(pptx_path)
    
    def extract_all_slides(self) -> List[SourceSlide]:
        """전체 슬라이드 추출"""
        slides = []
        for idx, slide in enumerate(self.presentation.slides):
            source_slide = self._extract_slide(idx, slide)
            slides.append(source_slide)
        return slides
    
    def _extract_slide(self, slide_index: int, slide) -> SourceSlide:
        """단일 슬라이드 추출"""
        title = ""
        subtitle = ""
        shapes = []
        speaker_notes = ""
        
        # 슬라이드 내 모든 도형 순회
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                # 제목 또는 부제목 자동 감지
                if hasattr(shape, "is_placeholder") and shape.is_placeholder:
                    placeholder_format = shape.placeholder_format
                    idx = placeholder_format.idx
                    
                    # idx 0 = 제목, idx 1 = 부제목 (일반적 관례)
                    if idx == 0 and not title:
                        title = shape.text
                    elif idx == 1 and not subtitle:
                        subtitle = shape.text
                    else:
                        shapes.append(self._extract_shape(shape))
                else:
                    shapes.append(self._extract_shape(shape))
            elif shape.shape_type == 13:  # MSO_SHAPE_TYPE.PICTURE
                shapes.append(
                    Shape(shape_type="picture", text=f"[Image: {shape.name}]")
                )
        
        # 발표자 노트 추출
        if slide.has_notes_slide:
            notes_frame = slide.notes_slide.notes_text_frame
            speaker_notes = notes_frame.text if notes_frame else ""
        
        return SourceSlide(
            slide_index=slide_index,
            title=title,
            subtitle=subtitle,
            shapes=shapes,
            speaker_notes=speaker_notes,
        )
    
    def _extract_shape(self, shape) -> Shape:
        """도형에서 텍스트 및 포매팅 추출"""
        shape_obj = Shape(shape_type="text_box", text=shape.text)
        
        if hasattr(shape, "text_frame"):
            text_frame = shape.text_frame
            paragraphs = []
            
            for para in text_frame.paragraphs:
                # 단락 텍스트
                para_text = para.text
                
                # 들여쓰기 레벨
                level = para.level or 0
                
                # 볼드/이탤릭 판정 (첫 run 기준)
                is_bold = False
                is_italic = False
                if para.runs:
                    first_run = para.runs[0]
                    is_bold = first_run.font.bold or False
                    is_italic = first_run.font.italic or False
                
                paragraphs.append(
                    Paragraph(
                        text=para_text,
                        level=level,
                        is_bold=is_bold,
                        is_italic=is_italic,
                    )
                )
            
            shape_obj.paragraphs = paragraphs
        
        return shape_obj
    
    def to_json(self, output_path: str) -> None:
        """추출 결과를 JSON 파일로 저장"""
        slides = self.extract_all_slides()
        data = [slide.to_dict() for slide in slides]
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
