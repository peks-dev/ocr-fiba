# Graph Report - ocr-engine  (2026-12-08)

## Corpus Check
- 252 files · ~124,528 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2652 nodes · 6564 edges · 129 communities (118 shown, 11 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 511 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e0cd768c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Result-Utils
- Extractor
- Stats-Utils
- Output Builder
- Async Run Execution & Repo
- Rate Limit
- Api
- Package
- FastAPI App & Auth Docs
- Test Provider Http Base
- Interfaze
- Http Base
- Plugins Core
- Core Pipeline Docs
- Test Api
- Reconcile-Utils
- Test Api
- Tsconfig
- Exceptions
- Runs
- MCP HTTP Client
- Test Hardening
- Docstrange
- MCP Auth Verifier
- Cropper
- Test Mcp Auth
- Api Keys
- Registry
- Toolbox
- Sections
- Ui
- Tsconfig.Test
- Server
- Auth Api Key
- Artifact Store
- Account
- Test Mcp Client
- Enhancer
- Fiba Rules
- Smoke Async Api
- Me
- Test Phase2 Quality
- Preprocessor
- Base
- Image Utils
- Ocr Engine Core Types
- Referee Demo Types
- Test Grid Removal
- main
- Evaluate Dataset
- Gemini
- Nav
- Club Layout
- Cv Progressive Score
- Tracing
- Plugins
- Validation
- Tracing
- FibaOcrPipeline Orchestrator
- Invite-Setup-Card
- Deploy Cloudrun
- Repo Guardrails & Contributing
- Validation Engine & Plugins
- Tools
- Registry
- load_schema
- Pipeline Config
- GlmProvider
- resolve_default_extractor_reasoning
- GeminiDefaultsAndWiringTest
- Image Utils
- normalize_provider_name
- Base
- Submissions Route
- main
- Test Auth
- detect_and_fix_orientation
- resolve_orientation_model
- Origin
- run_with_provider_fallback
- OpenrouterProvider
- name-match.ts
- club-demo/storage.ts
- verify_supabase_jwt
- ApiSettings
- sanitize_for_public_response
- App Layout
- ErrorCode
- smoke_async_mcp.py
- Evaluate Header
- Evaluate Player Fouls
- Evaluate Progressive Score
- Evaluate Team Identity
- _player
- Login Page
- Evaluate Entry Marks
- Evaluate Player Points
- Eslint.Config
- Pyproject
- main
-   Init  
-   Init  
-   Init  
- Next.Config
- Postcss.Config
- Graphify-Check
- Graphify-Update
- Setup-Graphify
- ExtractorDefaultsAndHelpersTest
- docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops)
- _built
- Core Engine (`packages/core-engine`)
- RunExecutor
- QubridProvider
- referee.py
- env.ts
- serve.sh
- main
- MCP Server (`packages/mcp`)
- CorrectionModeConfigTest
- verify_supabase_jwt

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 98 edges
2. `OcrToolbox` - 81 edges
3. `TokenUsage` - 75 edges
4. `OcrApiClient` - 52 edges
5. `Correction` - 48 edges
6. `RunRepository` - 44 edges
7. `HttpJsonProvider` - 42 edges
8. `Extractor` - 41 edges
9. `ToolResult` - 39 edges
10. `_raw_game()` - 38 edges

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

## Communities (129 total, 11 thin omitted)

### Community 0 - "Result-Utils"
Cohesion: 0.16
Nodes (12): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+4 more)

### Community 1 - "Extractor"
Cohesion: 0.17
Nodes (15): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+7 more)

### Community 2 - "Stats-Utils"
Cohesion: 0.09
Nodes (27): HistoryClient(), ProgressClient(), getPlayerInsight(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS (+19 more)

### Community 3 - "Output Builder"
Cohesion: 0.06
Nodes (52): build_final_output(), _coerce_bool(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+44 more)

### Community 4 - "Async Run Execution & Repo"
Cohesion: 0.09
Nodes (14): _is_relative_to(), _list_input_files(), Exception, Path, Reconcile orphaned queued/running statuses when a worker crashed or timed out., Filesystem-backed access to OCR run records., Validate run_id syntax and ensure no run directory already exists for it., Atomically create a new run directory, failing with 409 on collision. (+6 more)

### Community 5 - "Rate Limit"
Cohesion: 0.04
Nodes (39): create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars., client_key(), create_rate_limit_store(), is_run_creation(), MemoryRateLimitStore, parse_consume_rate_limit_payload() (+31 more)

### Community 6 - "Api"
Cohesion: 0.10
Nodes (35): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), extractRunError(), AccountRecord, ApiEnvelope, apiFetch() (+27 more)

### Community 7 - "Package"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 9 - "FastAPI App & Auth Docs"
Cohesion: 0.15
Nodes (16): _ExplodingRule, _FakeReader, _MisbehavingSuggestionRule, _misread_running_score_game(), _missing_free_throw_game(), _player(), ProgressiveCellRereadTest, ProgressiveMissingMarkTest (+8 more)

### Community 10 - "Test Provider Http Base"
Cohesion: 0.07
Nodes (46): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _call_llm_fallback(), detect_and_fix_orientation() (+38 more)

### Community 11 - "Interfaze"
Cohesion: 0.08
Nodes (20): Represents token usage from a model call., TokenUsage, DocstrangeProvider, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp (+12 more)

### Community 12 - "Http Base"
Cohesion: 0.07
Nodes (15): Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text., Provider-specific request + response parsing., Parse bounding boxes from a detection response.          Accepts both the array (+7 more)

### Community 13 - "Plugins Core"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "Core Pipeline Docs"
Cohesion: 0.13
Nodes (18): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, detect_orientation(), Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., DetectionMeta, Metadata from a detection call., _FakeProvider, GeminiDecisionOrientationTest (+10 more)

### Community 15 - "Test Api"
Cohesion: 0.08
Nodes (33): File, FileResponse, Form, ge, le, is_authorized(), HTTPException, unsupported_upload_type_error() (+25 more)

### Community 16 - "Reconcile-Utils"
Cohesion: 0.13
Nodes (35): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatLeaders(), formatUnassignedReasons(), GameFlowCard(), HeaderSection(), matchWinner(), ProgressiveScoreSection() (+27 more)

### Community 17 - "Test Api"
Cohesion: 0.14
Nodes (7): Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable., Return ``(provider, model, api_key, reasoning)`` for extractor fallback.

### Community 18 - "Tsconfig"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "Exceptions"
Cohesion: 0.10
Nodes (15): engine_error_response(), HTTPException, ConfigurationError, InputError, OcrEngineError, PipelineError, Any, Exception (+7 more)

### Community 20 - "Runs"
Cohesion: 0.18
Nodes (19): _convert_interfaze_team_json(), Core Extractor — Model-agnostic structured extraction from FIBA sections.  This, Convert Interfaze's Spanish-keyed team JSON to the expected format.      Interfa, build_progressive_cells_prompt(), Prompts detallados para extracción de secciones de hojas FIBA. Migrados desde ex, Prompt that asks only about the given cells, keyed by team label ("A" or "B")., is_placeholder_row(), is_separator_row() (+11 more)

### Community 21 - "MCP HTTP Client"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "Test Hardening"
Cohesion: 0.24
Nodes (10): BaseModel, apply_server_defaults(), build_config(), parse_options_json(), Fill cropper/extractor defaults from server env when the client did not set them, create_run(), CreateRunRequest, PipelineOptions (+2 more)

### Community 23 - "Docstrange"
Cohesion: 0.13
Nodes (11): _applied(), BoxScoreFromProgressiveTest, EnteredFromActivityTest, FooterRulesTest, ProgressivePlayerTest, ProgressiveRunningScoreTest, A fully consistent game: Panteras 16 - Mambas 5., _raw_game() (+3 more)

### Community 24 - "MCP Auth Verifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "Cropper"
Cohesion: 0.11
Nodes (20): readDraft(), LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), buildSubmissionPayload() (+12 more)

### Community 26 - "Test Mcp Auth"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "Api Keys"
Cohesion: 0.06
Nodes (55): FastAPI, delete_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), list_api_keys(), Insert a new API key record in Supabase and return the stored row., Delete an API key row. Returns the deleted row when available., List API keys for an account. Returns prefix, name, status, timestamps only. (+47 more)

### Community 28 - "Registry"
Cohesion: 0.12
Nodes (24): compute_confidence(), determine_match_status(), Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug (+16 more)

### Community 29 - "Toolbox"
Cohesion: 0.16
Nodes (21): _add_meta_tokens(), _emit(), _is_path_within(), OcrToolbox, Any, CellReader, Path, Composable OCR operations with structured results and tracing. (+13 more)

### Community 30 - "Sections"
Cohesion: 0.12
Nodes (22): DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, pluginsFromWarnings(), ReconcileClient(), ReconcileSectionEditor(), gameTitle() (+14 more)

### Community 31 - "Ui"
Cohesion: 0.10
Nodes (31): _agrees(), _apply_option(), _cell_score(), CellQuery, CellReading, CellReadResult, _cells(), cells_by_team_label() (+23 more)

### Community 32 - "Tsconfig.Test"
Cohesion: 0.09
Nodes (22): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+14 more)

### Community 33 - "Server"
Cohesion: 0.13
Nodes (13): FastMCP, auth_from_env(), Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "Auth Api Key"
Cohesion: 0.16
Nodes (31): boundaries_marked(), extra_points(), final_score(), final_score_corroborated(), footer_section(), numbers_look_alike(), player_label(), progressive_breakdown() (+23 more)

### Community 35 - "Artifact Store"
Cohesion: 0.10
Nodes (15): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path., Artifact (+7 more)

### Community 36 - "Account"
Cohesion: 0.17
Nodes (18): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+10 more)

### Community 37 - "Test Mcp Client"
Cohesion: 0.20
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Enhancer"
Cohesion: 0.12
Nodes (13): Composition Root (`main.py`), Environment Variables (`settings.py`, `main.py`), Error Envelopes (`errors.py`), HTTP API (`packages/api`), HTTP Endpoints, Invariants, Layered Auth, Caches & Troubleshooting, Rate Limiting & Async Run Persistence (+5 more)

### Community 39 - "Fiba Rules"
Cohesion: 0.18
Nodes (10): create_warning(), Any, Run validations on extracted data. Returns a list of warnings., Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule). (+2 more)

### Community 40 - "Smoke Async Api"
Cohesion: 0.07
Nodes (51): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values() (+43 more)

### Community 41 - "Me"
Cohesion: 0.07
Nodes (42): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, _apply_clahe() (+34 more)

### Community 42 - "Test Phase2 Quality"
Cohesion: 0.15
Nodes (22): players_match_progressive(), Running score of every mark as an int, or None when unreadable., True when every mark is readable and adds 1..3 points to the previous one., True when a running-score sequence has valid steps and agrees with the footer., Map each readable jersey number to its player index, or None if a number repeats, True when every player's 1/2/3-point counts equal their progressive marks., running_score_values(), scores_fit_footer() (+14 more)

### Community 43 - "Preprocessor"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 45 - "Image Utils"
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Ocr Engine Core Types"
Cohesion: 0.11
Nodes (37): Correction, CorrectionRule, ABC, Any, Base types for the cross-section correction phase.  A correction rule infers a m, One inferred change to the extracted result, with its original reading kept., Base class for correction rules.      Every rule must define:     - name: unique, Write high-confidence values into ``data`` and return one ``Correction`` per fin (+29 more)

### Community 47 - "Referee Demo Types"
Cohesion: 0.12
Nodes (16): ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, OcrFooter, OcrPlayer, OcrResult, OcrTeam, PlayerPoints (+8 more)

### Community 48 - "Test Grid Removal"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Extract only colored ink (red/blue handwriting) onto a clean background. (+8 more)

### Community 49 - "main"
Cohesion: 0.07
Nodes (30): find_active_key_by_hash(), generate_api_key(), hash_api_key(), list_accounts(), List all accounts (admin use). Emails are included for the admin picker., Find an active API key by its hash. Returns the key row or None., Fire-and-forget update of last_used_at for an API key., Generate an OCR API key and return (raw_key, key_hash, key_prefix).      The raw (+22 more)

### Community 50 - "Evaluate Dataset"
Cohesion: 0.17
Nodes (9): main(), _output_error(), _output_success(), Entry point for running the FIBA OCR pipeline with model selection., Output a successful pipeline result., Output a pipeline error in standardized format., Override the default extractor for a specific section., SectionOverride (+1 more)

### Community 51 - "Gemini"
Cohesion: 0.13
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "Nav"
Cohesion: 0.17
Nodes (9): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+1 more)

### Community 53 - "Club Layout"
Cohesion: 0.17
Nodes (10): ClubDemoLayout(), metadata, metadata, PlayerDemoLayout(), metadata, RefereeDemoLayout(), DemoTabs(), DemoTabs() (+2 more)

### Community 54 - "Cv Progressive Score"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "Tracing"
Cohesion: 0.18
Nodes (8): AccountPayload, AccountRole, AssignedDemo, demoHomePaths, demoLabels, destinationForAccount(), InviteSetupCard(), InviteStatus

### Community 56 - "Plugins"
Cohesion: 0.19
Nodes (16): DocsLinksTest, expand_brace_path(), extract_cited_repo_paths(), extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path (+8 more)

### Community 57 - "Validation"
Cohesion: 0.24
Nodes (16): computeReconciliation(), ENGINE_WARNING_TITLES, engineTitle(), finalScore(), normalize(), normalizeSeverity(), playerPointsSum(), quarterLabel() (+8 more)

### Community 58 - "Tracing"
Cohesion: 0.11
Nodes (27): extractClubQuarterScores(), ALL_QUARTERS, computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal() (+19 more)

### Community 59 - "FibaOcrPipeline Orchestrator"
Cohesion: 0.29
Nodes (6): FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima

### Community 60 - "Invite-Setup-Card"
Cohesion: 0.17
Nodes (7): Any, Runs selected validation plugins against extracted data.      Usage:         # D, Run all selected plugins against the data.          Adds 'validation_warnings' a, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "Deploy Cloudrun"
Cohesion: 0.30
Nodes (14): build(), deploy_api(), deploy_mcp(), ensure_secret(), g(), grant_secret_access(), infra(), provider_is_gemini() (+6 more)

### Community 62 - "Repo Guardrails & Contributing"
Cohesion: 0.21
Nodes (7): Helpers for recording OCR run artifacts., FibaOcrPipeline — Complete pipeline orchestrator (model-agnostic).  This module, _add_meta_fallbacks(), Agent-ready tool layer for the FIBA OCR engine.  The toolbox exposes atomic oper, Report provider fallbacks of a later model call in ``result.meta.provider_fallba, Shared contracts for the OCR engine tool layer.  These types are intentionally l, toolbox_usage()

### Community 64 - "Tools"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "Registry"
Cohesion: 0.14
Nodes (11): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category. (+3 more)

### Community 66 - "load_schema"
Cohesion: 0.14
Nodes (13): OrientationMode, CorrectionMode, Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``)., Resolve ``OCR_CORRECTION_VERIFY`` (default: True)., Resolve ``OCR_ORIENTATION_CONFIDENCE_THRESHOLD`` in ``[0.0, 1.0]`` (default: 0.8 (+5 more)

### Community 68 - "Pipeline Config"
Cohesion: 0.05
Nodes (39): Cropper, Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box. (+31 more)

### Community 69 - "GlmProvider"
Cohesion: 0.23
Nodes (11): build_reasoning_config(), default_extractor_reasoning(), _derive_fallback_extractor_reasoning(), parse_reasoning_config(), Any, Resolve reasoning config for the given extractor provider/model.      Honors OCR, Resolve reasoning config from an optional CLI effort override or defaults., Derive reasoning config for the fallback extractor provider. (+3 more)

### Community 70 - "resolve_default_extractor_reasoning"
Cohesion: 0.08
Nodes (40): ProviderAuthError, ProviderConnectionError, ProviderError, ProviderInvalidResponseError, ProviderRateLimitError, ProviderServerError, ProviderTimeoutError, Excepción base y jerarquía para el OCR Engine.  Toda excepción del engine hereda (+32 more)

### Community 71 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.13
Nodes (25): CaptureClient(), INITIAL_STORE, average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractTeamStats() (+17 more)

### Community 72 - "Image Utils"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 73 - "normalize_provider_name"
Cohesion: 0.24
Nodes (4): CorrectionRereadWiringTest, _FakeCellExtractor, Path, _RecordingProvider

### Community 74 - "Base"
Cohesion: 0.19
Nodes (12): map_model_for_provider(), normalize_provider_name(), ProviderType, Resolve the default extractor provider/model from overrides or env vars.      Re, Resolve an optional provider env var (normalizing ``google`` -> ``gemini``)., Map a primary model name onto an equivalent model slug for ``target_provider``., Normalize and resolve provider/model/reasoning fallback settings., Normalize provider aliases (e.g. ``'google'`` -> ``'gemini'``) to canonical name (+4 more)

### Community 75 - "Submissions Route"
Cohesion: 0.28
Nodes (11): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), LeagueValidationResult (+3 more)

### Community 76 - "main"
Cohesion: 0.18
Nodes (15): ExtractionError, Error durante la fase de extracción de datos., ExtractionTarget, Extractor, Any, Path, Extract data from all section images in the given directory.          Sections a, Extract data from a single section image with per-section fallback. (+7 more)

### Community 77 - "Test Auth"
Cohesion: 0.17
Nodes (24): _compute_points_from_running_score(), Compute points for each event from running_score differences.      The OCR model, Recompute progressive points/periods and per-player quarter scoring in place., Reassign period numbers in progressive_score using footer quarter scores.      T, _reassign_periods_from_footer(), refresh_derived_scoring(), annotate_team_quarter_scoring(), _build_quarter_leaders() (+16 more)

### Community 78 - "detect_and_fix_orientation"
Cohesion: 0.11
Nodes (26): ACCEPTED_IMAGE_TYPES, CheckIcon(), formatFileSize(), RunStatusBadge(), UploadIcon(), buttonLabel(), CaptureClient(), writeDraft() (+18 more)

### Community 79 - "resolve_orientation_model"
Cohesion: 0.19
Nodes (14): INITIAL_STORE, RosterClient(), addDetectedPlayersToRoster(), deleteRosterPlayer(), EMPTY_STORE, isClubGame(), isClubPlayer(), normalizeNumber() (+6 more)

### Community 80 - "Origin"
Cohesion: 0.22
Nodes (15): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), DEMOS, requireAdminAccount(), cleanHost(), firstHeaderValue() (+7 more)

### Community 81 - "run_with_provider_fallback"
Cohesion: 0.22
Nodes (8): CorrectionEngine, Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 82 - "OpenrouterProvider"
Cohesion: 0.11
Nodes (15): ModelProvider, ABC, Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:, Build TokenUsage from another TokenUsage, ProviderUsage, dict, or None., Abstract base class for all model providers.      Each provider (Interfaze, Gemi (+7 more)

### Community 83 - "name-match.ts"
Cohesion: 0.33
Nodes (4): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon.

### Community 84 - "club-demo/storage.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - "verify_supabase_jwt"
Cohesion: 0.20
Nodes (10): default_orientation_model_for_provider(), OrientationProvider, Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``).      Accepts ``", Return the default decision model for an orientation provider., Resolve ``OCR_ORIENTATION_MODEL`` based on orientation provider defaults., Resolve ``OCR_ORIENTATION_FALLBACK_PROVIDER`` into ``(is_set, provider)``., Return ``(provider, model, api_key)`` for orientation decision fallback., resolve_optional_orientation_provider() (+2 more)

### Community 86 - "ApiSettings"
Cohesion: 0.14
Nodes (11): _exception_to_dict(), Any, Trace recording for OCR engine runs., _sum_usage(), _timestamp_iso(), _duration_ms(), Any, Audit record for one engine step. (+3 more)

### Community 87 - "sanitize_for_public_response"
Cohesion: 0.10
Nodes (13): Any, Remove local filesystem paths from API responses in production., run_links(), _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool(), get_api_settings() (+5 more)

### Community 88 - "App Layout"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "ErrorCode"
Cohesion: 0.15
Nodes (11): ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration., GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c (+3 more)

### Community 90 - "smoke_async_mcp.py"
Cohesion: 0.17
Nodes (9): CLI (`packages/cli`), Console Scripts (`packages/cli/pyproject.toml`), Conventions, Invariants, Adding a Plugin, Match Status & Confidence Model (`base.py`), Plugin Selection & Resilience (`engine.py`, `registry.py`), Registered Plugins (14) (+1 more)

### Community 91 - "Evaluate Header"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), main(), _norm(), Any, Evaluate header extraction against ground truth.  Usage:     python evaluation/e

### Community 92 - "Evaluate Player Fouls"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _foul_family(), main(), Any, Evaluate individual player foul extraction against ground truth.  This focuses o

### Community 93 - "Evaluate Progressive Score"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _events_by_running_score(), main(), Any, Evaluate progressive_score extraction against ground truth.  Reports running_sco

### Community 94 - "Evaluate Team Identity"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), main(), _norm(), Any, Evaluate team/player identity extraction against ground truth.  Focuses on team.

### Community 95 - "_player"
Cohesion: 0.24
Nodes (10): Database Objects, Migration History & Ops Notes, Supabase Schema & Migrations (`supabase/`), find_user_by_email(), main(), parse_args(), Any, Namespace (+2 more)

### Community 96 - "Login Page"
Cohesion: 0.47
Nodes (3): flowSteps, AuthCard(), getSafeNextPath()

### Community 97 - "Evaluate Entry Marks"
Cohesion: 0.50
Nodes (4): evaluate_sheet(), main(), Any, Evaluate player entered/started extraction against ground truth.  Usage:     pyt

### Community 98 - "Evaluate Player Points"
Cohesion: 0.53
Nodes (5): evaluate_sheet(), _get_point_count(), main(), Any, Evaluate player points extraction against ground truth.  Usage:     python evalu

### Community 99 - "Eslint.Config"
Cohesion: 0.40
Nodes (4): compat, __dirname, eslintConfig, __filename

### Community 100 - "Pyproject"
Cohesion: 0.60
Nodes (5): ocr-engine-api, ocr-engine-cli, ocr-engine-core, ocr-engine-mcp, ocr-engine-workspace

### Community 101 - "main"
Cohesion: 0.43
Nodes (7): fail(), is_sensitive(), main(), md5_file(), Any, Path, source_locations()

### Community 118 - "ExtractorDefaultsAndHelpersTest"
Cohesion: 0.14
Nodes (17): Core Cropper — Model-agnostic section detection, validation, and cropping.  This, CroppingError, ErrorCode, Error durante la fase de detección y recorte de secciones., Catálogo de códigos de error machine-readable., Prompts for the Cropping phase (bounding box detection for main sections)., Prompts for the Team Fouls sub-cropping phase (bounding box detection within tea, ProviderUsage (+9 more)

### Community 119 - "docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops)"
Cohesion: 0.24
Nodes (10): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), find_user_by_email(), main(), parse_args(), Any (+2 more)

### Community 120 - "_built"
Cohesion: 0.31
Nodes (3): BaselineTest, _built(), CorrectionEngineModesTest

### Community 121 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.20
Nodes (10): Core Engine (`packages/core-engine`), Cross-Section Correction (`correction/`), Eight-Phase Pipeline, Extraction Targets (`extractor.py`), Invariants & Extension Recipes, Orchestrators, Orientation Cascade (`orientation.py`), `PipelineConfig` & Core Env Vars (`config/pipeline_config.py`) (+2 more)

### Community 122 - "RunExecutor"
Cohesion: 0.29
Nodes (6): Future, Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor

### Community 124 - "QubridProvider"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

### Community 125 - "referee.py"
Cohesion: 0.25
Nodes (6): PlayerPointsSumPlugin, Any, Referee use-case validation plugins — checks useful for officials verifying the, Validate that sum of individual player points equals team final score., Validate that the declared winner has the higher final score., WinnerConsistencyPlugin

### Community 126 - "env.ts"
Cohesion: 0.46
Nodes (4): assertBrowserEnv(), siteConfig, createClient(), useSupabaseSession()

### Community 127 - "serve.sh"
Cohesion: 0.50
Nodes (6): ensure_token(), is_running(), print_urls(), serve.sh script, start_service(), stop_service()

### Community 128 - "main"
Cohesion: 0.47
Nodes (5): find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory.

### Community 129 - "MCP Server (`packages/mcp`)"
Cohesion: 0.40
Nodes (5): Architecture & Transports, Environment Variables, Invariants, MCP Server (`packages/mcp`), Registered Surface (`create_mcp()` in `server.py`)

### Community 131 - "verify_supabase_jwt"
Cohesion: 0.50
Nodes (3): Verify a Supabase session JWT and return normalized user claims.      Supabase p, verify_supabase_jwt(), VerifySupabaseJwtTest

## Knowledge Gaps
- **187 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+182 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PipelineConfig` connect `Core Pipeline Docs` to `main`, `CorrectionModeConfigTest`, `FastAPI App & Auth Docs`, `Test Provider Http Base`, `Interfaze`, `Test Api`, `Test Hardening`, `Docstrange`, `Toolbox`, `Me`, `Evaluate Dataset`, `Gemini`, `FibaOcrPipeline Orchestrator`, `Repo Guardrails & Contributing`, `load_schema`, `Pipeline Config`, `GlmProvider`, `resolve_default_extractor_reasoning`, `normalize_provider_name`, `Base`, `verify_supabase_jwt`, `ErrorCode`, `ExtractorDefaultsAndHelpersTest`, `_built`, `RunExecutor`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Why does `TokenUsage` connect `Interfaze` to `Pipeline Config`, `resolve_default_extractor_reasoning`, `normalize_provider_name`, `Test Provider Http Base`, `main`, `Http Base`, `Core Pipeline Docs`, `OpenrouterProvider`, `Gemini`, `Runs`, `name-match.ts`, `ExtractorDefaultsAndHelpersTest`, `ErrorCode`, `QubridProvider`, `Toolbox`, `Repo Guardrails & Contributing`, `Ui`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Why does `RunContext` connect `Toolbox` to `Artifact Store`, `Async Run Execution & Repo`, `Test Api`, `ApiSettings`, `MCP Auth Verifier`, `FibaOcrPipeline Orchestrator`, `Repo Guardrails & Contributing`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 42 INFERRED edges - model-reasoned connections that need verification._
- **Are the 51 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 51 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 8 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `FakeResponse`) actually correct?**
  _`OcrApiClient` has 8 INFERRED edges - model-reasoned connections that need verification._