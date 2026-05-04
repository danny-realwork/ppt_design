# Supabase

이 디렉토리는 **다음 라운드용 스키마**입니다. 현재 MVP 백엔드는 Supabase를 사용하지 않습니다 (인메모리 처리).

## 적용 시점

다음 중 하나가 시작될 때 적용:
- 클라이언트 프리셋 관리 기능 (관리자 패널)
- 작업 이력 저장
- 사용자 인증 + 일일 한도

## 적용 방법

```bash
# Supabase CLI 설치 (Mac)
brew install supabase/tap/supabase

# 프로젝트 연결
supabase link --project-ref <your-project-ref>

# 마이그레이션 적용
supabase db push
```

또는 Supabase Studio → SQL Editor에서 `migrations/0001_init_schema.sql`을 직접 실행.

## Storage 버킷 (수동 생성 필요)

| 버킷 | 공개 | 용도 | 주의 |
|------|------|------|------|
| `logos`    | private | 고객사 로고 | service_role만 쓰기 |
| `templates` | private | `template.pptx` | service_role만 쓰기 |
| `ci`       | private | CI 가이드 PDF | service_role만 쓰기 |
| `inputs`   | private | 사용자 업로드 PPT (24h TTL 권장) | 사용자 본인만 |
| `outputs`  | private | 변환 결과 PPT | 사용자 본인만 |

CLAUDE.md 규정상 고객사 자산은 절대 git에 커밋되지 않으며, 모두 Storage에만 보관됩니다.
