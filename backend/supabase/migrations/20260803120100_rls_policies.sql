-- Row Level Security for CivicEye.
--
-- Summary (see root CLAUDE.md):
--   - Citizens can read/insert only their own reports; no access to integrity_checks.
--   - Police can read all reports; can update only status/verified_by/verified_at/fine_amount.
--   - Everyone can read violations_catalog.
--   - All other writes (AI pipeline output, karma awards, notifications) happen through the
--     backend using the Supabase service role key, which bypasses RLS entirely.

-- Helper: is the given user a police officer? SECURITY DEFINER avoids recursive RLS checks
-- when this is used inside policies on other tables.
create function public.is_police(uid uuid)
returns boolean
language sql
security definer
stable
set search_path = public
as $$
  select exists (
    select 1 from public.profiles where id = uid and role = 'police'
  );
$$;

alter table public.profiles enable row level security;
alter table public.reports enable row level security;
alter table public.integrity_checks enable row level security;
alter table public.violations_catalog enable row level security;
alter table public.karma_transactions enable row level security;
alter table public.notifications enable row level security;
alter table public.sos_alerts enable row level security;

-- profiles: readable by any authenticated user (needed for the karma leaderboard),
-- but a user may only update their own row, and never their own role/karma_points.
create policy "profiles_select_all" on public.profiles
  for select
  to authenticated
  using (true);

create policy "profiles_update_own" on public.profiles
  for update
  to authenticated
  using (id = auth.uid())
  with check (id = auth.uid());

create function public.prevent_profile_privilege_escalation()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if auth.uid() = old.id
     and (new.role is distinct from old.role
          or new.karma_points is distinct from old.karma_points) then
    raise exception 'Cannot modify role or karma_points directly';
  end if;
  return new;
end;
$$;

create trigger profiles_prevent_privilege_escalation
  before update on public.profiles
  for each row execute function public.prevent_profile_privilege_escalation();

-- reports: citizens see/insert only their own; police see all and may update only the
-- verification columns (status, verified_by, verified_at, fine_amount).
create policy "reports_select_own" on public.reports
  for select
  to authenticated
  using (reporter_id = auth.uid());

create policy "reports_insert_own" on public.reports
  for insert
  to authenticated
  with check (reporter_id = auth.uid());

create policy "reports_select_police" on public.reports
  for select
  to authenticated
  using (public.is_police(auth.uid()));

create policy "reports_update_police" on public.reports
  for update
  to authenticated
  using (public.is_police(auth.uid()))
  with check (public.is_police(auth.uid()));

create function public.enforce_police_report_update()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if public.is_police(auth.uid()) then
    if new.reporter_id is distinct from old.reporter_id
      or new.violation_type_id is distinct from old.violation_type_id
      or new.raw_image_path is distinct from old.raw_image_path
      or new.blurred_image_path is distinct from old.blurred_image_path
      or new.capture_ts is distinct from old.capture_ts
      or new.upload_ts is distinct from old.upload_ts
      or new.latitude is distinct from old.latitude
      or new.longitude is distinct from old.longitude
      or new.is_mock_location is distinct from old.is_mock_location
      or new.phash is distinct from old.phash
      or new.vehicle_number_raw is distinct from old.vehicle_number_raw
      or new.ai_confidence is distinct from old.ai_confidence
    then
      raise exception 'Police may only update status, verified_by, verified_at, fine_amount, vehicle_number_corrected';
    end if;
  end if;
  return new;
end;
$$;

create trigger reports_enforce_police_update
  before update on public.reports
  for each row execute function public.enforce_police_report_update();

-- integrity_checks: no citizen policies at all (default deny under RLS).
-- Police may view results to support the flagged-reports view; only the backend
-- (service role) ever writes to this table.
create policy "integrity_checks_select_police" on public.integrity_checks
  for select
  to authenticated
  using (public.is_police(auth.uid()));

-- violations_catalog: readable by everyone, including unauthenticated clients.
create policy "violations_catalog_select_all" on public.violations_catalog
  for select
  to anon, authenticated
  using (true);

-- karma_transactions: users can see their own ledger; writes are backend-only.
create policy "karma_transactions_select_own" on public.karma_transactions
  for select
  to authenticated
  using (user_id = auth.uid());

-- notifications: users can see and mark their own notifications as read.
create policy "notifications_select_own" on public.notifications
  for select
  to authenticated
  using (user_id = auth.uid());

create policy "notifications_update_own" on public.notifications
  for update
  to authenticated
  using (user_id = auth.uid())
  with check (user_id = auth.uid());

-- sos_alerts: citizens create and view their own alerts; police can view and resolve any.
create policy "sos_alerts_insert_own" on public.sos_alerts
  for insert
  to authenticated
  with check (user_id = auth.uid());

create policy "sos_alerts_select_own" on public.sos_alerts
  for select
  to authenticated
  using (user_id = auth.uid());

create policy "sos_alerts_select_police" on public.sos_alerts
  for select
  to authenticated
  using (public.is_police(auth.uid()));

create policy "sos_alerts_update_police" on public.sos_alerts
  for update
  to authenticated
  using (public.is_police(auth.uid()))
  with check (public.is_police(auth.uid()));
