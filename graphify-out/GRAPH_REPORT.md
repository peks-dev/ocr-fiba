# Graph Report - ocr-fiba  (2026-12-18)

## Corpus Check
- 260 files · ~129,183 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2742 nodes · 6724 edges · 128 communities (111 shown, 17 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 526 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `81306abd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- players-client.tsx
- test_guardrails.py
- progress-client.tsx
- output_builder.py
- RunRepository
- create_app
- api.ts
- devDependencies
- Extractor
- _FakeReader
- ocr_engine_core/orientation.py
- DocstrangeProvider
- HttpJsonProvider
- core.py
- detect_orientation
- runs.py
- reconcile-sections.tsx
- PipelineConfig
- compilerOptions
- OcrEngineError
- team_markdown_parser.py
- OcrApiClient
- pipeline_options.py
- _raw_game
- McpTokenVerifier
- reconcile-client.tsx
- OcrApiError
- error_response
- validation/__init__.py
- Path
- sections.ts
- verification.py
- include
- server.py
- rules.py
- OcrToolbox
- account.ts
- FakeResponse
- Core Engine (`packages/core-engine`)
- create_warning
- smoke_async_api.py
- preprocessor.py
- progressive_rules.py
- web-logic.test.ts
- test_phase1_robustness.py
- supabase/middleware.ts
- Correction
- referee-demo/types.ts
- test_grid_removal.py
- auth_api_key.py
- image_utils.py
- GeminiProvider
- nav.tsx
- requireDemoAccess
- cv_progressive_score.py
- invite-setup-card.tsx
- test_docs_links.py
- validation.ts
- quarter-breakdown.ts
- single-player-demo/ui.tsx
- ValidationEngine
- deploy_cloudrun.sh
- test_correction.py
- pull_request_template.md
- tools.py
- ValidationPlugin
- resolve_orientation_mode
- load_schema
- CroppingError
- resolve_default_extractor_reasoning
- TokenUsage
- club-demo/result-utils.ts
- use-ocr-run-capture.ts
- _RecordingProvider
- check_git_conventions.py
- submissions/route.ts
- ._extract_section_with_provider
- coerce_int
- single-player-demo/capture-client.tsx
- club-demo/storage.ts
- origin.ts
- .correct
- _JevDecisionError
- OpenrouterProvider
- name-match.ts
- main
- resolve_correction_mode
- get_api_settings
- app/layout.tsx
- .from_config
- create_orientation_thumbnail
- evaluate_header.py
- evaluate_player_fouls.py
- evaluate_progressive_score.py
- evaluate_team_identity.py
- check
- login/page.tsx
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
- BaselineTest
- commit-msg
- CorrectionEngine
- pre-commit
- pre-push
- install-git-hooks
- ProviderInvalidResponseError
- env.ts
- CorrectionModeConfigTest
- main.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 107 edges
2. `OcrToolbox` - 81 edges
3. `TokenUsage` - 75 edges
4. `OcrApiClient` - 52 edges
5. `Correction` - 48 edges
6. `RunRepository` - 44 edges
7. `HttpJsonProvider` - 42 edges
8. `Extractor` - 39 edges
9. `ToolResult` - 39 edges
10. `_raw_game()` - 38 edges

## Surprising Connections (you probably didn't know these)
- `PathInputTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `ServerDefaultsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `ServerDefaultsTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `SupabaseRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py

## Import Cycles
- None detected.

## Communities (128 total, 17 thin omitted)

### Community 0 - "players-client.tsx"
Cohesion: 0.13
Nodes (16): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+8 more)

### Community 1 - "test_guardrails.py"
Cohesion: 0.05
Nodes (36): AST, AsyncFunctionDef, FunctionDef, Module, ApiCoreContractTests, _call_names(), CoreDisciplineTests, _decorator_names() (+28 more)

### Community 2 - "progress-client.tsx"
Cohesion: 0.16
Nodes (13): ProgressClient(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS, PeriodSummary, roundOneDecimal() (+5 more)

### Community 3 - "output_builder.py"
Cohesion: 0.05
Nodes (57): build_final_output(), _coerce_bool(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+49 more)

### Community 4 - "RunRepository"
Cohesion: 0.07
Nodes (21): Future, run_links(), Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor, _is_relative_to() (+13 more)

### Community 5 - "create_app"
Cohesion: 0.05
Nodes (37): create_app(), client_key(), create_rate_limit_store(), is_run_creation(), MemoryRateLimitStore, parse_consume_rate_limit_payload(), Any, Exception (+29 more)

### Community 6 - "api.ts"
Cohesion: 0.11
Nodes (31): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountRecord, ApiEnvelope, apiFetch(), ApiKeyRecord (+23 more)

### Community 7 - "devDependencies"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "Extractor"
Cohesion: 0.13
Nodes (22): ProviderAuthError, ProviderError, ProviderRateLimitError, ProviderServerError, Error originado en un provider de IA externo., Error de autenticación (401/403) — API key inválida o sin permisos., Rate limit excedido (429) — reintentable con backoff., Error del lado del servidor (5xx) — reintentable. (+14 more)

### Community 9 - "_FakeReader"
Cohesion: 0.28
Nodes (6): _FakeReader, _misread_running_score_game(), ProgressiveCellRereadTest, Panteras' mark at 15 reads 51 and Bea's box score is misread, so only a re-read, Answers cell re-reads from a fixed table: (team_key, score) -> (marked, number)., _reread()

### Community 10 - "ocr_engine_core/orientation.py"
Cohesion: 0.09
Nodes (40): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _call_llm_fallback(), detect_and_fix_orientation() (+32 more)

### Community 11 - "DocstrangeProvider"
Cohesion: 0.15
Nodes (14): Whether a provider's structured_completion accepts agentic_mode.      Cached per, _supports_agentic_mode(), DocstrangeProvider, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp (+6 more)

### Community 12 - "HttpJsonProvider"
Cohesion: 0.07
Nodes (22): ProviderConnectionError, ProviderTimeoutError, Timeout en la llamada al provider — reintentable., Error de conexión (DNS, network unreachable) — reintentable., HttpJsonProvider, Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter. (+14 more)

### Community 13 - "core.py"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "detect_orientation"
Cohesion: 0.26
Nodes (7): detect_orientation(), Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., _FakeProvider, GeminiDecisionOrientationTest, _mock_jev_http_response(), OrientationDetectorClientTest, Unit and integration tests for automatic EXIF + 0/90/180/270 orientation support

### Community 15 - "runs.py"
Cohesion: 0.07
Nodes (38): File, FileResponse, Form, ge, le, HTTPException, unsupported_upload_type_error(), Any (+30 more)

### Community 16 - "reconcile-sections.tsx"
Cohesion: 0.17
Nodes (28): collectSuspiciousProgressiveIndices(), FooterScoreSection(), HeaderSection(), matchWinner(), ProgressiveScoreSection(), QUARTERS, SectionProps, TeamFoulsSection() (+20 more)

### Community 17 - "PipelineConfig"
Cohesion: 0.10
Nodes (10): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable. (+2 more)

### Community 18 - "compilerOptions"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "OcrEngineError"
Cohesion: 0.13
Nodes (11): ConfigurationError, InputError, OcrEngineError, Any, Exception, Serializar al formato de respuesta de error estandarizado., Error en la configuración del pipeline (.env, providers, API keys)., Error con la imagen de entrada (no existe, corrupta, formato inválido). (+3 more)

### Community 20 - "team_markdown_parser.py"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 21 - "OcrApiClient"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "pipeline_options.py"
Cohesion: 0.19
Nodes (11): BaseModel, FastAPI, engine_error_response(), HTTPException, apply_server_defaults(), build_config(), parse_options_json(), Fill cropper/extractor defaults from server env when the client did not set them (+3 more)

### Community 23 - "_raw_game"
Cohesion: 0.13
Nodes (11): _applied(), BoxScoreFromProgressiveTest, EnteredFromActivityTest, FooterRulesTest, ProgressivePlayerTest, ProgressiveRunningScoreTest, A fully consistent game: Panteras 16 - Mambas 5., _raw_game() (+3 more)

### Community 24 - "McpTokenVerifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "reconcile-client.tsx"
Cohesion: 0.15
Nodes (14): readDraft(), pluginsFromWarnings(), ReconcileClient(), formatFinalScore(), gameTitle(), nextSectionId(), buildPreview(), SubmitClient() (+6 more)

### Community 26 - "OcrApiError"
Cohesion: 0.15
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "error_response"
Cohesion: 0.10
Nodes (38): delete_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), list_accounts(), list_api_keys(), List all accounts (admin use). Emails are included for the admin picker., Insert a new API key record in Supabase and return the stored row., Delete an API key row. Returns the deleted row when available. (+30 more)

### Community 28 - "validation/__init__.py"
Cohesion: 0.12
Nodes (25): compute_confidence(), determine_match_status(), Any, Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status. (+17 more)

### Community 29 - "Path"
Cohesion: 0.17
Nodes (10): DetectionMeta, Metadata from a detection call., normalize_exif_orientation(), Materialize EXIF orientation into real pixels and save without EXIF tags.      A, _is_red_rgb(), _make_marked_upright_rgb(), ndarray, Path (+2 more)

### Community 30 - "sections.ts"
Cohesion: 0.19
Nodes (13): ReconcileSectionEditor(), buildSheetSections(), firstActionableSection(), SECTION_ORDER, sectionFromIssue(), sectionMeta(), sectionWeight(), severityWeight() (+5 more)

### Community 31 - "verification.py"
Cohesion: 0.10
Nodes (31): _agrees(), _apply_option(), _cell_score(), CellQuery, CellReading, CellReadResult, _cells(), cells_by_team_label() (+23 more)

### Community 32 - "include"
Cohesion: 0.09
Nodes (22): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+14 more)

### Community 33 - "server.py"
Cohesion: 0.13
Nodes (13): FastMCP, auth_from_env(), Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "rules.py"
Cohesion: 0.15
Nodes (33): Counter, boundaries_marked(), extra_points(), final_score(), final_score_corroborated(), footer_section(), numbers_look_alike(), progressive_breakdown() (+25 more)

### Community 35 - "OcrToolbox"
Cohesion: 0.05
Nodes (54): ArtifactStore, _guess_image_mime_type(), Any, Path, Helpers for recording OCR run artifacts., Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path. (+46 more)

### Community 36 - "account.ts"
Cohesion: 0.14
Nodes (24): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), POST(), getSafeNextPath(), LoginPayload, POST() (+16 more)

### Community 37 - "FakeResponse"
Cohesion: 0.21
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.05
Nodes (37): Composition Root (`main.py`), Environment Variables (`settings.py`, `main.py`), Error Envelopes (`errors.py`), HTTP API (`packages/api`), HTTP Endpoints, Invariants, Layered Auth, Caches & Troubleshooting, Rate Limiting & Async Run Persistence (+29 more)

### Community 39 - "create_warning"
Cohesion: 0.13
Nodes (14): create_warning(), Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule)., Validate that teams do not exceed 4 team fouls per quarter (FIBA rule)., TeamFoulsPlugin (+6 more)

### Community 40 - "smoke_async_api.py"
Cohesion: 0.07
Nodes (51): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values() (+43 more)

### Community 41 - "preprocessor.py"
Cohesion: 0.06
Nodes (55): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, _apply_clahe() (+47 more)

### Community 42 - "progressive_rules.py"
Cohesion: 0.16
Nodes (21): player_label(), players_match_progressive(), Running score of every mark as an int, or None when unreadable., True when every mark is readable and adds 1..3 points to the previous one., True when a running-score sequence has valid steps and agrees with the footer., Map each readable jersey number to its player index, or None if a number repeats, True when every player's 1/2/3-point counts equal their progressive marks., running_score_values() (+13 more)

### Community 43 - "web-logic.test.ts"
Cohesion: 0.18
Nodes (11): formatFileSize(), buttonLabel(), CaptureClient(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin (+3 more)

### Community 44 - "test_phase1_robustness.py"
Cohesion: 0.20
Nodes (5): MatchStatusTest, Regression tests for Phase 1 robustness fixes (B2, B3, B4)., B2 — null usage fields must not break token aggregation., B4 — warnings without a 'severity' key must not raise KeyError., TokenUsageCoercionTest

### Community 45 - "supabase/middleware.ts"
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Correction"
Cohesion: 0.11
Nodes (37): Correction, CorrectionRule, ABC, Any, Base types for the cross-section correction phase.  A correction rule infers a m, One inferred change to the extracted result, with its original reading kept., Base class for correction rules.      Every rule must define:     - name: unique, Write high-confidence values into ``data`` and return one ``Correction`` per fin (+29 more)

### Community 47 - "referee-demo/types.ts"
Cohesion: 0.09
Nodes (24): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueValidationResult, ConfidenceLevel (+16 more)

### Community 48 - "test_grid_removal.py"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Remove grid lines via inpainting but restore colored ink pixels afterward. (+8 more)

### Community 49 - "auth_api_key.py"
Cohesion: 0.08
Nodes (23): find_active_key_by_hash(), generate_api_key(), hash_api_key(), Find an active API key by its hash. Returns the key row or None., Fire-and-forget update of last_used_at for an API key., Generate an OCR API key and return (raw_key, key_hash, key_prefix).      The raw, Return the SHA-256 hash of an API key., update_last_used_at() (+15 more)

### Community 50 - "image_utils.py"
Cohesion: 0.08
Nodes (29): find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., main(), _output_error(), _output_success() (+21 more)

### Community 51 - "GeminiProvider"
Cohesion: 0.14
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "nav.tsx"
Cohesion: 0.16
Nodes (10): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+2 more)

### Community 53 - "requireDemoAccess"
Cohesion: 0.17
Nodes (10): ClubDemoLayout(), metadata, metadata, PlayerDemoLayout(), metadata, RefereeDemoLayout(), DemoTabs(), DemoTabs() (+2 more)

### Community 54 - "cv_progressive_score.py"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "invite-setup-card.tsx"
Cohesion: 0.18
Nodes (8): AccountPayload, AccountRole, AssignedDemo, demoHomePaths, demoLabels, destinationForAccount(), InviteSetupCard(), InviteStatus

### Community 56 - "test_docs_links.py"
Cohesion: 0.19
Nodes (16): DocsLinksTest, expand_brace_path(), extract_cited_repo_paths(), extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path (+8 more)

### Community 57 - "validation.ts"
Cohesion: 0.23
Nodes (17): buildSubmissionPayload(), computeReconciliation(), ENGINE_WARNING_TITLES, engineTitle(), finalScore(), normalize(), normalizeSeverity(), playerPointsSum() (+9 more)

### Community 58 - "quarter-breakdown.ts"
Cohesion: 0.09
Nodes (33): formatLeaders(), formatUnassignedReasons(), GameFlowCard(), summaryBadge(), TeamQuarterBreakdownCard(), buildGameFlowSummary(), computeTeamQuarterBreakdown(), createEmptyPointsByQuarter() (+25 more)

### Community 59 - "single-player-demo/ui.tsx"
Cohesion: 0.18
Nodes (11): HistoryClient(), getPlayerInsight(), sortMostRecentFirst(), EmptyState(), formatShotTags(), GameDetailCard(), MiniStat(), Panel() (+3 more)

### Community 60 - "ValidationEngine"
Cohesion: 0.16
Nodes (7): Any, Runs selected validation plugins against extracted data.      Usage:         # D, Run all selected plugins against the data.          Adds 'validation_warnings' a, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "deploy_cloudrun.sh"
Cohesion: 0.08
Nodes (40): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), Database Objects, Migration History & Ops Notes, Supabase Schema & Migrations (`supabase/`), find_user_by_email() (+32 more)

### Community 62 - "test_correction.py"
Cohesion: 0.21
Nodes (9): _MisbehavingSuggestionRule, _missing_free_throw_game(), _player(), ProgressiveMissingMarkTest, Any, _quarters(), Unit tests for the cross-section correction phase (correction/ + core_applied_co, Mambas' progressive misses one free throw that fits in two positions. (+1 more)

### Community 64 - "tools.py"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "ValidationPlugin"
Cohesion: 0.12
Nodes (12): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, Run validations on extracted data. Returns a list of warnings., ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins. (+4 more)

### Community 66 - "resolve_orientation_mode"
Cohesion: 0.67
Nodes (3): OrientationMode, Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., resolve_orientation_mode()

### Community 67 - "load_schema"
Cohesion: 0.26
Nodes (10): _convert_dict(), _convert_node(), _convert_type(), load_schema(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Load a JSON schema by name, optionally converting for a specific provider. (+2 more)

### Community 68 - "CroppingError"
Cohesion: 0.08
Nodes (31): Cropper, Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box. (+23 more)

### Community 69 - "resolve_default_extractor_reasoning"
Cohesion: 0.09
Nodes (26): build_reasoning_config(), default_extractor_reasoning(), default_orientation_model_for_provider(), _derive_fallback_extractor_reasoning(), map_model_for_provider(), parse_reasoning_config(), Any, OrientationProvider (+18 more)

### Community 70 - "TokenUsage"
Cohesion: 0.05
Nodes (55): Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_CORRECTION_VERIFY`` (default: True)., Resolve ``OCR_ORIENTATION_CONFIDENCE_THRESHOLD`` in ``[0.0, 1.0]`` (default: 0.8, resolve_correction_verify(), resolve_orientation_confidence_threshold(), resolve_orientation_enabled(), Core Cropper — Model-agnostic section detection, validation, and cropping.  This (+47 more)

### Community 71 - "club-demo/result-utils.ts"
Cohesion: 0.13
Nodes (24): CaptureClient(), INITIAL_STORE, average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractClubQuarterScores() (+16 more)

### Community 72 - "use-ocr-run-capture.ts"
Cohesion: 0.38
Nodes (5): ACCEPTED_IMAGE_TYPES, extractRunError(), RunRecord, CaptureMessages, DEFAULT_MESSAGES

### Community 73 - "_RecordingProvider"
Cohesion: 0.24
Nodes (4): CorrectionRereadWiringTest, _FakeCellExtractor, Path, _RecordingProvider

### Community 74 - "check_git_conventions.py"
Cohesion: 0.70
Nodes (4): check_branch(), check_subject(), first_line(), main()

### Community 75 - "submissions/route.ts"
Cohesion: 0.40
Nodes (9): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), validateLeagueSubmissionPayload() (+1 more)

### Community 76 - "._extract_section_with_provider"
Cohesion: 0.12
Nodes (18): ExtractionError, PipelineError, Error genérico durante una fase del pipeline., Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Any, Path (+10 more)

### Community 77 - "coerce_int"
Cohesion: 0.17
Nodes (24): _compute_points_from_running_score(), Compute points for each event from running_score differences.      The OCR model, Recompute progressive points/periods and per-player quarter scoring in place., Reassign period numbers in progressive_score using footer quarter scores.      T, _reassign_periods_from_footer(), refresh_derived_scoring(), annotate_team_quarter_scoring(), _build_quarter_leaders() (+16 more)

### Community 78 - "single-player-demo/capture-client.tsx"
Cohesion: 0.13
Nodes (23): CheckIcon(), RunStatusBadge(), UploadIcon(), CaptureClient(), StepState, createSavedGame(), extractPlayers(), extractTeamPlayers() (+15 more)

### Community 79 - "club-demo/storage.ts"
Cohesion: 0.19
Nodes (14): INITIAL_STORE, RosterClient(), addDetectedPlayersToRoster(), deleteRosterPlayer(), EMPTY_STORE, isClubGame(), isClubPlayer(), normalizeNumber() (+6 more)

### Community 80 - "origin.ts"
Cohesion: 0.39
Nodes (8): cleanHost(), firstHeaderValue(), HeaderReader, isLocalHost(), OriginEnv, parseHttpOrigin(), resolveAppOrigin(), withHttpsScheme()

### Community 81 - ".correct"
Cohesion: 0.36
Nodes (5): Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 82 - "_JevDecisionError"
Cohesion: 0.50
Nodes (3): _JevDecisionError, Exception, Internal recoverable error signaling fallback from Jev to cropper LLM.

### Community 83 - "OpenrouterProvider"
Cohesion: 0.27
Nodes (5): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon., ProviderHeadersTest

### Community 84 - "name-match.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - "main"
Cohesion: 0.83
Nodes (3): load_baseline(), main(), run_mypy()

### Community 86 - "resolve_correction_mode"
Cohesion: 0.67
Nodes (3): CorrectionMode, Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``)., resolve_correction_mode()

### Community 87 - "get_api_settings"
Cohesion: 0.12
Nodes (8): ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins(), Parse comma-separated CORS origins from environment., True when the service-role client can be constructed (URL + service key)., validate_api_settings(), PathInputTest

### Community 88 - "app/layout.tsx"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - ".from_config"
Cohesion: 0.25
Nodes (4): ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration.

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

### Community 96 - "login/page.tsx"
Cohesion: 0.47
Nodes (3): flowSteps, AuthCard(), getSafeNextPath()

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

### Community 120 - "CorrectionEngine"
Cohesion: 0.23
Nodes (6): CorrectionEngine, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., _built(), CorrectionEngineModesTest, _ExplodingRule

### Community 124 - "ProviderInvalidResponseError"
Cohesion: 0.11
Nodes (17): ProviderInvalidResponseError, El provider devolvió una respuesta que no se puede interpretar., GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c, Extract ``choices[0].message.content`` from an OpenAI-style response.          R, InterfazeProvider (+9 more)

### Community 126 - "env.ts"
Cohesion: 0.42
Nodes (4): assertBrowserEnv(), siteConfig, createClient(), useSupabaseSession()

### Community 131 - "main.py"
Cohesion: 0.08
Nodes (29): forbidden_response(), is_auth_exempt(), is_authorized(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key() (+21 more)

## Knowledge Gaps
- **187 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+182 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PipelineConfig` connect `PipelineConfig` to `test_guardrails.py`, `CorrectionModeConfigTest`, `RunRepository`, `Extractor`, `_FakeReader`, `ocr_engine_core/orientation.py`, `detect_orientation`, `pipeline_options.py`, `_raw_game`, `Path`, `OcrToolbox`, `preprocessor.py`, `image_utils.py`, `GeminiProvider`, `ValidationEngine`, `test_correction.py`, `CroppingError`, `resolve_default_extractor_reasoning`, `TokenUsage`, `_RecordingProvider`, `._extract_section_with_provider`, `_JevDecisionError`, `OpenrouterProvider`, `.from_config`, `BaselineTest`, `CorrectionEngine`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Why does `TokenUsage` connect `TokenUsage` to `OcrToolbox`, `CroppingError`, `Extractor`, `preprocessor.py`, `ocr_engine_core/orientation.py`, `DocstrangeProvider`, `._extract_section_with_provider`, `HttpJsonProvider`, `detect_orientation`, `_RecordingProvider`, `test_phase1_robustness.py`, `GeminiProvider`, `OpenrouterProvider`, `ProviderInvalidResponseError`, `Path`, `verification.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Why does `OcrApiClient` connect `OcrApiClient` to `tools.py`, `server.py`, `OcrToolbox`, `RunRepository`, `FakeResponse`, `McpTokenVerifier`, `OcrApiError`?**
  _High betweenness centrality (0.032) - this node is a cross-community bridge._
- **Are the 51 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 51 INFERRED edges - model-reasoned connections that need verification._
- **Are the 51 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 51 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 8 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `FakeResponse`) actually correct?**
  _`OcrApiClient` has 8 INFERRED edges - model-reasoned connections that need verification._