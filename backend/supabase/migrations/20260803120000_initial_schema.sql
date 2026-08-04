-- Initial schema for CivicEye
-- Tables: violations_catalog, profiles, reports, integrity_checks,
-- karma_transactions, notifications, sos_alerts.
-- See root CLAUDE.md for the full schema description.

create extension if not exists pgcrypto;

-- violations_catalog: created first, referenced by reports.
create table public.violations_catalog (
  id uuid primary key default gen_random_uuid(),
  violation_type text not null unique,
  statutory_section text,
  fine_amount numeric(10, 2) not null,
  created_at timestamptz not null default now()
);

-- profiles: 1:1 with auth.users, holds app-level role and karma.
create table public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  role text not null default 'citizen' check (role in ('citizen', 'police')),
  full_name text,
  karma_points integer not null default 0,
  created_at timestamptz not null default now()
);

-- reports: citizen-submitted violation reports.
create table public.reports (
  id uuid primary key default gen_random_uuid(),
  reporter_id uuid not null references public.profiles (id) on delete cascade,
  violation_type_id uuid not null references public.violations_catalog (id),
  raw_image_path text not null,
  blurred_image_path text,
  capture_ts timestamptz not null,
  upload_ts timestamptz not null default now(),
  latitude double precision not null,
  longitude double precision not null,
  is_mock_location boolean not null default false,
  phash text,
  vehicle_number_raw text,
  vehicle_number_corrected text,
  ai_confidence numeric(5, 4),
  fine_amount numeric(10, 2),
  status text not null default 'pending' check (status in ('pending', 'analyzing', 'verified', 'rejected', 'flagged')),
  verified_by uuid references public.profiles (id),
  verified_at timestamptz
);

create index reports_reporter_id_idx on public.reports (reporter_id);
create index reports_status_idx on public.reports (status);
create index reports_violation_type_id_idx on public.reports (violation_type_id);

-- integrity_checks: AI fraud/anti-spoof screening results per report.
create table public.integrity_checks (
  id uuid primary key default gen_random_uuid(),
  report_id uuid not null references public.reports (id) on delete cascade,
  check_type text not null,
  score numeric(5, 4),
  flagged boolean not null default false,
  created_at timestamptz not null default now()
);

create index integrity_checks_report_id_idx on public.integrity_checks (report_id);

-- karma_transactions: ledger of karma point awards/deductions.
create table public.karma_transactions (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  report_id uuid references public.reports (id) on delete set null,
  points integer not null,
  reason text,
  created_at timestamptz not null default now()
);

create index karma_transactions_user_id_idx on public.karma_transactions (user_id);

-- notifications: in-app notifications for report status changes etc.
create table public.notifications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  report_id uuid references public.reports (id) on delete cascade,
  message text not null,
  is_read boolean not null default false,
  created_at timestamptz not null default now()
);

create index notifications_user_id_idx on public.notifications (user_id);

-- sos_alerts: citizen emergency alerts.
create table public.sos_alerts (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles (id) on delete cascade,
  latitude double precision not null,
  longitude double precision not null,
  status text not null default 'active' check (status in ('active', 'resolved')),
  created_at timestamptz not null default now()
);

create index sos_alerts_user_id_idx on public.sos_alerts (user_id);
create index sos_alerts_status_idx on public.sos_alerts (status);

-- Auto-provision a profiles row whenever a new auth.users row is created,
-- since there is no separate custom backend auth (Supabase Auth + RLS only).
create function public.handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id, full_name)
  values (new.id, new.raw_user_meta_data ->> 'full_name');
  return new;
end;
$$;

create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();
