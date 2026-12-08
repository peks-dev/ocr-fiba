# Web App (`packages/web`)

**Standalone Next.js 15 App Router UI (React 19, Tailwind CSS v4, `@supabase/ssr`, `sonner`) providing invite-only login, admin account/key management, and role-gated tester demos.**

Vercel deployment and CORS follow-up live in [docs/DEPLOYMENT.md](DEPLOYMENT.md). API endpoints live in [docs/API.md](API.md).

## Local Development & Verification

```bash
cd packages/web && cp .env.local.example .env.local && npm install && npm run dev   # -> http://localhost:3000
npm --prefix packages/web run lint && npm --prefix packages/web test && npm --prefix packages/web run build
```

## Environment Variables (`packages/web/src/lib/env.ts`)

| Variable | Scope | Required | Notes |
|---|---|---|---|
| `NEXT_PUBLIC_SUPABASE_URL` | Browser + Server | Yes | Supabase project URL. |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Browser + Server | Yes* | Legacy anon key (*or `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`). |
| `NEXT_PUBLIC_OCR_API_URL` | Browser + Server | Yes | `ocr-api` base URL (defaults to `http://localhost:8000` locally). |
| `NEXT_PUBLIC_SITE_URL` | Browser + Server | Optional | Canonical origin for invite `redirectTo` links. |
| `SUPABASE_SERVICE_KEY` | Server only | Yes | Used by `createAdminClient` for `/admin` and invite acceptance. |
| `AIRTABLE_TOKEN`, `AIRTABLE_BASE_ID`, `AIRTABLE_LEAGUE_TABLE` | Server only | Optional | Powers `packages/web/src/app/api/league/submissions/route.ts` (default table: `"League Submissions"`). |

## Routes & Server-Side Auth Gates

| Route group (`packages/web/src/app/`) | Auth & Role Enforcement | Purpose |
|---|---|---|
| `/` (`page.tsx`), `/login` (`login/page.tsx`) | Public (active users on `/login` redirect via `packages/web/src/middleware.ts`) | Landing page and email/password login (`auth-card.tsx`, `auth/login/route.ts`). |
| `/auth/callback`, `/auth/invite`, `/auth/accept-invite` | Session / invite token exchange | `invite-setup-card.tsx` + `POST /auth/accept-invite` calls `markCurrentAccountAccepted(user.id)` to activate account & update `admin_invitations`. |
| `/admin`, `/admin/api-keys` | `middleware.ts` + `requireAdminAccount()` in `admin/layout.tsx` & pages | Invite testers, list accounts, manage own keys (`api-keys-panel.tsx`) and user keys (`account-keys-panel.tsx`). |
| `/test/player`, `/test/referee`, `/test/club` | `middleware.ts` + `requireDemoAccess(demo)` in each demo's `layout.tsx` | Invite-only demos (`player` progress/history & quarter splits, `referee` capture/reconcile/submit/league, `club` roster/overview/players). Admins access all three. |
| `/api/league/submissions` | `authorizeDemoApiAccess("referee")` | Server-side Airtable proxy keeping credentials off the browser. |
| `/docs/quickstart` | `middleware.ts` + `requireCurrentUserAccount()` in `packages/web/src/app/docs/quickstart/page.tsx` | Authenticated API/MCP quickstart snippets. |

## Conventions & Invariants

- **App Router only:** Never introduce `pages/` routes; prefer Server Components (`'use client'` only for state/effects/browser APIs).
- **Supabase clients:** Always use `packages/web/src/lib/supabase/{server,client,admin,middleware}.ts` (`admin.ts` strictly server-side); never call `createClient` inline in components.
- **API calls (`packages/web/src/lib/api.ts`):** `apiFetch` and `uploadRun` send the signed-in Supabase session JWT (`Authorization: Bearer <access_token>`). Never add `OCR_ENGINE_API_KEY` or `ocr_live_` keys to Vercel or browser storage, and never prefix `SUPABASE_SERVICE_KEY` or `AIRTABLE_TOKEN` with `NEXT_PUBLIC_`.
- **Auth & effects hygiene:** Enforce auth gates in layouts (`packages/web/src/lib/auth/account.ts`) without duplicating checks in leaf pages; fetch session/key panels once on mount and refresh explicitly on mutations (no `useEffect` loops depending on unstable `session` objects); use `sonner` toasts (`app-toaster.tsx`) and `<Suspense>` for non-blocking server/search-param reads.
