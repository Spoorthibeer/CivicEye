# Backend — CLAUDE.md

FastAPI service for CivicEye. See root `../CLAUDE.md` for full project context and schema.

## Folder structure (create/maintain this layout)
```
backend/
  app/
    routers/       # one file per resource: reports.py, auth.py, etc.
    services/      # business logic: ai_engine.py, integrity/, fine_calculator.py
    models/        # Pydantic response/DB models
    schemas/       # request/response schemas
    core/
      config.py    # Pydantic Settings, reads from .env
  supabase/
    migrations/    # SQL migration files, applied via `supabase db push`
  requirements.txt
  Dockerfile
```

## Conventions
- Config via `pydantic_settings.BaseSettings`, reading `SUPABASE_URL`, `SUPABASE_KEY`,
  `MODEL_PATH`, `SECRET_KEY` from `.env`. Never hardcode secrets.
- Use the Supabase Python client (`supabase-py`) for DB/storage/auth calls.
- Prefer Supabase Realtime/webhooks over polling for reacting to new reports.
- AI logic lives behind a clean `AIEngine` service interface (`services/ai_engine.py`) —
  routers should never call YOLOv8/OCR directly.
- Integrity checks (anti-spoof, duplicate hash, GPS/time, face blur) are separate modules
  under `services/integrity/`, each returning a score/flag written to `integrity_checks`.
- Schema changes: always write a new migration file under `supabase/migrations/`, never
  edit tables directly in the Supabase dashboard.
- Keep `POST /reports/analyze/{report_id}` as a manual re-trigger/debug endpoint.
- Two storage buckets: `evidence-raw` (private) and `evidence-public` (blurred). Only the
  blurred image is ever exposed to citizens/officers.

## What not to do
- Don't commit `.env` or any Supabase service-role key.
- Don't remove or bypass RLS policies for convenience.
- Don't touch trained model weight files (`*.pt`) via git — they're gitignored intentionally.