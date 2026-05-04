# MCP & Skill Recommendations

이 프로젝트가 의존하거나 활용할 수 있는 MCP 서버, 그리고 사내에서 자체 제작할 Skill 목록과 설계 지침.

---

## 1. 즉시 활용 가능한 외부 MCP

### PowerPoint MCP (by Anthropic)
- **용도**: SlideBuilder가 PPTX를 생성할 때 보조. 특히 Stage 3+에서 `export_pdf`로 자동 미리보기 캡처.
- **주요 도구**: `create_presentation`, `add_slide`, `set_slide_title`, `add_text_to_slide`, `insert_image`, `save_presentation`, `export_pdf`
- **설치**: Claude Code에서 `claude mcp add` 명령
- **주의**: 세밀한 도형 컨트롤은 python-pptx가 더 강함. MCP는 보조용으로만 사용.

### Filesystem MCP
- **용도**: 업로드 파일·캐시·산출물 디렉터리 관리
- **권장 환경**: 로컬 개발 시. 프로덕션은 S3 SDK 직접 사용 권장.

### GitHub MCP
- **용도**: 마스터 레이아웃 라이브러리를 별도 저장소로 관리할 때 디자이너 PR 리뷰 자동화
- **권장 환경**: Stage 2 이후

### Sentry MCP
- **용도**: Stage 5 운영 시 에러 컨텍스트 자동 수집

---

## 2. 사내 자체 제작 Skill (권장 5종)

Skill은 SKILL.md + 보조 스크립트 묶음. Claude Code/Cowork 모두에서 재사용 가능.

### 2-1. `workshop-pptx-classifier`
**역할**: 슬라이드 12종 유형 분류 표준화

```
workshop-pptx-classifier/
├── SKILL.md                    # 분류 가이드라인 + 12종 정의
├── reference/
│   ├── examples_by_type.md     # 각 유형의 예시 텍스트
│   └── disambiguation.md       # 헷갈리는 경우 판단 규칙
└── scripts/
    └── classify_batch.py       # 배치 분류 실행기
```

**SKILL.md 핵심 내용**
- 12종 유형 정의 (`COVER, INTRO, WHY, AGENDA, RULE, ICEBREAK, SECTION, CONCEPT, CASE, MSG, ACTIVITY, DISCUSS, WORKSHEET, WRAP`)
- 분류 의사결정 트리
- LLM 호출 시 프롬프트 템플릿 (캐싱 가능 부분 명시)
- 출력 JSON 스키마

**왜 Skill로?**: 분류 기준이 회사 도메인 특화이므로, 코드와 별도로 관리해야 디자이너·FT가 검수·수정 가능.

---

### 2-2. `brand-token-extractor`
**역할**: 로고/CI 가이드 → DesignTokens JSON 변환의 표준 절차

```
brand-token-extractor/
├── SKILL.md
├── reference/
│   ├── color_extraction.md     # 컬러 추출 알고리즘 비교 (k-means vs Pillow quantize)
│   ├── ci_guide_parsing.md     # CI PDF 흔한 패턴
│   └── font_validation.md      # 폰트 임베드 가능성 체크
└── scripts/
    ├── extract_palette.py
    └── parse_ci_pdf.py
```

**왜 Skill로?**: 회사마다 CI 가이드 형식이 달라 휴리스틱이 자주 추가됨. 코드 변경 없이 가이드만 갱신하는 유연성.

---

### 2-3. `workshop-layout-library`
**역할**: 마스터 레이아웃 정의·생성 표준

```
workshop-layout-library/
├── SKILL.md
├── layouts/
│   ├── cover/
│   │   ├── v1.py
│   │   ├── v1.pptx              # 디자이너가 만든 원본
│   │   └── tokens.example.json
│   ├── activity/
│   │   ├── v1_rulebox.py
│   │   ├── v2_cards.py
│   │   └── v3_timebox.py
│   └── ... (12종)
└── scripts/
    └── render_preview.py        # 토큰 주입해 미리보기 생성
```

**왜 Skill로?**: 디자이너가 신규 레이아웃을 추가할 때 코드 변경 없이 SKILL.md 가이드만 따라 새 폴더 추가하면 됨. 자산 라이브러리 자체가 Skill.

---

### 2-4. `workshop-design-qa`
**역할**: 빌드된 PPTX의 자동 검수 룰

```
workshop-design-qa/
├── SKILL.md
├── reference/
│   ├── consistency_checks.md    # 폰트·컬러·로고 일관성 검사 룰
│   └── korean_typography.md     # 한글 자간·행간 보정 기준
└── scripts/
    └── run_qa.py
```

**검사 항목**
- 디자인 토큰 외 컬러 사용 여부
- 폰트 일관성
- 로고 위치·크기 통일
- 페이지 번호 정렬
- 한글 줄바꿈 어색함(자간 보정 필요한 경우)

---

### 2-5. `workshop-content-rewriter` (옵션)
**역할**: 사용자가 "본문 정리" 옵션을 켰을 때 워크숍 톤으로 리라이트

```
workshop-content-rewriter/
├── SKILL.md
├── reference/
│   ├── tone_guide.md            # 워크숍 어조 (질문형, 명령형, 활동 안내체)
│   └── rewrite_examples.md      # before/after 예시
└── scripts/
    └── rewrite_slide.py
```

**왜 Skill로?**: 회사·청중·강사마다 선호 톤이 달라 가이드 갱신이 잦음.

---

## 3. Skill 설계 원칙

### 코드 vs Skill 결정 기준

| 빈번한 변경 | 회사·도메인 의존 | → 위치 |
|---|---|---|
| O | O | **Skill** |
| O | X | Skill 또는 config |
| X | O | Skill (참조 문서 형태) |
| X | X | 코드 |

### Skill 작성 체크리스트

- [ ] SKILL.md frontmatter에 명확한 description (트리거 문구 포함)
- [ ] 사용자가 "어떤 입력에 어떤 출력"을 기대하는지 명시
- [ ] 의사결정 규칙은 결정 트리/표 형태로
- [ ] 예시는 reference/ 폴더에 분리
- [ ] 스크립트는 단일 진입점 + `--help` 지원
- [ ] 외부 의존성은 SKILL.md 상단에 명시

### Skill 호출 패턴 (Stage 3+)

서브에이전트는 자기 책임 영역의 Skill을 자동 로드:

```
WorkshopClassifier  → workshop-pptx-classifier
BrandAnalyst        → brand-token-extractor
SlideBuilder        → workshop-layout-library
QAReviewer          → workshop-design-qa
ContentEditor       → workshop-content-rewriter
```

---

## 4. 도입 순서 (단계별)

| Stage | 도입할 MCP/Skill |
|---|---|
| Stage 0 | (없음) — 단일 스크립트 |
| Stage 1 | `workshop-pptx-classifier` Skill 골격 |
| Stage 2 | `brand-token-extractor`, `workshop-layout-library` Skill |
| Stage 3 | PowerPoint MCP 통합, `workshop-design-qa` Skill |
| Stage 4 | (옵션) `workshop-content-rewriter` Skill |
| Stage 5 | Sentry MCP, GitHub MCP |

---

## 5. 만들지 않을 것

다음은 Skill로 만들지 않는다 (오버엔지니어링).

- **PPTX 파싱 Skill**: python-pptx 사용법은 안정적이고 코드로 충분. 라이브러리 위에 Skill 한 겹 더 얹는 건 낭비.
- **컬러 추출 알고리즘 Skill**: 알고리즘은 한 번 정해지면 거의 안 바뀜. 코드로.
- **모델 라우팅 Skill**: 비용·성능 결정은 코드 한 파일(`src/config/models.py`)이면 충분.
