---
name: add-supabase-migration
description: Use when changing the Postgres schema, RLS policies, triggers, grants, or RPCs under supabase/migrations.
---

# Add a Supabase migration

Objects, security model, and remote-history caveats: `docs/SUPABASE.md`.

## Steps

1. **New file only:** create `supabase/migrations/<YYYYMMDDHHMMSS>_<snake_case_slug>.sql` with a timestamp later than the newest file. Never edit an applied migration; supersede it (the Claude hook asks before editing an existing one).
2. **Security defaults:**
   - Enable RLS on every new table; grant only what `service_role` or the owning user needs, and revoke from `public`/`anon`/`authenticated` explicitly.
   - `SECURITY DEFINER` functions set `search_path = ''` and schema-qualify every object (see `supabase/migrations/20261116181000_fix_consume_rate_limit_greatest.sql` for why built-ins need care under an empty `search_path`).
   - Roles and privileges come only from `raw_app_meta_data` / `public.accounts`, never `raw_user_meta_data` (guardrail test).
3. **Idempotence:** prefer `create ... if not exists`, `create or replace function`, and `drop policy if exists` so re-runs are safe.
4. **Consumers:** update `packages/api/src/ocr_engine_api/supabase_client.py` and/or `packages/web/src/lib/supabase/` helpers; never add application code under `supabase/`.
5. **Tests:** mocked Supabase behavior in `tests/test_auth.py` / `tests/test_admin_api.py`.
6. **Docs:** update the objects table, the migration count, and the newest migration name in `docs/SUPABASE.md` (a guardrail test checks the newest name).
7. Applying to the remote database is a production change: leave it to the user. Finish with the `ocr-change-workflow` gate. Commit scope: `feat(supabase)`.
