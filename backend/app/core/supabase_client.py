from supabase import Client, create_client

from app.core.config import settings

# Uses the service role key so the backend bypasses RLS for its own writes
# (AI pipeline results, karma awards, notifications).
supabase: Client = create_client(settings.SUPABASE_URL, settings.SUPABASE_KEY)
