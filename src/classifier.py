"""Classifier - 룰 기반 슬라이드 유형 분류 (Stage 0: LLM 없음)"""

from typing import List, Dict, Literal
from .content_extractor import SourceSlide


SlideType = Literal["COVER", "AGENDA", "CONCEPT", "ACTIVITY"]


class WorkshopClassifier:
    """
    워크숍 PPT 슬라이드를 4가지 유형으로 분류하는 결정론적 분류기.
    
    Stage 0 MVP에서는 간단한 휴리스틱만 사용.
    - COVER: 제목이 매우 짧고 텍스트가 적음
    - AGENDA: "일정", "목차", "내용", "flow", "timeline" 같은 키워드 또는 구조적 리스트
    - CONCEPT: 긴 본문, 다단 구조
    - ACTIVITY: "활동", "워크숍", "토론", "작성", "실습" 키워드 또는 학습 빈칸 자모
    """
    
    # 분류 키워드
    AGENDA_KEYWORDS = {"일정", "목차", "내용", "flow", "agenda", "timeline", "schedule", "outline"}
    ACTIVITY_KEYWORDS = {
        "활동", "워크숍", "토론", "작성", "실습", "연습",
        "activity", "discussion", "workshop", "exercise",
        "practice", "brainstorm",
    }
    CONCEPT_KEYWORDS = {"개념", "이론", "배경", "설명", "이해", "학습"}
    
    # 학습용 빈칸 자모 (ㄱ-ㅎ, ㅏ-ㅣ)
    BLANK_MOUMS = {"ㅈㅈ", "ㅋㄷ", "ㅂㄷ", "ㅅㅇ", "ㅇㅇ", "ㅎㅎ", "ㅋㅋ", "ㅁㅁ"}
    
    def classify_slides(self, slides: List[SourceSlide]) -> Dict[int, SlideType]:
        """
        슬라이드 목록을 분류하고 딕셔너리로 반환
        
        Returns:
            {slide_index: slide_type}
        """
        classification = {}
        
        for slide in slides:
            slide_type = self._classify_single_slide(slide)
            classification[slide.slide_index] = slide_type
        
        return classification
    
    def _classify_single_slide(self, slide: SourceSlide) -> SlideType:
        """단일 슬라이드 분류"""
        
        # 제목과 본문 텍스트 결합
        all_text = " ".join([
            slide.title.lower(),
            slide.subtitle.lower(),
        ])
        
        # 도형의 모든 텍스트도 포함
        for shape in slide.shapes:
            all_text += " " + shape.text.lower()
        
        # 1. COVER 판정: 제목이 짧고 본문이 거의 없음
        if self._is_cover(slide):
            return "COVER"
        
        # 2. AGENDA 판정: 일정/목차 관련 키워드
        if self._has_any_keyword(all_text, self.AGENDA_KEYWORDS):
            return "AGENDA"
        
        # 3. ACTIVITY 판정: 활동/토론 키워드 또는 학습 빈칸
        if self._has_any_keyword(all_text, self.ACTIVITY_KEYWORDS) or self._has_blank_moums(all_text):
            return "ACTIVITY"
        
        # 4. CONCEPT: 기본값 (가장 일반적)
        return "CONCEPT"
    
    @staticmethod
    def _is_cover(slide: SourceSlide) -> bool:
        """
        COVER 슬라이드 판정 기준:
        - 제목이 20자 이하 (한글 기준)
        - 본문 텍스트가 100자 이하
        - 이미지가 있음 (로고 또는 배경)
        """
        title_len = len(slide.title)
        subtitle_len = len(slide.subtitle)
        
        # 타이틀 짧음
        if title_len > 40:
            return False
        
        # 본문 텍스트가 적음
        body_text = " ".join([shape.text for shape in slide.shapes])
        if len(body_text) > 150:
            return False
        
        # 이미지가 있으면 COVER일 가능성 ↑
        has_image = any(shape.shape_type == "picture" for shape in slide.shapes)
        
        return has_image or (title_len > 0 and subtitle_len == 0 and len(body_text) < 50)
    
    @staticmethod
    def _has_any_keyword(text: str, keywords: set) -> bool:
        """텍스트에 키워드 중 하나라도 포함되는지 확인"""
        return any(keyword in text for keyword in keywords)
    
    @staticmethod
    def _has_blank_moums(text: str) -> bool:
        """학습용 빈칸 자모가 포함되는지 확인"""
        return any(moum in text for moum in WorkshopClassifier.BLANK_MOUMS)


def classify_workshop_ppt(slides: List[SourceSlide]) -> Dict[int, SlideType]:
    """편의 함수: 슬라이드 분류"""
    classifier = WorkshopClassifier()
    return classifier.classify_slides(slides)
