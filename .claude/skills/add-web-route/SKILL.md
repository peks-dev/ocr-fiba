---
name: add-web-route
description: Use when adding or changing a Next.js page, layout, route handler, or demo in packages/web.
---

# Add a web route

Route groups, env vars, and conventions: `docs/WEB.md`. AGENTS.md rule 6 applies.

## Steps

1. **App Router only:** add `page.tsx` / `layout.tsx` / `route.ts` under `packages/web/src/app/` (a guardrail test rejects `pages/`). Server Components by default; `'use client'` only for state, effects, or browser APIs.
2. **Auth in layouts, once:** gate a route group in its `layout.tsx` with the helpers in `packages/web/src/lib/auth/account.ts` (`requireCurrentUserAccount`, `requireAdminAccount`, `requireDemoAccess`), mirroring `packages/web/src/app/test/referee/layout.tsx`, and, for a new protected top-level prefix, add it to the login redirect list in `packages/web/src/lib/supabase/middleware.ts` (today `/docs`, `/admin`, `/test`). Do not repeat the check in leaf pages. Route handlers authorize themselves (see `authorizeDemoApiAccess`).
3. **Supabase:** import clients only from `packages/web/src/lib/supabase/{server,client,admin,middleware}.ts`; `admin.ts` never in client components (guardrail tests).
4. **OCR API:** call it through `apiFetch` / `uploadRun` in `packages/web/src/lib/api.ts` with the session JWT. Never put `ocr_live_` keys, `OCR_ENGINE_API_KEY`, or tokens in browser storage, and never prefix server secrets with `NEXT_PUBLIC_` (guardrail tests).
5. **Effects hygiene:** no `useEffect` that depends on the unstable `session` object; fetch once on mount and refresh after mutations; use `sonner` toasts and `<Suspense>` for search params.
6. **Tests:** pure logic in `packages/web/tests/web-logic.test.ts`.
7. **Docs:** route row and any env var in `docs/WEB.md` (plus `packages/web/.env.local.example`).
8. Finish with the `ocr-change-workflow` gate; `./scripts/check` runs `lint`, `test`, and `build` because `packages/web` changed. Commit scope: `feat(web)`.
