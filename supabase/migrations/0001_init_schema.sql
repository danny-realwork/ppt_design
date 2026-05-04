-- ============================================================
-- Workshop Slide Designer — 초기 스키마
-- ============================================================
-- 이 마이그레이션은 "다음 라운드"에서 적용됩니다.
-- 현재 MVP 백엔드는 인메모리 jobs 딕셔너리만 사용.
--
-- 적용 방법:
--   supabase db push                    # 로컬 → 원격
--   또는 Supabase Studio → SQL Editor에서 직접 실행
--
-- 정책:
-- - 모든 테이블 RLS 활성화
-- - 익명 접근 차단 (Vercel 프론트는 anon 키로 접속하되 RLS로 막음)
-- - 서비스 역할 키(서버 전용)만 자유 접근
-- ============================================================

create extension if not exists "uuid-ossp";


-- ----------------------------------------------------------------
-- clients : 고객사 (현대차, LG, 삼성 등)
-- ----------------------------------------------------------------
create table if not exists public.clients (
    id          uuid primary key default uuid_generate_v4(),
    slug        text unique not null,           -- 'hyundai', 'lg-electronics' 등 URL용
    name        text not null,                  -- '현대자동차'
    active      boolean not null default true,
    created_at  timestamptz not null default now(),
    updated_at  timestamptz not null default now()
);

create index if not exists clients_active_idx on public.clients(active);


-- ----------------------------------------------------------------
-- brand_presets : 고객사별 디자인 토큰 + 템플릿 (버전 관리)
-- ----------------------------------------------------------------
create table if not exists public.brand_presets (
    id                  uuid primary key default uuid_generate_v4(),
    client_id           uuid not null references public.clients(id) on delete cascade,
    version             int not null default 1,
    tokens_json         jsonb not null,                 -- DesignTokens 직렬화
    template_pptx_path  text,                           -- Storage 'templates/' 경로
    logo_path           text,                           -- Storage 'logos/' 경로
    ci_guide_path       text,                           -- Storage 'ci/' 경로 (옵션)
    footer_security     text,                           -- 보안 문구 기본값
    is_default          boolean not null default false, -- 같은 client_id 내 유효한 1개만
    approved_by         text,
    approved_at         timestamptz,
    created_at          timestamptz not null default now(),

    unique (client_id, version)
);

create index if not exists brand_presets_client_idx on public.brand_presets(client_id);

-- 기본 프리셋은 client당 최대 1개
create unique index if not exists brand_presets_one_default_per_client
    on public.brand_presets(client_id)
    where is_default = true;


-- ----------------------------------------------------------------
-- jobs : 변환 작업 이력
-- ----------------------------------------------------------------
create table if not exists public.jobs (
    id                uuid primary key default uuid_generate_v4(),
    user_id           uuid references auth.users(id) on delete set null,
    client_id         uuid references public.clients(id) on delete set null,
    preset_version    int,
    status            text not null check (status in ('queued','processing','completed','error')),
    progress          int not null default 0,
    input_pptx_path   text,                  -- Storage 'inputs/'
    output_pptx_path  text,                  -- Storage 'outputs/'
    error_message     text,
    slides_count      int,
    started_at        timestamptz default now(),
    finished_at       timestamptz
);

create index if not exists jobs_user_idx on public.jobs(user_id);
create index if not exists jobs_status_idx on public.jobs(status);
create index if not exists jobs_started_at_idx on public.jobs(started_at desc);


-- ----------------------------------------------------------------
-- user_quotas : 일일 사용 한도 (비용 폭주 방지)
-- ----------------------------------------------------------------
create table if not exists public.user_quotas (
    user_id      uuid primary key references auth.users(id) on delete cascade,
    daily_limit  int not null default 20,
    used_today   int not null default 0,
    reset_at     date not null default current_date,
    role         text not null default 'user' check (role in ('user','editor','admin'))
);


-- ----------------------------------------------------------------
-- updated_at 자동 갱신 트리거
-- ----------------------------------------------------------------
create or replace function public.set_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end $$;

drop trigger if exists trg_clients_updated on public.clients;
create trigger trg_clients_updated
  before update on public.clients
  for each row execute function public.set_updated_at();


-- ----------------------------------------------------------------
-- RLS — 모두 활성화, 정책은 다음 라운드에서 추가
-- ----------------------------------------------------------------
alter table public.clients         enable row level security;
alter table public.brand_presets   enable row level security;
alter table public.jobs            enable row level security;
alter table public.user_quotas     enable row level security;

-- 임시: 인증된 사용자는 활성 클라이언트 목록 읽기 가능 (드롭다운용)
drop policy if exists "auth users can read active clients" on public.clients;
create policy "auth users can read active clients" on public.clients
  for select to authenticated
  using (active = true);

-- 임시: 본인 작업만 조회
drop policy if exists "users see own jobs" on public.jobs;
create policy "users see own jobs" on public.jobs
  for select to authenticated
  using (auth.uid() = user_id);

drop policy if exists "users insert own jobs" on public.jobs;
create policy "users insert own jobs" on public.jobs
  for insert to authenticated
  with check (auth.uid() = user_id);

-- brand_presets는 일반 사용자 조회만, 쓰기는 service_role만
drop policy if exists "auth users read presets" on public.brand_presets;
create policy "auth users read presets" on public.brand_presets
  for select to authenticated
  using (true);
