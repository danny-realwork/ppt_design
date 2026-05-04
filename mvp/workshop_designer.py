#!/usr/bin/env python3
"""
Workshop Slide Designer - Stage 0 MVP
정리 안 된 워크숍 PPT + 회사 로고 → 브랜드 컬러와 워크숍 맞춤 레이아웃이 적용된 정돈된 PPT 초안

사용법:
    python workshop_designer.py --input sample.pptx --logo logo.png --output output.pptx
"""

import click
import sys
from pathlib import Path

# src 폴더를 파이썬 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

from src.brand_analyst import BrandAnalyst
from src.content_extractor import ContentExtractor
from src.classifier import classify_workshop_ppt
from src.slide_builder import SlideBuilder
from src.design_tokens import DesignTokens


@click.command()
@click.option(
    "--input",
    "-i",
    type=click.Path(exists=True),
    required=True,
    help="원본 워크숍 PPT 파일 경로",
)
@click.option(
    "--logo",
    "-l",
    type=click.Path(exists=True),
    required=True,
    help="회사 로고 이미지 파일 경로 (.png, .jpg, .gif)",
)
@click.option(
    "--output",
    "-o",
    type=click.Path(),
    required=True,
    help="출력 PPT 파일 경로",
)
def main(input: str, logo: str, output: str) -> None:
    """
    워크숍 PPT를 브랜드 컬러와 맞춤 레이아웃으로 재디자인합니다.
    
    Examples:
        python workshop_designer.py \\
            --input samples/workshop.pptx \\
            --logo samples/logo.png \\
            --output output.pptx
    """
    click.echo("=" * 60)
    click.echo("Workshop Slide Designer - Stage 0 MVP")
    click.echo("=" * 60)
    
    try:
        # Phase 1: 로고에서 브랜드 토큰 추출
        click.echo(f"\n[1/4] 로고 분석 중... {logo}")
        brand_analyst = BrandAnalyst(logo)
        tokens = brand_analyst.create_design_tokens()
        click.echo(f"  ✓ 주조색: {tokens.colors.primary}")
        click.echo(f"  ✓ 보조색: {tokens.colors.secondary}")
        click.echo(f"  ✓ 강조색: {tokens.colors.accent}")
        
        # Phase 2: 원본 PPT 파싱
        click.echo(f"\n[2/4] PPT 파싱 중... {input}")
        extractor = ContentExtractor(input)
        source_slides = extractor.extract_all_slides()
        click.echo(f"  ✓ 슬라이드 {len(source_slides)}개 추출 완료")
        
        # Phase 3: 슬라이드 분류
        click.echo(f"\n[3/4] 슬라이드 분류 중...")
        classification = classify_workshop_ppt(source_slides)
        
        # 분류 결과 요약
        type_count = {}
        for slide_type in classification.values():
            type_count[slide_type] = type_count.get(slide_type, 0) + 1
        
        for slide_type, count in type_count.items():
            click.echo(f"  ✓ {slide_type}: {count}개")
        
        # Phase 4: 슬라이드 빌드
        click.echo(f"\n[4/4] PPTX 생성 중... {output}")
        builder = SlideBuilder(tokens, logo_path=logo)
        builder.build(source_slides, classification, output)
        
        click.echo("\n" + "=" * 60)
        click.echo("✓ 완료!")
        click.echo("=" * 60)
        
    except FileNotFoundError as e:
        click.echo(f"\n✗ 파일 오류: {e}", err=True)
        sys.exit(1)
    except Exception as e:
        click.echo(f"\n✗ 오류 발생: {e}", err=True)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
