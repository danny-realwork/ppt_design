# CLAUDE.md — Workshop Slide Designer

이 파일은 Claude Code가 이 저장소에서 작업할 때 따라야 할 규칙입니다.

## 프로젝트 한 줄 정의

정리 안 된 워크숍 PPT와 회사 로고를 입력받아, 브랜드 컬러를 반영하고 워크숍 맞춤 레이아웃으로 재구성한 PPT 초안을 출력하는 사내 웹 도구.

## 작업 시작 전 반드시 읽을 문서

순서대로 읽으세요.

1. `docs/PROJECT_SPEC.md` — 아키텍처·서브에이전트·디자인 토큰
2. `docs/ROADMAP.md` — 현재 어떤 Stage에 있는지 확인
3. `docs/MCP_SKILLS.md` — 의존하는 MCP·Skill 목록

## 핵심 원칙

1. **결정론 우선, LLM 최후**: 색상 추출, PPTX 파싱, 레이아웃 매칭은 모두 일반 코드로. LLM은 슬라이드 유형 분류·로고 톤 해석·(옵션) 본문 리라이트에만 사용.
2. **DesignTokens가 단일 진실 공급원**: 모든 컬러·폰트·여백 결정은 `DesignTokens` 객체를 거쳐야 함. 레이아웃 빌더에서 하드코딩된 색상 금지.
3. **강슬 14종 유형 고정** (+ 선택 3종): 핵심 14종은 `COVER, INTRO, AGENDA, NAVIGATOR, SECTION, CONCEPT, CASE, MSG, ACTIVITY-INTRO, ACTIVITY-RULEBOX, ACTIVITY-WORKSHEET, ACTIVITY-SHARE, DISCUSS, BREAK, REFERENCE, WRAP`. 선택 3종: `WHY, RULE, ICEBREAK`. 새 유형 추가는 PR 리뷰 필수.
4. **보존 텍스트 패턴**: 학습용 빈칸 자모(`ㅈㅈ`, `ㅋㄷ` 등), 시각·시간 정보, 참가자 명단, Copyright 푸터는 ContentEditor가 절대 수정하지 않음. 정규식 마스킹 후 전달.
5. **레이아웃은 데이터로 표현 가능해야 함**: 각 레이아웃 빌더는 `(prs, tokens, slide_data) -> slide` 시그니처를 따른다. 사이드 이펙트 없는 순수 함수.
6. **모델 라우팅은 한 곳에서**: 모델 선택은 `src/config/models.py`(또는 동등한 위치)에서만. 비용 변동 시 한 곳만 수정.
7. **프롬프트 캐싱 적극 활용**: 분류 가이드, 14종 유형 정의 같은 고정 컨텍스트는 모두 캐시.
8. **NAVIGATOR 자동 감지**: 같은 어젠다가 N회 반복되면 첫 회 외에는 NAVIGATOR로 라벨링 (현재 섹션 강조 처리).

## 코드 컨벤션

- Python 3.10+, 타입 힌트 필수
- 슬라이드 좌표는 `pptx.util.Inches/Pt/Emu` 사용, 매직 넘버 금지
- 한글 자간·행간 보정은 `src/typography.py` 한 곳에 모음 (Stage 2+)
- 테스트: 신규 레이아웃 추가 시 시각 회귀 테스트(생성된 PPTX의 PDF 변환 후 픽셀 차이) 권장 (Stage 3+)

## 변경 후 검증 절차

```bash
# 1. 레이아웃·빌더 변경 시
python mvp/workshop_designer.py \
    --input mvp/samples/sample_workshop.pptx \
    --logo  mvp/samples/sample_logo.png \
    --output /tmp/test.pptx
# 2. 결과 PPT를 직접 열어 시각 검수
# 3. (Stage 2+) PowerPoint MCP의 export_pdf로 자동 미리보기 캡처
```

## 절대 하지 말 것

- 슬라이드 마다 LLM을 호출하는 N회 호출 패턴 (배치 1회로 묶을 것)
- 디자인 토큰 우회한 직접 색상 지정
- python-pptx의 `slide_layouts` 인덱스를 매직 넘버로 사용 (상수화할 것)
- 회사 로고/CI 가이드를 git에 커밋 (테스트 더미만 가능)

## 서브에이전트 호출 규칙 (Stage 3+)

`.claude/agents/` 아래 정의된 서브에이전트는 **Orchestrator**가 호출합니다. 다른 에이전트끼리 직접 호출 금지. 모든 에이전트는 JSON 스키마로 입출력 검증.
