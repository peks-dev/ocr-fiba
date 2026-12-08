# Supabase Schema & Migrations (`supabase/`)

**Nine versioned Postgres migrations under `supabase/migrations/` back accounts, SHA-256 API keys, tester invitations, RLS policies, and atomic rate limiting.**

Consumed server-side by `packages/api/src/ocr_engine_api/supabase_client.py` and `packages/web/src/lib/supabase/`.

## Database Objects

| Object | Columns / Signature | Access & Security Model |
|---|---|---|
| `public.accounts` | `id`, `supabase_user_id` (unique FK → `auth.users`), `email`, `status` (`'active'`), `plan` (`'beta'`), `role` (`'admin' \| 'tester'`), `assigned_demo` (`'referee' \| 'player' \| 'club' \| null`), `invited_by`, `invited_at`, `accepted_at`, timestamps | RLS: users read own row; `service_role` full access. Constraint enforces non-null `assigned_demo` when `role = 'tester'`. |
| `public.api_keys` | `id`, `account_id` (FK → `accounts`), `key_hash` (unique SHA-256), `key_prefix`, `name`, `status`, `created_at`, `last_used_at`, `revoked_at` | RLS: `service_role` only. Raw `ocr_live_` secrets are never stored. |
| `public.admin_invitations` | `id`, `email`, `assigned_demo`, `status` (`'invited' \| 'accepted' \| 'cancelled' \| 'failed'`), `invited_by`, `invited_user_id`, `error_message`, timestamps | RLS: `service_role` only. Tracks admin-issued tester invites. |
| `public.handle_new_user()` | Trigger `on_auth_user_created` (`auth.users` after insert) | `SECURITY DEFINER`, `set search_path = ''`, execute revoked from `public`/`anon`/`authenticated`. Grants `role='admin'` **only** from `raw_app_meta_data` (never user-editable `raw_user_meta_data`). |
| `private.rate_limit_events` | `id`, `bucket_key`, `consumed_at` | Explicit deny-all RLS; all grants revoked from `public`/`anon`/`authenticated`. |
| `public.consume_rate_limit(p_key, p_per_minute, p_per_day)` | `SECURITY INVOKER` wrapper → `private.consume_rate_limit(...)` + `private.cleanup_rate_limit_events()` | Advisory-locked (`pg_advisory_xact_lock`) per-key sliding window + opportunistic 2-day cleanup. Callable exclusively by `service_role`. |

## Migration History & Ops Notes

- Migrations live in `supabase/migrations/` (`20260601193535_create_accounts.sql` through `20261116181000_fix_consume_rate_limit_greatest.sql`).
- **Remote timestamp discrepancies:** Existing remote DB history records `20260620085016` for in-repo `supabase/migrations/20260620090000_add_admin_invite_demo_access.sql` (noted in `supabase/migrations/20261116033000_restrict_admin_role_to_app_metadata.sql`) and `20261116180236` for in-repo `supabase/migrations/20261116180000_add_rate_limit_counters.sql` (plus `supabase/migrations/20261116181000_fix_consume_rate_limit_greatest.sql`, which replaced `pg_catalog.greatest()` with `CASE` for empty `search_path`). Check remote migration history before applying against an initialized DB.
- **Invariants:** Never promote `accounts.role` from `raw_user_meta_data`; keep `supabase/` strictly SQL migrations (zero application code).
