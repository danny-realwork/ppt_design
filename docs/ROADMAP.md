# Roadmap — Workshop Slide Designer

전체 6단계. 각 Stage는 **이전 Stage가 동작할 때**만 진입한다.

---

## Stage 0 — MVP (지금)

> 단일 파이썬 스크립트로 컨셉이 동작함을 증명한다.

**범위**
- CLI 단일 진입점 (`mvp/workshop_designer.py`)
- 룰 기반 슬라이드 분류기 (LLM 호출 0회)
- 4종 레이아웃: `COVER`, `AGENDA`, `CONCEPT`, `ACTIVITY`
- Pillow 기반 로고 컬러 추출 (1순위 색을 주조색으로)
- 샘플 PPT/로고 자동 생성기

**완료 기준**
- `python workshop_designer.py --input X.pptx --logo Y.png --output Z.pptx` 한 줄로 동작
- 결과 PPTX가 PowerPoint/Keynote에서 정상 렌더링
- 입력 슬라이드 수 = 출력 슬라이드 수
- 외부 API 호출 0회

**소요**: 0.5일 (착수 예정)

---

## Stage 1 — LLM 분류기 도입

> 룰 기반으로 못 잡는 케이스를 LLM로 보완.

**작업**
- Anthropic SDK 통합 (`src/clients/anthropic.py`)
- WorkshopClassifier 모듈을 LLM 버전으로 교체
- 배치 분류 (전체 슬라이드를 1회 호출에 묶음)
- 프롬프트 캐싱 적용 (12종 유형 정의 고정 컨텍스트)
- 분류 결과 fallback: LLM 실패 시 룰 기반으로 복귀
- `.env` 관리 (API 키)

**완료 기준**
- 다양한 워크숍 PPT 5개에 대해 분류 정확도 > 90%
- 슬라이드 1건당 비용 < $0.005 (배치+캐싱 효과 확인)
- LLM 장애 시에도 파이프라인은 끝까지 동작

**소요**: 1~2일

---

## Stage 2 — 마스터 레이아웃 라이브러리 확장

> 12종 유형을 모두 커버하고 디자인 품질을 끌어올린다.

**작업**
- 12종 × 변형 2~3개 = 약 30개 마스터 레이아웃 빌드
- 디자이너와 페어링하여 워크숍 톤에 맞게 튜닝
- `src/layouts/` 모듈로 분리 (현재는 단일 파일)
- 한글 타이포 보정 모듈 (`src/typography.py`)
- 동일 유형 연속 시 변형 자동 로테이션
- `ACTIVITY` 슬라이드 변형 3종(룰박스/카드/타임박스) 우선 구현
- 회사별 디자인 토큰 캐싱 (Postgres)

**완료 기준**
- 워크숍 PPT 10건을 처리해 디자이너 평가 4/5 이상
- 같은 회사 두 번째 PPT는 BrandAnalyst 호출 0회 (캐시 적중)

**소요**: 1~2주 (디자이너 작업 포함)

---

## Stage 3 — Claude Agent SDK 서브에이전트 구조

> Stage 0~2의 모놀리식 파이프라인을 7개 서브에이전트로 분리.

**작업**
- `.claude/agents/` 아래 7개 서브에이전트 정의
  - orchestrator, brand-analyst, content-extractor, workshop-classifier, layout-matcher, slide-builder, qa-reviewer
- 각 에이전트 입출력을 JSON 스키마로 검증 (zod/pydantic)
- Orchestrator가 사용자 확인 루프 관리 (AskUserQuestion 활용)
- 모델 라우팅 정책 한 곳 관리 (`src/config/models.py`)
- 부분 재빌드 지원 (특정 슬라이드만 재생성)
- QAReviewer가 PowerPoint MCP `export_pdf`로 시각 점검

**완료 기준**
- 사용자 피드백 후 부분 재빌드 시 LLM 호출 < 30%
- 에이전트별 로그·관측 지표 분리 추적

**소요**: 1주

---

## Stage 4 — 사내 웹 서비스화

> 동료들이 브라우저에서 사용 가능한 형태.

**작업**
- 백엔드: FastAPI (Python 모듈 그대로 활용)
- 프론트: Next.js (App Router) + Tailwind
- 업로드 → 진행률 표시 → 미리보기 → 다운로드 UX
- 사내 SSO (Google Workspace 또는 Okta)
- 사용자별 작업 히스토리
- 회사별 디자인 토큰 관리 페이지

**완료 기준**
- SSO 로그인 후 PPT 업로드부터 다운로드까지 5분 이내
- 모바일에서도 다운로드는 가능 (업로드는 데스크톱 권장 표시)

**소요**: 1~2주

---

## Stage 5 — 운영 인프라·관측

> 사내 정식 출시 전 마지막 단계.

**작업**
- Vercel(프론트) + Render/Fly.io(백엔드) 배포
- Postgres (Neon/Supabase) — 디자인 토큰·작업 이력
- S3/R2 — 폰트·로고 캐시
- Anthropic Workspace 분리(전용 키, 월 한도)
- Sentry 에러 트래킹
- 운영 대시보드: 사용자별/팀별 사용량, 모델별 토큰, 평균 처리 시간
- 사용자 쿼터·알림

**완료 기준**
- 동시 처리 5건에서도 안정 동작
- 월 비용 알림(예산 80% 도달 시) 작동
- 장애 발생 시 Sentry → Slack 알림 5분 이내

**소요**: 3~5일

---

## 누적 일정 가늠

| Stage | 핵심 산출물 | 누적 소요 |
|---|---|---|
| 0 | 동작하는 MVP 스크립트 | 0.5일 |
| 1 | LLM 분류기 통합 | 2~3일 |
| 2 | 12종 마스터 레이아웃 | 2~3주 |
| 3 | 서브에이전트 구조 | 3~4주 |
| 4 | 사내 웹 서비스 | 4~6주 |
| 5 | 운영 인프라 | 5~6주 |

소규모 팀(개발 1~2명 + 디자이너 0.5명) 기준 **사내 정식 출시까지 6주**.

---

## Stage 간 위험 요소

- **Stage 2 디자인 품질**: 마스터 레이아웃이 빈약하면 전체 품질 좌우. 디자이너 일정 확보가 핵심.
- **Stage 3 서브에이전트 디버깅**: 단계별 로그·재현 환경이 없으면 비용 폭증. 도입 전 관측 인프라부터.
- **Stage 4 SSO**: 회사 IT 정책에 따라 1~2주 추가 가능.
- **Stage 5 비용 모니터링**: 사용자 쿼터 미적용 시 한 사용자가 토큰 폭주 가능.
