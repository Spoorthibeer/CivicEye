# CivicEye — Project Context

AI-powered civic traffic violation reporting system. Citizens report violations via live
in-app photo capture; an AI pipeline detects the violation, reads the plate, screens for
fraud, and blurs bystander faces; a police officer verifies and confirms; approved reports
issue a fine and reward the citizen with karma points.

This is a hackathon project. Prioritize a working, demoable core loop over exhaustive
engineering (no need for CI/CD, extensive test suites, or Docker orchestration unless asked).

## Repository layout
- `backend/` — FastAPI service (Python). See `backend/CLAUDE.md`.
- `frontend/` — Flutter app (Dart). See `frontend/CLAUDE.md`.
- `backend/supabase/migrations/` — versioned SQL migrations, the source of truth for schema.

Always scope tasks explicitly to `backend/` or `frontend/`. Don't cross-edit into the other
stack unless asked.

## Tech stack
Flutter + FastAPI + Supabase (Postgres, Auth, Storage, Realtime). AI: YOLOv8 (fine-tuned)
+ EasyOCR. No separate custom backend auth — Supabase Auth + RLS handles it.

## Database schema (Supabase / Postgres)
- **profiles** — id (PK, FK auth.users), role, full_name, karma_points, created_at
- **reports** — id (PK), reporter_id (FK), violation_type_id (FK), raw_image_path,
  blurred_image_path, capture_ts, upload_ts, latitude, longitude, is_mock_location, phash,
  vehicle_number_raw, vehicle_number_corrected, ai_confidence, fine_amount, status,
  verified_by (FK), verified_at
- **integrity_checks** — id (PK), report_id (FK), check_type, score, flagged, created_at
- **violations_catalog** — id (PK), violation_type, statutory_section, fine_amount
- **karma_transactions** — id (PK), user_id (FK), report_id (FK), points, reason, created_at
- **notifications** — id (PK), user_id (FK), report_id (FK), message, is_read, created_at
- **sos_alerts** — id (PK), user_id (FK), latitude, longitude, status, created_at

RLS: citizens read/insert only their own reports, no access to integrity_checks. Police read
all reports, update only status/verified_by/verified_at/fine_amount. Everyone reads
violations_catalog.

Schema changes always go through migration files in `backend/supabase/migrations/`, applied
with `supabase db push` — never edited directly in the Supabase dashboard.

## Feature list (full detail, for reference)
- Citizen: signup/login, live-camera-only violation reporting with auto GPS, live status
  tracking, karma points + leaderboard, offline traffic rules reference, SOS button,
  notifications.
- Police: dashboard of reports, verification screen (blurred photo, AI result, editable OCR
  plate, approve/reject), violation heatmap, flagged-reports view.
- AI/integrity pipeline: YOLOv8 detects No Helmet / Triple Riding / Signal Jump with a
  confidence score; EasyOCR reads plates; anti-spoof scan (moire/FFT, screen-edge, glare);
  time/GPS cross-check; duplicate detection via perceptual hash; face blurring before
  storage/display. Failed checks flag for officer review, never silently auto-reject.

## Build order
1. Supabase schema + RLS + storage buckets (migrations)
2. AI model retraining (parallel, not blocking backend work)
3. Backend skeleton (FastAPI structure, auth wiring)
4. Core report flow (insert -> Realtime -> status update, no AI yet)
5. Wire in trained model + EasyOCR
6. Integrity pipeline (anti-spoof, duplicate check, GPS/time check, face blur)
7. Frontend screens
8. Polish (karma leaderboard, heatmap, SOS, notifications)