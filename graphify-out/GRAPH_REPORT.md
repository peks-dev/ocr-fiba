# Graph Report - ocr-fiba  (2027-01-02)

## Corpus Check
- 288 files · ~134,615 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2903 nodes · 7575 edges · 124 communities (104 shown, 20 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 711 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3b248779`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- cn
- test_guardrails.py
- progress-client.tsx
- output_builder.py
- RunRepository
- create_app
- api.ts
- devDependencies
- ProviderInvalidResponseError
- CorrectionRule
- ocr_engine_core/orientation.py
- dependencies
- HttpJsonProvider
- create_warning
- resolve_orientation_model
- ApiTest
- reconcile-sections.tsx
- PipelineConfig
- compilerOptions
- Any
- team_markdown_parser.py
- OcrApiClient
- runs.py
- _raw_game
- McpTokenVerifier
- package.json
- OcrApiError
- admin.py
- validation/__init__.py
- .submit_full_pipeline
- reconcile-client.tsx
- Correction
- include
- server.py
- rules.py
- RunTracer
- account.ts
- FakeResponse
- Core Engine (`packages/core-engine`)
- referee.py
- smoke_async_api.py
- enhancer.py
- lucide-react
- referee-demo/capture-client.tsx
- test_phase1_robustness.py
- supabase/middleware.ts
- progressive_rules.py
- referee-demo/types.ts
- test_grid_removal.py
- _cache_get
- next-themes
- GeminiProvider
- app-shell.tsx
- demo-header.tsx
- cv_progressive_score.py
- history-client.tsx
- test_docs_links.py
- submit-client.tsx
- quarter-breakdown.ts
- TokenUsage
- ValidationEngine
- deploy_cloudrun.sh
- preprocessor.py
- pull_request_template.md
- tools.py
- ValidationPlugin
- sonner
- schemas/__init__.py
- BoundingBox
- @supabase/ssr
- OcrToolbox
- club-demo/result-utils.ts
- FibaOcrPipeline
- build_final_output
- check_git_conventions.py
- submissions/route.ts
- Extractor
- coerce_int
- single-player-demo/capture-client.tsx
- tailwind-merge
- origin.ts
- CorrectionEngine
- OpenrouterProvider
- main
- get_api_settings
- app/layout.tsx
- evaluate_header.py
- evaluate_player_fouls.py
- evaluate_progressive_score.py
- evaluate_team_identity.py
- check
- running-score.tsx
- evaluate_entry_marks.py
- evaluate_player_points.py
- eslint.config.mjs
- ocr-engine-workspace
- main
- evaluation/__init__.py
- ocr_engine_api/__init__.py
- services/__init__.py
- next.config.ts
- postcss.config.mjs
- graphify-check script
- graphify-update
- setup-graphify
- admin/page.tsx
- commit-msg
- pre-commit
- pre-push
- install-git-hooks
- quickstart/page.tsx
- resolve_provider_api_key
- main.py
- is_api_key_request
- sanitize_for_public_response
- http_exception_handler
- image_utils.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 124 edges
2. `OcrToolbox` - 93 edges
3. `TokenUsage` - 76 edges
4. `cn()` - 67 edges
5. `OcrApiClient` - 63 edges
6. `RunRepository` - 55 edges
7. `Extractor` - 51 edges
8. `Correction` - 48 edges
9. `RunTracer` - 47 edges
10. `RunContext` - 46 edges

## Surprising Connections (you probably didn't know these)
- `CorsOriginsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `ServerDefaultsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `CorsOriginsTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py

## Import Cycles
- None detected.

## Communities (124 total, 20 thin omitted)

### Community 0 - "cn"
Cohesion: 0.11
Nodes (30): PointsBar, PointsBars(), isOddQuarter(), QuarterLabel(), QuarterPoints(), INITIAL_STORE, OverviewClient(), computePlayerTotals() (+22 more)

### Community 1 - "test_guardrails.py"
Cohesion: 0.05
Nodes (36): AST, AsyncFunctionDef, FunctionDef, Module, ApiCoreContractTests, _call_names(), CoreDisciplineTests, _decorator_names() (+28 more)

### Community 2 - "progress-client.tsx"
Cohesion: 0.22
Nodes (14): PointsShare(), ProgressClient(), TrendRow(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS (+6 more)

### Community 3 - "output_builder.py"
Cohesion: 0.08
Nodes (43): _coerce_bool(), _compute_points_from_running_score(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+35 more)

### Community 4 - "RunRepository"
Cohesion: 0.09
Nodes (15): run_links(), _is_relative_to(), _list_input_files(), Exception, Path, Reconcile orphaned queued/running statuses when a worker crashed or timed out., Filesystem-backed access to OCR run records., Validate run_id syntax and ensure no run directory already exists for it. (+7 more)

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (36): create_app(), client_key(), create_rate_limit_store(), is_run_creation(), MemoryRateLimitStore, parse_consume_rate_limit_payload(), Any, Exception (+28 more)

### Community 6 - "api.ts"
Cohesion: 0.09
Nodes (39): metadata, AccountKeysPanel(), ApiKeyList(), NewApiKeyDialog(), ApiKeysPanel(), PageHeader(), AccountRecord, ApiEnvelope (+31 more)

### Community 7 - "devDependencies"
Cohesion: 0.12
Nodes (17): eslint, eslint-config-next, devDependencies, eslint, eslint-config-next, tailwindcss, @tailwindcss/postcss, @types/node (+9 more)

### Community 8 - "ProviderInvalidResponseError"
Cohesion: 0.05
Nodes (71): Execute OCR runs and update filesystem-backed status., RunExecutor, ConfigurationError, InputError, OcrEngineError, ProviderAuthError, ProviderConnectionError, ProviderError (+63 more)

### Community 9 - "CorrectionRule"
Cohesion: 0.15
Nodes (21): CorrectionRule, ABC, Base types for the cross-section correction phase.  A correction rule infers a m, Base class for correction rules.      Every rule must define:     - name: unique, CorrectionMode, ProgressiveRunningScoreRule, Fix one misread running score that breaks the 1..3 point steps.      Candidates, BoxScoreFromProgressiveRule (+13 more)

### Community 10 - "ocr_engine_core/orientation.py"
Cohesion: 0.07
Nodes (46): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _call_llm_fallback(), detect_and_fix_orientation() (+38 more)

### Community 11 - "dependencies"
Cohesion: 0.13
Nodes (15): class-variance-authority, clsx, next, dependencies, class-variance-authority, clsx, next, radix-ui (+7 more)

### Community 12 - "HttpJsonProvider"
Cohesion: 0.08
Nodes (18): HttpJsonProvider, Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text., Extract ``choices[0].message.content`` from an OpenAI-style response.          R (+10 more)

### Community 13 - "create_warning"
Cohesion: 0.09
Nodes (28): create_warning(), Create a standardized validation warning., AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts() (+20 more)

### Community 14 - "resolve_orientation_model"
Cohesion: 0.20
Nodes (10): default_orientation_model_for_provider(), OrientationProvider, Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``).      Accepts ``", Return the default decision model for an orientation provider., Resolve ``OCR_ORIENTATION_MODEL`` based on orientation provider defaults., Resolve ``OCR_ORIENTATION_FALLBACK_PROVIDER`` into ``(is_set, provider)``., Return ``(provider, model, api_key)`` for orientation decision fallback., resolve_optional_orientation_provider() (+2 more)

### Community 15 - "ApiTest"
Cohesion: 0.09
Nodes (24): File, FileResponse, Form, ge, le, is_authorized(), delete_run(), get_run() (+16 more)

### Community 16 - "reconcile-sections.tsx"
Cohesion: 0.11
Nodes (40): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatLeaders(), formatUnassignedReasons(), GameFlow(), HeaderSection(), matchWinner(), PlayerFlag() (+32 more)

### Community 17 - "PipelineConfig"
Cohesion: 0.07
Nodes (32): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable. (+24 more)

### Community 18 - "compilerOptions"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 20 - "team_markdown_parser.py"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 21 - "OcrApiClient"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "runs.py"
Cohesion: 0.12
Nodes (25): BaseModel, FastAPI, engine_error_response(), error_response(), Any, HTTPException, apply_server_defaults(), build_config() (+17 more)

### Community 23 - "_raw_game"
Cohesion: 0.06
Nodes (31): _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest, EnteredFromActivityTest, _ExplodingRule (+23 more)

### Community 24 - "McpTokenVerifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "package.json"
Cohesion: 0.20
Nodes (9): name, private, scripts, build, dev, lint, start, test (+1 more)

### Community 26 - "OcrApiError"
Cohesion: 0.15
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "admin.py"
Cohesion: 0.07
Nodes (50): delete_api_key(), find_active_key_by_hash(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys() (+42 more)

### Community 28 - "validation/__init__.py"
Cohesion: 0.11
Nodes (25): compute_confidence(), determine_match_status(), Any, Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status. (+17 more)

### Community 29 - ".submit_full_pipeline"
Cohesion: 0.33
Nodes (4): Future, Any, Path, Submit a local/preview run without holding the HTTP response open.

### Community 30 - "reconcile-client.tsx"
Cohesion: 0.10
Nodes (28): readDraft(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, CONFIDENCE_LEVEL, CONFIDENCE_SECTIONS (+20 more)

### Community 31 - "Correction"
Cohesion: 0.08
Nodes (45): Correction, Any, One inferred change to the extracted result, with its original reading kept., Write high-confidence values into ``data`` and return one ``Correction`` per fin, CorrectionOutcome, _finding_key(), Correction Engine — runs the ordered correction rules on a built result.  Runs b, Identity of a finding across passes: the rule, the field, and the value it propo (+37 more)

### Community 32 - "include"
Cohesion: 0.09
Nodes (22): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+14 more)

### Community 33 - "server.py"
Cohesion: 0.13
Nodes (13): FastMCP, auth_from_env(), Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "rules.py"
Cohesion: 0.16
Nodes (32): Counter, boundaries_marked(), extra_points(), final_score(), final_score_corroborated(), footer_section(), numbers_look_alike(), player_label() (+24 more)

### Community 35 - "RunTracer"
Cohesion: 0.05
Nodes (50): ArtifactStore, _guess_image_mime_type(), Any, Path, Helpers for recording OCR run artifacts., Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path. (+42 more)

### Community 36 - "account.ts"
Cohesion: 0.17
Nodes (18): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+10 more)

### Community 37 - "FakeResponse"
Cohesion: 0.21
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.05
Nodes (38): Composition Root (`main.py`), Environment Variables (`settings.py`, `main.py`), Error Envelopes (`errors.py`), HTTP API (`packages/api`), HTTP Endpoints, Invariants, Layered Auth, Caches & Troubleshooting, Rate Limiting & Async Run Persistence (+30 more)

### Community 39 - "referee.py"
Cohesion: 0.25
Nodes (6): PlayerPointsSumPlugin, Any, Referee use-case validation plugins — checks useful for officials verifying the, Validate that sum of individual player points equals team final score., Validate that the declared winner has the higher final score., WinnerConsistencyPlugin

### Community 40 - "smoke_async_api.py"
Cohesion: 0.07
Nodes (51): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values() (+43 more)

### Community 41 - "enhancer.py"
Cohesion: 0.17
Nodes (19): _apply_clahe(), _apply_gamma(), _enhance_image(), enhance_sections(), _normalize_grid_mode(), ndarray, Path, Enhancer — Image preprocessing phase for FIBA section crops.  Applies three enha (+11 more)

### Community 43 - "referee-demo/capture-client.tsx"
Cohesion: 0.27
Nodes (5): CaptureClient(), RULE_GROUPS, PanelSkeleton(), rememberSheetImage(), useOcrRunCapture()

### Community 44 - "test_phase1_robustness.py"
Cohesion: 0.15
Nodes (7): MatchStatusTest, PeriodReassignmentTest, Regression tests for Phase 1 robustness fixes (B2, B3, B4)., B2 — null usage fields must not break token aggregation., B3 — string/odd score types must not crash build_final_output., B4 — warnings without a 'severity' key must not raise KeyError., TokenUsageCoercionTest

### Community 45 - "supabase/middleware.ts"
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "progressive_rules.py"
Cohesion: 0.14
Nodes (24): players_match_progressive(), Running score of every mark as an int, or None when unreadable., True when every mark is readable and adds 1..3 points to the previous one., True when a running-score sequence has valid steps and agrees with the footer., Map each readable jersey number to its player index, or None if a number repeats, True when every player's 1/2/3-point counts equal their progressive marks., running_score_values(), scores_fit_footer() (+16 more)

### Community 47 - "referee-demo/types.ts"
Cohesion: 0.09
Nodes (23): createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueValidationResult, ConfidenceLevel, ConfidenceSummary (+15 more)

### Community 48 - "test_grid_removal.py"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Remove grid lines via inpainting but restore colored ink pixels afterward. (+8 more)

### Community 49 - "_cache_get"
Cohesion: 0.27
Nodes (5): _cache_get(), _cache_set(), Return (account_id, status) from cache if present and not expired., Store a validated key in the bounded cache., ApiKeyCacheTest

### Community 51 - "GeminiProvider"
Cohesion: 0.13
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "app-shell.tsx"
Cohesion: 0.22
Nodes (11): AdminLayout(), AdminPage(), inviteTester(), redirectWithMessage(), DocsLayout(), TestLayout(), AppShell(), CurrentUserAccount (+3 more)

### Community 53 - "demo-header.tsx"
Cohesion: 0.18
Nodes (13): ClubDemoLayout(), metadata, tabs, metadata, SinglePlayerDemoLayout(), tabs, metadata, RefereeDemoLayout() (+5 more)

### Community 54 - "cv_progressive_score.py"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "history-client.tsx"
Cohesion: 0.07
Nodes (33): metadata, metadata, NotFound(), AuthCard(), getSafeNextPath(), AuthFrame(), AuthHeading(), Brand() (+25 more)

### Community 56 - "test_docs_links.py"
Cohesion: 0.19
Nodes (16): DocsLinksTest, expand_brace_path(), extract_cited_repo_paths(), extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path (+8 more)

### Community 57 - "submit-client.tsx"
Cohesion: 0.12
Nodes (27): buildSubmissionPayload(), text(), buildPreview(), SubmitClient(), IssueSeverity, FieldProps, NumberField(), Scoreboard() (+19 more)

### Community 58 - "quarter-breakdown.ts"
Cohesion: 0.11
Nodes (26): extractClubQuarterScores(), computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal(), extractTeamRegulationQuarters() (+18 more)

### Community 59 - "TokenUsage"
Cohesion: 0.06
Nodes (23): Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:, Represents token usage from a model call., Build TokenUsage from another TokenUsage, ProviderUsage, dict, or None., TokenUsage, GlmProvider (+15 more)

### Community 60 - "ValidationEngine"
Cohesion: 0.17
Nodes (7): Any, Runs selected validation plugins against extracted data.      Usage:         # D, Run all selected plugins against the data.          Adds 'validation_warnings' a, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "deploy_cloudrun.sh"
Cohesion: 0.08
Nodes (40): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), Database Objects, Migration History & Ops Notes, Supabase Schema & Migrations (`supabase/`), find_user_by_email() (+32 more)

### Community 62 - "preprocessor.py"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 64 - "tools.py"
Cohesion: 0.36
Nodes (15): OcrApiError, _async_next_actions(), _error_next_actions(), _failed_run_response(), handle_api_error(), inspect_run(), poll_run(), process_submit_response() (+7 more)

### Community 65 - "ValidationPlugin"
Cohesion: 0.10
Nodes (17): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, Run validations on extracted data. Returns a list of warnings., ValidationPlugin, PlayerFoulsPlugin, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule)., Validate that teams do not exceed 4 team fouls per quarter (FIBA rule). (+9 more)

### Community 67 - "schemas/__init__.py"
Cohesion: 0.39
Nodes (8): _convert_dict(), _convert_node(), _convert_type(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Convert a canonical (Interfaze) JSON schema to Gemini format.      Key differenc, _to_gemini_schema()

### Community 68 - "BoundingBox"
Cohesion: 0.08
Nodes (23): Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box., Normalize section names, handling common aliases. (+15 more)

### Community 70 - "OcrToolbox"
Cohesion: 0.04
Nodes (54): OrientationMode, Raise configuration errors before a run is accepted, not in the background., Batch runner: process the entire FIBA scoresheet dataset through the pipeline., CorrectionMode, Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``). (+46 more)

### Community 71 - "club-demo/result-utils.ts"
Cohesion: 0.08
Nodes (48): CaptureClient(), INITIAL_STORE, findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity() (+40 more)

### Community 72 - "FibaOcrPipeline"
Cohesion: 0.07
Nodes (39): find_image(), main(), Path, Find the .jpg image inside a sheet directory., main(), _output_error(), _output_success(), Entry point for running the FIBA OCR pipeline with model selection. (+31 more)

### Community 73 - "build_final_output"
Cohesion: 0.30
Nodes (8): build_final_output(), _normalize_judge_name(), Build the final output JSON from extraction results.      Applies normalization, Normalize judge name: lowercase, strip whitespace, remove dots.      FIBA scores, _player(), QuarterBreakdownTest, _quarters(), Unit tests for Phase 1 per-player quarter scoring breakdown and period isolation

### Community 74 - "check_git_conventions.py"
Cohesion: 0.70
Nodes (4): check_branch(), check_subject(), first_line(), main()

### Community 75 - "submissions/route.ts"
Cohesion: 0.40
Nodes (9): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), validateLeagueSubmissionPayload() (+1 more)

### Community 76 - "Extractor"
Cohesion: 0.07
Nodes (35): ExtractionError, PipelineError, Error genérico durante una fase del pipeline., Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Extractor, Any (+27 more)

### Community 77 - "coerce_int"
Cohesion: 0.21
Nodes (20): Reassign period numbers in progressive_score using footer quarter scores.      T, _reassign_periods_from_footer(), annotate_team_quarter_scoring(), _build_quarter_leaders(), coerce_int(), _empty_quarter_bucket(), _empty_unassigned_by_quarter(), _empty_unassigned_reasons() (+12 more)

### Community 78 - "single-player-demo/capture-client.tsx"
Cohesion: 0.15
Nodes (21): CaptureClient(), createSavedGame(), extractPlayers(), extractTeamPlayers(), formatFinalScore(), formatGameTitle(), normalizeText(), toDemoPlayer() (+13 more)

### Community 80 - "origin.ts"
Cohesion: 0.39
Nodes (8): cleanHost(), firstHeaderValue(), HeaderReader, isLocalHost(), OriginEnv, parseHttpOrigin(), resolveAppOrigin(), withHttpsScheme()

### Community 81 - "CorrectionEngine"
Cohesion: 0.22
Nodes (8): CorrectionEngine, Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 83 - "OpenrouterProvider"
Cohesion: 0.23
Nodes (6): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon., AgenticCapabilityTest, P3 — capability detection is cached per provider class.

### Community 85 - "main"
Cohesion: 0.83
Nodes (3): load_baseline(), main(), run_mypy()

### Community 87 - "get_api_settings"
Cohesion: 0.09
Nodes (11): ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins(), Path, Parse comma-separated CORS origins from environment., True when the service-role client can be constructed (URL + service key)., resolve_runs_dir() (+3 more)

### Community 88 - "app/layout.tsx"
Cohesion: 0.28
Nodes (5): metadata, textFont, viewport, AppToaster(), ThemeProvider()

### Community 91 - "evaluate_header.py"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), main(), _norm(), Any, Evaluate header extraction against ground truth.  Usage:     python evaluation/e

### Community 92 - "evaluate_player_fouls.py"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _foul_family(), main(), Any, Evaluate individual player foul extraction against ground truth.  This focuses o

### Community 93 - "evaluate_progressive_score.py"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _events_by_running_score(), main(), Any, Evaluate progressive_score extraction against ground truth.  Reports running_sco

### Community 94 - "evaluate_team_identity.py"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), main(), _norm(), Any, Evaluate team/player identity extraction against ground truth.  Focuses on team.

### Community 96 - "running-score.tsx"
Cohesion: 0.21
Nodes (11): metadata, Basket, JerseyCell(), Mark, marksByScore(), penText(), quarterTotal(), RunningScoreArt() (+3 more)

### Community 97 - "evaluate_entry_marks.py"
Cohesion: 0.50
Nodes (4): evaluate_sheet(), main(), Any, Evaluate player entered/started extraction against ground truth.  Usage:     pyt

### Community 98 - "evaluate_player_points.py"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _get_point_count(), main(), Any, Evaluate player points extraction against ground truth.  Usage:     python evalu

### Community 99 - "eslint.config.mjs"
Cohesion: 0.40
Nodes (4): compat, __dirname, eslintConfig, __filename

### Community 100 - "ocr-engine-workspace"
Cohesion: 0.60
Nodes (5): ocr-engine-api, ocr-engine-cli, ocr-engine-core, ocr-engine-mcp, ocr-engine-workspace

### Community 101 - "main"
Cohesion: 0.43
Nodes (7): fail(), is_sensitive(), main(), md5_file(), Any, Path, source_locations()

### Community 118 - "admin/page.tsx"
Cohesion: 0.11
Nodes (20): demoInfo, metadata, Capture, CapturePanel(), COPY, SheetPicker(), ACCEPTED_IMAGE_TYPES, extractRunError() (+12 more)

### Community 126 - "quickstart/page.tsx"
Cohesion: 0.29
Nodes (4): metadata, steps, CodeBlock(), siteConfig

### Community 129 - "resolve_provider_api_key"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 131 - "main.py"
Cohesion: 0.10
Nodes (27): forbidden_response(), is_auth_exempt(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set() (+19 more)

### Community 132 - "is_api_key_request"
Cohesion: 0.33
Nodes (4): is_api_key_request(), Request, Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th, IsApiKeyRequestTest

### Community 133 - "sanitize_for_public_response"
Cohesion: 0.29
Nodes (6): _public_error(), Any, Remove filesystem paths and provider response bodies from API responses in produ, Drop the raw text of unexpected exceptions, which may hold host paths., _sanitize(), sanitize_for_public_response()

### Community 134 - "http_exception_handler"
Cohesion: 0.29
Nodes (8): http_exception_handler(), JSONResponse, Request, Serve every HTTP error with a top-level ``error``, keeping FastAPI's ``detail``., Give FastAPI request validation failures the standard envelope., validation_exception_handler(), RequestValidationError, StarletteHTTPException

### Community 135 - "image_utils.py"
Cohesion: 0.14
Nodes (20): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, load_dotenv() (+12 more)

## Knowledge Gaps
- **215 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+210 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PipelineConfig` connect `PipelineConfig` to `test_guardrails.py`, `OcrToolbox`, `ProviderInvalidResponseError`, `FibaOcrPipeline`, `ocr_engine_core/orientation.py`, `Extractor`, `resolve_orientation_model`, `GeminiProvider`, `runs.py`, `_raw_game`, `.submit_full_pipeline`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Why does `OcrApiClient` connect `OcrApiClient` to `tools.py`, `server.py`, `RunTracer`, `RunRepository`, `FakeResponse`, `ProviderInvalidResponseError`, `McpTokenVerifier`, `OcrApiError`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Why does `TokenUsage` connect `TokenUsage` to `RunTracer`, `BoundingBox`, `OcrToolbox`, `ProviderInvalidResponseError`, `ocr_engine_core/orientation.py`, `Extractor`, `HttpJsonProvider`, `test_phase1_robustness.py`, `PipelineConfig`, `GeminiProvider`, `OpenrouterProvider`, `Correction`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 62 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `ConfigurationError`) actually correct?**
  _`PipelineConfig` has 62 INFERRED edges - model-reasoned connections that need verification._
- **Are the 61 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 61 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `ApiErrorContractTest`) actually correct?**
  _`OcrApiClient` has 17 INFERRED edges - model-reasoned connections that need verification._