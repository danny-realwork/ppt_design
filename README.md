# Workshop Slide Designer

> 정리 안 된 워크숍 PPT + 회사 로고 → 브랜드 컬러와 워크숍 맞춤 레이아웃이 적용된 정돈된 PPT 초안.

## 이 저장소는 무엇인가

Claude Code에서 본 프로젝트를 시작하기 위한 **기획·설계 문서 묶음**입니다. 코드는 아직 들어있지 않으며, Stage 0 MVP부터 단계적으로 구현해 나갑니다.

## 문서 구조

| 파일 | 용도 |
|---|---|
| [`CLAUDE.md`](CLAUDE.md) | Claude Code가 이 저장소에서 따라야 할 규칙 |
| [`docs/PROJECT_SPEC.md`](docs/PROJECT_SPEC.md) | 전체 아키텍처·서브에이전트 구조·디자인 토큰 명세 |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Stage 0~5 단계별 구현 계획 |
| [`docs/MCP_SKILLS.md`](docs/MCP_SKILLS.md) | 권장 MCP 서버 및 사내 커스텀 Skill 설계 |
| [`.claude/agents/`](.claude/agents/) | Stage 3+에서 사용할 7개 서브에이전트 정의 |

## 어디서부터 시작하나

1. `CLAUDE.md`를 먼저 읽어 작업 원칙 숙지
2. `docs/PROJECT_SPEC.md`로 전체 그림 파악
3. `docs/ROADMAP.md`의 **Stage 0**을 첫 작업 단위로 진행
4. Claude Code에서 이 저장소를 열면 위 문서를 자동으로 컨텍스트로 사용

## 현재 진행 단계

**Stage 0 MVP 완료!** ✓

다음 작업: Stage 1 (LLM 분류기 도입)을 준비합니다.

## Stage 0 구현 내역

### 완료된 모듈

| 모듈 | 역할 | 상태 |
|---|---|---|
| **BrandAnalyst** | 로고에서 브랜드 컬러 추출 | ✓ 완료 |
| **ContentExtractor** | PPTX 파싱 및 구조화 | ✓ 완료 |
| **WorkshopClassifier** | 룰 기반 슬라이드 분류 (LLM 없음) | ✓ 완료 |
| **DesignTokens** | 색상/타이포/여백 토큰 | ✓ 완료 |
| **Layout Builders** | 4종 슬라이드 레이아웃 | ✓ 완료 |
| **SlideBuilder** | 최종 PPTX 생성 | ✓ 완료 |
| **CLI** | `workshop_designer.py` 진입점 | ✓ 완료 |

### 빠른 시작

#### 1. 샘플 데이터 생성
```bash
cd /Users/danny/Desktop/PPT초안어플
python3 mvp/generate_samples.py
```

#### 2. 변환 실행
```bash
PYTHONPATH=/Users/danny/Desktop/PPT초안어플:$PYTHONPATH python3 mvp/workshop_designer.py \
  --input mvp/samples/sample_workshop.pptx \
  --logo mvp/samples/sample_logo.png \
  --output output.pptx
```

#### 3. 결과 확인
생성된 `output.pptx`를 PowerPoint/Keynote에서 열어 확인합니다.

### 처리 파이프라인

```
원본 PPT + 로고 이미지
    │
    ├─→ [1] BrandAnalyst: 로고에서 컬러 추출
    │
    ├─→ [2] ContentExtractor: PPT 파싱
    │
    ├─→ [3] WorkshopClassifier: 슬라이드 분류
    │   (COVER, AGENDA, CONCEPT, ACTIVITY)
    │
    ├─→ [4] SlideBuilder: 레이아웃 적용 및 PPTX 생성
    │
    └─→ 재디자인된 PPT 출력
```

### Stage 0 기준

| 기준 | 상태 |
|---|---|
| CLI 한 줄 동작 | ✓ 완료 |
| 결과 PPTX 유효성 | ✓ 완료 |
| 슬라이드 수 보존 | ✓ 완료 |
| LLM 호출 0회 | ✓ 완료 |

## 프로젝트 구조

```
PPT초안어플/
├── CLAUDE.md                      # 작업 규칙 (필독)
├── README.md                      # 이 파일
├── pyproject.toml                 # 패키지 설정
│
├── docs/                          # 프로젝트 문서
│   ├── PROJECT_SPEC.md           # 전체 사양
│   ├── ROADMAP.md                # Stage별 계획
│   └── MCP_SKILLS.md             # MCP 및 Skill 설계
│
├── src/                           # 핵심 모듈
│   ├── design_tokens.py          # 디자인 토큰 (색상, 타이포)
│   ├── brand_analyst.py          # 로고 분석 & 컬러 추출
│   ├── content_extractor.py      # PPTX 파싱
│   ├── classifier.py             # 슬라이드 분류 (룰 기반)
│   ├── slide_builder.py          # PPTX 생성
│   └── layouts/
│       ├── __init__.py
│       └── builders.py           # 레이아웃 빌더 (4종)
│
├── mvp/                           # Stage 0 MVP
│   ├── workshop_designer.py      # CLI 진입점
│   ├── generate_samples.py       # 샘플 생성기
│   └── samples/                  # 테스트 샘플
│       ├── sample_workshop.pptx  # 6개 슬라이드 샘플
│       └── sample_logo.png       # 샘플 로고
│
└── claude/                        # 서브에이전트 정의 (Stage 3+)
    └── agents/                    # 7개 에이전트 마크다운
```
