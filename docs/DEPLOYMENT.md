# Deployment Guide

이 문서는 **현재 MVP를 GitHub + Render + Vercel + Supabase에 처음 배포하는 절차**를 다룹니다.
ROADMAP 기준 Stage 5의 일부에 해당하며, Vercel·Supabase는 이번 라운드에서 셋업만 하고 **실제 사용은 다음 라운드**부터입니다.

## 0. 사전 준비

| 계정 | 용도 | 필요 정보 |
|------|------|---------|
| GitHub | 소스 호스팅 | 사내 Org 또는 개인 계정 |
| Render | Python 백엔드 호스팅 | 결제 수단 (Free tier 가능) |
| Vercel | Next.js 프론트 호스팅 | GitHub 연동 |
| Supabase | DB · Auth · Storage (다음 라운드) | 프로젝트 1개 생성 |

배포 순서: **GitHub → Supabase → Render → Vercel**.

---

## 1. GitHub — 비공개 저장소 생성

```bash
# 1) gh CLI로 비공개 리포 생성 (권장)
gh repo create company-org/workshop-slide-designer --private --source=. --remote=origin

# 2) 또는 GitHub UI에서 빈 리포 만들고 push
git remote add origin git@github.com:company-org/workshop-slide-designer.git
git branch -M main
git add .
git commit -m "Initial commit: MVP + deploy infra"
git push -u origin main
```

> **반드시 비공개**. CLAUDE.md 규정상 고객사 자산이 노출되면 안 됩니다.

---

## 2. Supabase — 프로젝트 생성 + 스키마 (다음 라운드 시 적용)

이번 라운드에서는 프로젝트만 만들고, 마이그레이션은 다음 라운드에 적용합니다.

1. https://supabase.com/dashboard → **New project**
2. 리전: **Northeast Asia (Seoul)** 권장
3. 비밀번호 설정 (Postgres root)
4. 프로젝트 생성 완료 후 **Settings → API**에서 다음 값 복사:
   - `Project URL` → `SUPABASE_URL`
   - `anon (public)` key → `SUPABASE_ANON_KEY`
   - `service_role` key → `SUPABASE_SERVICE_ROLE_KEY` (**서버 전용, 절대 노출 금지**)

### 다음 라운드 시 마이그레이션 적용

```bash
brew install supabase/tap/supabase
supabase link --project-ref <project-ref>
supabase db push
```

또는 Studio → SQL Editor에서 `supabase/migrations/0001_init_schema.sql` 실행.

---

## 3. Render — Python 백엔드 배포

### 3-1. 새 서비스 생성

1. https://dashboard.render.com → **New +** → **Web Service**
2. **Connect a repository** → 위에서 만든 GitHub 리포 선택
3. 설정:
   - **Name**: `workshop-designer-backend`
   - **Region**: Singapore (한국에서 가장 가까움)
   - **Branch**: `main`
   - **Runtime**: Docker (자동 감지)
   - **Plan**: Starter ($7/mo) 또는 Free
4. Render는 리포 루트의 `render.yaml`을 자동 인식 → **Apply**

### 3-2. 환경변수 등록

`Settings → Environment`에서 다음 추가:

| 키 | 값 | 비고 |
|----|----|----|
| `ANTHROPIC_API_KEY` | `sk-ant-...` | 다음 라운드에서 사용 |
| `SUPABASE_URL` | Supabase에서 복사 | 다음 라운드에서 사용 |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase에서 복사 | **secret 처리** |
| `ALLOWED_ORIGINS` | `https://your-app.vercel.app` | Vercel 배포 후 입력 |

### 3-3. 배포 확인

```bash
curl https://workshop-designer-backend.onrender.com/api/health
# → {"status":"ok","service":"workshop-designer-backend"}
```

콜드스타트 시 Free tier는 30초~1분 지연. Starter plan은 즉시 응답.

---

## 4. Vercel — Next.js 프론트 배포

### 4-1. 프로젝트 임포트

1. https://vercel.com/new → GitHub 리포 선택
2. **Root Directory**: `web` (← **반드시 `web`으로 지정**, 그렇지 않으면 빌드가 `next` 패키지를 못 찾음)
3. **Framework Preset**: Next.js (자동 감지)
4. **Build / Install Commands**: 기본값 그대로 (`npm install`, `npm run build`)

### 4-2. 환경변수 등록

`Settings → Environment Variables`:

| 키 | 값 |
|----|----|
| `NEXT_PUBLIC_BACKEND_URL` | `https://workshop-designer-backend.onrender.com` |
| `NEXT_PUBLIC_SUPABASE_URL` | Supabase에서 복사 (다음 라운드용) |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Supabase에서 복사 (다음 라운드용) |

### 4-3. 배포 후 CORS 설정

Vercel이 도메인을 발급하면 (`https://your-app.vercel.app`) Render의 `ALLOWED_ORIGINS` 환경변수에 추가하고 백엔드 재배포.

---

## 5. 배포 확인 체크리스트

- [ ] GitHub 리포가 **비공개**로 설정됨
- [ ] Render 백엔드 `/api/health` 응답 OK
- [ ] Vercel 프론트 페이지 로드 OK
- [ ] 프론트에서 PPT + 로고 업로드 → 변환 → 다운로드 완료
- [ ] Render 로그에 CORS 에러 없음
- [ ] `.env`, `.env.local`이 git에 안 올라감 (`git ls-files | grep env`로 확인)

---

## 6. 다음 라운드 작업 (이번 배포 이후)

1. **Stage 1**: Anthropic SDK 통합, 14종 LLM 분류기, 프롬프트 캐싱
2. **Stage 4-a**: Supabase 마이그레이션 적용 (`supabase db push`)
3. **Stage 4-b**: 클라이언트 프리셋 등록 관리자 페이지 (`/admin`)
4. **Stage 4-c**: Supabase Auth (이메일 화이트리스트)
5. **Stage 2**: 워크숍 14종 마스터 레이아웃 — 디자이너와 협업

---

## 7. 비용 모니터링

- **Render**: $7/mo (Starter), 트래픽 추가 비용 거의 없음
- **Vercel**: Hobby Free (사내 도구라면 충분), 또는 Pro $20/mo
- **Supabase**: Free tier (500MB DB, 1GB Storage), 사용 늘면 Pro $25/mo
- **Anthropic API**: 다음 라운드부터 — PPT당 $0.015~0.03 예상

---

## 트러블슈팅

### Render 배포 실패: "No matching distribution found for python-pptx"
→ Dockerfile의 Python 버전이 너무 낮음. `FROM python:3.11-slim` 확인.

### Vercel 빌드 실패: "Cannot find module 'next'"
→ `vercel.json`의 `installCommand`가 `cd web && npm install`인지 확인.

### CORS 에러
→ Render의 `ALLOWED_ORIGINS`에 Vercel 정확한 도메인 등록 (https 포함, 끝에 / 없음).

### 변환이 60초 이상 걸려 타임아웃
→ Render 타임아웃은 백엔드 자체 설정. 다음 라운드에서 비동기 큐(Celery/Redis) 도입 검토.
