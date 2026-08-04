# Frontend — CLAUDE.md

Flutter app for CivicEye. See root `../CLAUDE.md` for full project context and schema.

## Packages
`supabase_flutter`, `camera`, `geolocator`, `permission_handler`, `flutter_dotenv`, `intl`.
Material 3 + Google Fonts for styling.

## Screens (build in roughly this order)
1. **Role selection screen** — app entry point, before auth. Split layout: citizen avatar +
   "Citizen access / Report traffic violations" on one side, officer avatar + "Police access
   / Review and manage reports" on the other. "Citizen login" (filled) and "Police login"
   (outline) buttons at the bottom.
2. Auth (signup/login), role-based redirect using `userMetadata['role']`
3. Citizen home —
   - Header: karma points badge (star icon + count) top right
   - "Your activity overview" card: donut chart of report counts broken down by the five
     actual `reports.status` values — Verified (green), Analyzing (amber), Pending (gray/muted),
     Rejected (red), Flagged (purple/pro) — with a small color-coded legend beside it, not just
     a plain count
   - "Your recent reports" list: each row shows violation type, timestamp, and a status pill
     using the same five-color mapping
   - "Report violation" primary button
   - Bottom nav: home, leaderboard (trophy icon), heatmap (map-pin icon), profile
4. Report capture flow — **in-app camera only, no gallery picker** — auto-attach GPS at
   capture time, upload immediately
5. Officer triage dashboard — landing screen for police role:
   - Priority queue: grid of report cards color-coded by urgency (red = urgent violation type,
     amber = needs location confirmation, etc.), not a plain list
   - Small map preview showing pins for nearby/recent reports
   - "Verification flow (AI assisted)" checklist card showing check names with a checkmark
     (e.g. Moire pattern scan, GPS match, Duplicate check) — this reads from `integrity_checks`
     and is visible to officers only, never to citizens
   - Same bottom nav pattern as citizen home
6. Officer verification detail screen (opened from a report card) — blurred evidence image
   with a "Faces blurred" badge, AI-detected violation + confidence, editable OCR plate field,
   fine amount (read-only, pulled from `violations_catalog`), approve/reject buttons
7. Karma leaderboard
8. Violation heatmap (full map view from report lat/lon)
9. Offline traffic rules reference
10. SOS button + notifications

## Design direction
Official/government tone: solid navy header bar (no background texture or watermark — keep
it flat) with a shield-check emblem icon and app name/subtitle (e.g. "Traffic enforcement
wing" for citizen, "Officer triage dashboard" for police). Muted grays for cards, semantic-only
color use for status badges/pills (green = verified, amber = analyzing, red = rejected, purple
= flagged, gray = pending). Avoid playful/pastel styling.

Citizen and officer role icons on the role-selection screen use simple flat illustrated
avatars (silhouette + cap for citizen, silhouette + peaked cap + badge for officer) as a
placeholder — real photos/illustrations to be swapped in later, not urgent.

## Conventions
- Never use `image_picker`'s gallery option — camera capture only, enforced in code, not
  just UI copy.
- Read/write to Supabase directly via `supabase_flutter`; RLS is the security boundary,
  no custom API calls needed for basic CRUD.
- Use Supabase Realtime streams for live status updates, not polling.
- Keep `.env` (SUPABASE_URL, SUPABASE_ANON_KEY) out of git — already gitignored at root.

## What not to do
- Don't add a gallery-upload fallback "just in case" — it defeats the live-capture
  integrity requirement.
- Don't call the backend API directly for report submission; writes go straight to Supabase.