#!/usr/bin/env python3
"""
샘플 PPT와 로고 생성 스크립트
Stage 0 MVP 테스트용 샘플 데이터를 자동으로 생성합니다.
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from PIL import Image, ImageDraw
import sys
from pathlib import Path


def create_sample_pptx(output_path: str) -> None:
    """샘플 워크숍 PPT 생성"""
    
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # 샘플 슬라이드 정의
    slides_data = [
        {
            "title": "워크숍: 효과적인 커뮤니케이션",
            "subtitle": "2024년 상반기 직원 교육",
            "content": "",
            "type": "cover",
        },
        {
            "title": "일정 (Agenda)",
            "subtitle": "",
            "content": "• 09:00 ~ 09:30 - 오프닝 & 소개\n• 09:30 ~ 10:30 - 모듈 1: 경청의 기술\n• 10:30 ~ 10:45 - 휴식\n• 10:45 ~ 11:45 - 모듈 2: 효과적 피드백\n• 11:45 ~ 12:00 - Q&A & 마무리",
            "type": "agenda",
        },
        {
            "title": "경청의 기술 (CONCEPT)",
            "subtitle": "",
            "content": "효과적인 커뮤니케이션의 첫 단계는 상대방의 말을 주의 깊게 듣는 것입니다.\n\n주요 포인트:\n• 눈 맞춤 유지\n• 중단하지 않기\n• 공감적 반응 보이기\n• 확인 질문하기\n\n경청은 단순히 귀로 듣는 것이 아니라, 마음으로 이해하는 과정입니다.",
            "type": "concept",
        },
        {
            "title": "활동: 페어 인터뷰",
            "subtitle": "",
            "content": "짝과 함께 5분씩 돌아가며 인터뷰를 진행합니다.\n\n질문:\n• 최근 가장 기억에 남는 경험은?\n• 그 경험에서 배운 점은?\n• 향후 적용할 수 있는 것은?\n\n진행 시간: 10분\n공유 방식: 자발적 발표 (1~2분)",
            "type": "activity",
        },
        {
            "title": "효과적 피드백 (CONCEPT)",
            "subtitle": "",
            "content": "피드백은 상대방의 성장을 돕는 선물입니다.\n\n효과적 피드백의 3가지 요소:\n1. 구체성 - '좋다' X, '상세한 설명으로 팀이 이해했다' O\n2. 시기성 - ㅈㅈ 시간 내에 전달\n3. 건설성 - 개선 방향을 함께 제시\n\n좋은 피드백은 관계를 강화하고 신뢰를 쌓습니다.",
            "type": "concept",
        },
        {
            "title": "토론: 피드백 실제 사례",
            "subtitle": "",
            "content": "다음 상황에서 어떻게 피드백을 주시겠습니까?\n\n상황: 팀원이 중요한 회의에서 제대로 준비하지 않은 것 같습니다.\n\n1. 즉시 지적할까요? 나중에 시간을 내서 말할까요?\n2. 단점만 지적할까요? 긍정적 측면도 함께 언급할까요?\n3. 팀 앞에서 말할까요? 일대일로 말할까요?",
            "type": "concept",
        },
    ]
    
    # 슬라이드 추가
    for slide_data in slides_data:
        blank_layout = prs.slide_layouts[6]  # Blank
        slide = prs.slides.add_slide(blank_layout)
        
        # 배경 (흰색)
        background = slide.background
        fill = background.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor(255, 255, 255)
        
        # 제목
        if slide_data["title"]:
            title_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(0.4), Inches(9), Inches(0.8)
            )
            tf = title_box.text_frame
            p = tf.paragraphs[0]
            p.text = slide_data["title"]
            p.font.size = Pt(40)
            p.font.bold = True
            p.font.color.rgb = RGBColor(30, 64, 175)  # 파랑
        
        # 부제목
        if slide_data["subtitle"]:
            subtitle_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(1.3), Inches(9), Inches(0.5)
            )
            tf = subtitle_box.text_frame
            p = tf.paragraphs[0]
            p.text = slide_data["subtitle"]
            p.font.size = Pt(20)
            p.font.color.rgb = RGBColor(100, 100, 100)
        
        # 본문
        if slide_data["content"]:
            body_box = slide.shapes.add_textbox(
                Inches(0.75), Inches(1.8), Inches(8.5), Inches(5)
            )
            tf = body_box.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.text = slide_data["content"]
            p.font.size = Pt(16)
            p.font.color.rgb = RGBColor(0, 0, 0)
            p.space_before = Pt(4)
            p.space_after = Pt(4)
    
    prs.save(output_path)
    print(f"✓ 샘플 PPT 생성: {output_path}")


def create_sample_logo(output_path: str) -> None:
    """샘플 로고 생성 (원형 배지 형태)"""
    
    # 300x300 이미지 생성
    size = 300
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    
    # 파란색 원형 배경
    margin = 10
    draw.ellipse(
        [(margin, margin), (size - margin, size - margin)],
        fill=(30, 64, 175, 255),  # RGB 파랑
        outline=(100, 100, 100, 255),
        width=3,
    )
    
    # 흰색 텍스트 "CS" (회사 약자)
    text = "CS"
    bbox = draw.textbbox((0, 0), text, font=None)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2
    draw.text((x, y), text, fill=(255, 255, 255, 255), font=None)
    
    img.save(output_path)
    print(f"✓ 샘플 로고 생성: {output_path}")


def main():
    """메인 함수"""
    
    sample_dir = Path(__file__).parent / "samples"
    sample_dir.mkdir(exist_ok=True)
    
    pptx_path = sample_dir / "sample_workshop.pptx"
    logo_path = sample_dir / "sample_logo.png"
    
    print("=" * 60)
    print("샘플 데이터 생성")
    print("=" * 60)
    
    create_sample_pptx(str(pptx_path))
    create_sample_logo(str(logo_path))
    
    print("\n✓ 완료!")
    print(f"\n테스트 명령어:")
    print(f"  python workshop_designer.py \\")
    print(f"    --input {pptx_path} \\")
    print(f"    --logo {logo_path} \\")
    print(f"    --output /tmp/output.pptx")


if __name__ == "__main__":
    main()
