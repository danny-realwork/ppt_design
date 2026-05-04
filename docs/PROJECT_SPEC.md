# Workshop Slide Designer — Project Specification

## 1. 한 줄 정의

정리 안 된 워크숍 PPT + 회사 로고 → 브랜드 컬러를 반영하고 워크숍 맞춤 레이아웃으로 재구성한 PPT 초안을 출력하는 사내 웹 도구.

## 2. 핵심 사용자 시나리오

FT(Facilitator/Trainer)가 자유롭게 만든 워크숍 강의안을 업로드하면, 회사 브랜드와 워크숍 흐름에 맞게 정돈된 PPT가 다운로드된다.

**입력**: 정리 전 `.pptx`, 회사 로고, (선택) CI 가이드 PDF, 기업 폰트, 워크숍 메타정보(주제·청중·총 시간)
**출력**: 재디자인된 `.pptx` + 디자인 토큰 JSON + 사용된 마스터 레이아웃 리포트

## 3. 워크숍 PPT 도메인 특성

강의 슬라이드(워크숍 강슬)는 일반 강의안과 달리 **학습·체험 흐름이 정형화**되어 있어 슬라이드 유형이 14종(+선택 3종) 이내로 좁혀진다. 실제 강슬 골든 샘플(`docs/golden_samples.md` 참조) 분석 결과 기반.

```
오프닝부 → 본 모듈(반복) → 클로징부

오프닝부:  COVER → INTRO → AGENDA → (선택: WHY · RULE · ICEBREAK)
본 모듈 반복: NAVIGATOR → SECTION → CONCEPT → CASE → MSG → 
              ACTIVITY-INTRO → ACTIVITY-RULEBOX → ACTIVITY-WORKSHEET → ACTIVITY-SHARE →
              DISCUSS → REFERENCE → BREAK
클로징부:  NAVIGATOR → WRAP
```

이 구조 덕분에 마스터 레이아웃 라이브러리를 14~17개로 한정할 수 있고, 분류기 정확도도 빠르게 90%+ 도달 가능하다.

## 4. 슬라이드 유형 (14종 + 선택 3종)

### 4-1. 핵심 14종

| 코드 | 유형 | 강슬 내 역할 | 디자인 강조 |
|---|---|---|---|
| `COVER` | 표지 | 첫인상·브랜드 | 로고·주조색 풀블리드 |
| `INTRO` | 강사 소개 | 신뢰 형성 | 사진 + 약력 3줄 |
| `AGENDA` | 전체 어젠다 | 일정 안내 (1회) | 가로 타임라인 또는 N-칼럼 |
| `NAVIGATOR` | 진행률 표시 | 섹션 전환 시 어젠다 재등장, **현재 섹션 강조** | AGENDA와 동일 골격 + 비활성 섹션 디머 처리 |
| `SECTION` | 섹션 디바이더(별도 표지) | 새 섹션 진입 | 보조색 풀블리드 |
| `CONCEPT` | 개념/이론 | 학습 | 1단/2단 본문 |
| `CASE` | 연구·사례 인용 | 학습 적용 | 인용 + 출처 + 통계 |
| `MSG` | 핵심 메시지 한 줄 | 임팩트 | 빅 타이포 |
| `ACTIVITY-INTRO` | 활동 도입 | 활동 시작 알림 | 활동명 + 큰 일러스트/아이콘 |
| `ACTIVITY-RULEBOX` | 활동 룰 | 진행 방식 안내 | 번호 매기기 + 충분한 행간 |
| `ACTIVITY-WORKSHEET` | 활동 작성지 | 개인/조별 작성 | 질문 + 빈 칸·표 |
| `ACTIVITY-SHARE` | 결과 공유 안내 | 단톡방·전체 발표 안내 | 채널명 + 액션 |
| `DISCUSS` | 토론 질문 | 사고 유도 | 질문 1~3개 강조 |
| `BREAK` | 휴식 안내 | 휴식 시각 알림 | 시각만 큼지막하게 |
| `REFERENCE` | 참조 자료 | 진단표·업무흐름 예시 | 표·다이어그램 중심 |
| `WRAP` | 회고·소감·Q&A | 마무리 | 1~3 포인트 + 로고 + Copyright |

(주: 14종이라 했지만 표상으로는 16개 항목 — `ACTIVITY-*` 4개를 한 패밀리로 보고 14패밀리 ≒ 16세부 유형으로 카운트.)

### 4-2. 선택 3종 (회사·강사에 따라 등장)

| 코드 | 유형 | 비고 |
|---|---|---|
| `WHY` | 워크숍 목적 한 줄 | 별도 슬라이드로 등장하기도, CONCEPT에 통합되기도 함 |
| `RULE` | 그라운드 룰 | 운영 스타일에 따라 |
| `ICEBREAK` | 별도 아이스브레이커 | DISCUSS·ACTIVITY와 결합되어 등장하는 경우 많음 |

### 4-3. 우선 구현 변형

`ACTIVITY` 패밀리(4종)와 `NAVIGATOR`는 강슬 정체성 슬라이드이므로 마스터 변형을 우선 확보한다.

- `ACTIVITY-RULEBOX`: 룰 4~7개 / 룰 8개 이상(2단 분할)
- `ACTIVITY-WORKSHEET`: 개인 작성용 / 조별 작성용 / 우선순위 정렬용
- `NAVIGATOR`: 가로 타임라인형 / 3-칼럼형 / 좌측 사이드바형

### 4-4. 보존이 필요한 텍스트 패턴

분류·리라이트 단계에서 **절대 변경하지 말 것**:

- 의도적 빈칸 채우기 자모 (`ㅈㅈ의 법칙`, `ㅈㅊ시킬 수 있는`, `ㅋㄷㅋㄷ대화카드`) — 학습 의도 파괴 방지
- 시각·시간 정보 (`Break Time ~ 2:42`, `5초 안에`, `1시 10분에 시작`) — 워크숍 운영 정보
- 참가자/팀 명단 — 개인정보·무결성
- Copyright 푸터 — 법적 표기

위 패턴은 ContentEditor 호출 시 정규식으로 마스킹 후 전달, 결과 병합 시 원문 복원.

## 5. 시스템 아키텍처

```
┌─────────────────────────────────────────────────────┐
│              Web UI (Next.js, 사내 SSO)              │
└──────────────────────┬──────────────────────────────┘
                       │ HTTPS
┌──────────────────────▼──────────────────────────────┐
│          Backend (FastAPI / Node.js)                 │
│                                                       │
│  ┌──────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │ python-pptx  │  │   Pillow     │  │ pdfplumber │ │
│  │ (LLM 0회)    │  │ (LLM 0회)    │  │ (LLM 0회)  │ │
│  └──────────────┘  └──────────────┘  └────────────┘ │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │     Master Layout Library (Python 모듈)       │   │
│  │     14종 × 변형 2~3개 (디자이너 자산)         │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │  Anthropic API (Haiku 위주 + 일부 Sonnet)     │   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
   [Postgres]      [S3/로컬]    [Sentry/로깅]
   디자인 토큰     폰트·템플릿   관측 지표
   회사별 캐시     로고 캐시
```

## 6. 데이터 플로우

```
[USER 업로드]
  │
  ▼
[Phase 1] BrandAnalyst
  로고/CI → DesignTokens (회사별 캐시)
  │
  ▼
[Phase 2] ContentExtractor
  원본 PPTX → SourceSlide[] (텍스트·이미지·노트)
  │
  ▼
[Phase 3] WorkshopClassifier
  SourceSlide[] → labels (14종 + 선택 3종) + 누락 진단
  + NAVIGATOR 자동 감지 (어젠다 반복 패턴)
  + ACTIVITY 4 sub-type 시퀀스 검증
  │
  ▼
[Phase 4] LayoutMatcher
  labels + tokens → 마스터 레이아웃 ID 매핑
  사용자 보강 확인 (AskUserQuestion)
  │
  ▼
[Phase 5] SlideBuilder
  매핑 결과 → 신규 PPTX (한글 타이포 보정 포함)
  │
  ▼
[Phase 6] QAReviewer
  자동 검수 + PDF 미리보기 + 부분 재빌드 루프
  │
  ▼
[OUTPUT] PPTX + tokens.json + 레이아웃 리포트
```

## 7. 서브에이전트 구조

오케스트레이터 1개 + 전문 서브에이전트 7개 (Stage 3+에서 본격 도입).

### 7-1. Orchestrator
- **모델**: Claude Sonnet
- **도구**: AskUserQuestion, 서브에이전트 호출, 파일 I/O
- **원칙**: 직접 PPT 만들지 않음. 위임 + 검증 + 통합만.

### 7-2. BrandAnalyst
- **입력**: 로고 이미지 + (옵션) CI PDF + 폰트
- **출력**: `design_tokens.json`
- **모델**: Haiku (Vision)
- **빈도**: 회사당 1회 (이후 캐시)

### 7-3. ContentExtractor
- **입력**: 원본 PPTX
- **출력**: `slides.json`
- **모델**: 없음 (python-pptx, 결정론적)

### 7-4. WorkshopClassifier
- **입력**: `slides.json`
- **출력**: 슬라이드별 라벨(12종) + 누락 진단
- **모델**: Haiku (배치 1회 호출, 프롬프트 캐싱 사용)

### 7-5. LayoutMatcher
- **입력**: 라벨링된 슬라이드 + tokens + 사용자 톤·밀도 설정
- **출력**: 슬라이드별 마스터 레이아웃 ID + 슬롯 매핑
- **모델**: 거의 없음 (결정 트리), 애매한 경우만 Haiku

### 7-6. SlideBuilder
- **입력**: 매칭 결과 + tokens + 원본 이미지
- **출력**: 신규 `.pptx`
- **모델**: 없음 (python-pptx + PowerPoint MCP)

### 7-7. QAReviewer
- **입력**: 빌드된 `.pptx`
- **출력**: 검수 리포트 + PDF 미리보기 + 이슈 리스트
- **모델**: Haiku (Vision, 미리보기 시각 점검)

### 7-8. ContentEditor (옵션)
- **입력**: 슬라이드 텍스트 + 톤·청중
- **출력**: 다듬어진 텍스트
- **모델**: Sonnet (사용자가 명시 옵션 켜야만 호출)

### 협업 패턴

```
                   ┌───────────────────┐
   사용자 업로드 ──▶│   Orchestrator    │◀── 사용자 응답 루프
                   └─────────┬─────────┘
                             │
       ┌─────────────────────┼─────────────────────┐
       ▼                     ▼                     ▼
 ┌──────────┐        ┌──────────────┐       ┌──────────────┐
 │ Brand    │        │ Content      │       │ Workshop     │
 │ Analyst  │        │ Extractor    │──────▶│ Classifier   │
 └────┬─────┘        └──────┬───────┘       └────┬─────────┘
      │                     │                    │
      │  design_tokens      │  slides.json       │  labels.json
      └─────────────────┬───┴────────────────────┘
                        ▼
                 ┌───────────────┐
                 │ LayoutMatcher │
                 └──────┬────────┘
                        ▼
                 ┌───────────────┐       ┌──────────────┐
                 │ SlideBuilder  │──────▶│ QA Reviewer  │
                 └───────────────┘       └──────┬───────┘
                                                │
                                                ▼
                                          최종 PPTX 전달
```

병렬 가능: BrandAnalyst ‖ ContentExtractor (Classifier는 Extractor 의존)

## 8. 디자인 토큰 (DesignTokens) 명세

```python
@dataclass
class DesignTokens:
    # 컬러 (HEX)
    primary: str        # 주조색 (로고에서 추출)
    secondary: str      # 보조색
    accent: str         # 강조색
    bg_light: str       # 밝은 배경 (기본 #F8FAFC)
    text_dark: str      # 본문 텍스트 (기본 #0F172A)
    text_white: str     # 반전 텍스트 (#FFFFFF)

    # 타이포그래피
    heading_font: str   # 헤딩 폰트명 (Pretendard)
    body_font: str      # 본문 폰트명
    font_sizes: dict    # title=54, section=36, h3=24, body=16, caption=12

    # 여백 그리드 (8pt 기준)
    margin_x: float     # 슬라이드 좌우 여백 (기본 0.8")
    margin_y: float     # 슬라이드 상하 여백 (기본 0.5")

    # 로고 메타
    logo_path: str
    logo_position_default: str  # "top-right" | "top-left"
    logo_height_default: float  # 0.5"
```

## 9. 비용 최적화 전략

기본 모드(리라이트 OFF) 기준 PPT 1건당 LLM 비용은 **약 $0.01~0.03**. 직원 50명 × 인당 월 5건 = 월 $5 수준.

### 7가지 비용 절감 장치

1. **프롬프트 캐싱**: WorkshopClassifier·QAReviewer 고정 컨텍스트 캐싱 (90% 할인)
2. **배치 분류**: 전체 슬라이드를 한 번의 호출로 라벨링
3. **Haiku 우선**: 분류·태깅·검수는 Haiku, Sonnet은 옵션 리라이트만
4. **Vision 1회 원칙**: 로고 분석은 첫 회만, 결과 캐싱
5. **회사별 토큰 재사용**: Postgres에 회사별 디자인 토큰 영속 저장
6. **결정론 우선**: 명백한 슬라이드(첫·끝·키워드 매칭)는 LLM 우회
7. **사용자별 쿼터**: 월간 처리 건수 상한·대시보드

## 10. 한계와 비목표 (v1)

다음은 v1에서 의도적으로 제외:
- 애니메이션·전환 효과 복원
- SmartArt 1:1 재현 (텍스트로 평탄화)
- 차트 자동 리브랜딩 (데이터 유지, 디자인은 단순화)
- 다국어 동시 출력
- 실시간 협업 편집

## 11. 보안·운영 요건

- 사내 SSO(Google Workspace / Okta) 통한 인증
- 업로드 PPT는 24시간 후 자동 삭제 (옵션)
- 회사 로고·CI 가이드는 회사별 격리
- Anthropic Workspace 분리(내부 툴 전용 키, 월 한도)

## 12. 성공 지표

- 사용자 1인당 평균 처리 시간 < 5분 (업로드 → 다운로드)
- 슬라이드 유형 분류 정확도 > 90%
- 부분 재빌드 횟수 평균 < 1.5회/PPT
- NPS > 30 (사내 설문)
