# Graph Report - ocr-engine  (2026-12-06)

## Corpus Check
- 270 files · ~132,991 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2545 nodes · 6274 edges · 124 communities (114 shown, 10 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 461 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `72f48230`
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
- Auth Supabase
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
- League-Store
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
- main
- _JevDecisionError
- resolve_orientation_mode
- CONTRIBUTING.md
- resolve_correction_mode
- prompts/orientation.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 93 edges
2. `TokenUsage` - 69 edges
3. `OcrToolbox` - 66 edges
4. `OcrApiClient` - 55 edges
5. `RunRepository` - 45 edges
6. `HttpJsonProvider` - 42 edges
7. `RunTracer` - 39 edges
8. `ToolResult` - 39 edges
9. `CroppingError` - 37 edges
10. `Cropper` - 36 edges

## Surprising Connections (you probably didn't know these)
- `60s Key Cache & Mandatory Eviction on Delete` --rationale_for--> `invalidate_api_key_cache()`  [EXTRACTED]
  skills/api-key-auth/SKILL.md → packages/api/src/ocr_engine_api/auth_api_key.py
- `Seven-Phase FIBA OCR Pipeline Flow` --references--> `OcrToolbox`  [EXTRACTED]
  docs/ARCHITECTURE.md → packages/core-engine/src/ocr_engine_core/toolbox.py
- `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split` --conceptually_related_to--> `OcrApiClient`  [INFERRED]
  skills/api-error-envelope/SKILL.md → packages/mcp/src/ocr_engine_mcp/client.py
- `Skill: api-key-auth` --references--> `validate_api_key()`  [EXTRACTED]
  skills/api-key-auth/SKILL.md → packages/api/src/ocr_engine_api/auth_api_key.py
- `Skill: api-key-auth` --references--> `validate_supabase_session()`  [EXTRACTED]
  skills/api-key-auth/SKILL.md → packages/api/src/ocr_engine_api/auth_supabase.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Engram-Style Layered Documentation Architecture** — readme_md_landing, docs_md_technical_reference, docs_codebase_guide_landing, agents_md_root_index [INFERRED 0.95]
- **Centralized Agent Skills & Package Stub System** — agents_md_root_index, skills_catalog_index, packages_core_engine_agents_stub, packages_api_agents_stub [INFERRED 0.95]

## Communities (124 total, 10 thin omitted)

### Community 0 - "Result-Utils"
Cohesion: 0.09
Nodes (29): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+21 more)

### Community 1 - "Extractor"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 2 - "Stats-Utils"
Cohesion: 0.10
Nodes (26): HistoryClient(), ProgressClient(), getPlayerInsight(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS (+18 more)

### Community 3 - "Output Builder"
Cohesion: 0.06
Nodes (56): build_final_output(), _coerce_bool(), _compute_points_from_running_score(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell() (+48 more)

### Community 4 - "Async Run Execution & Repo"
Cohesion: 0.07
Nodes (22): Seven-Phase FIBA OCR Pipeline Flow, Future, run_links(), Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor (+14 more)

### Community 5 - "Rate Limit"
Cohesion: 0.11
Nodes (14): is_auth_exempt(), is_authorized(), unauthorized_response(), create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars., Run the API app with uvicorn for the ocr-api console script., run() (+6 more)

### Community 6 - "Api"
Cohesion: 0.10
Nodes (34): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountRecord, ApiEnvelope, apiFetch(), ApiKeyRecord (+26 more)

### Community 7 - "Package"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "Auth Supabase"
Cohesion: 0.13
Nodes (22): get_account_by_supabase_user_id(), Look up an account by its Supabase user ID., forbidden_response(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key() (+14 more)

### Community 9 - "FastAPI App & Auth Docs"
Cohesion: 0.09
Nodes (20): client_key(), create_rate_limit_store(), parse_consume_rate_limit_payload(), Any, Exception, RateLimitBackendError, RateLimitDecision, RateLimitStore (+12 more)

### Community 10 - "Test Provider Http Base"
Cohesion: 0.11
Nodes (34): OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), detect_and_fix_orientation(), _evaluate_decision(), _orientation_questions() (+26 more)

### Community 11 - "Interfaze"
Cohesion: 0.09
Nodes (20): Represents token usage from a model call., TokenUsage, DocstrangeProvider, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp (+12 more)

### Community 12 - "Http Base"
Cohesion: 0.13
Nodes (8): Any, Path, Encode an image as a base64 ``data:`` URI., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text., Provider-specific request + response parsing., Parse bounding boxes from a detection response.          Accepts both the array

### Community 13 - "Plugins Core"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "Core Pipeline Docs"
Cohesion: 0.11
Nodes (21): CroppingError, Error durante la fase de detección y recorte de secciones., detect_orientation(), Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., DetectionMeta, Metadata from a detection call., normalize_exif_orientation(), Materialize EXIF orientation into real pixels and save without EXIF tags.      A (+13 more)

### Community 15 - "Test Api"
Cohesion: 0.10
Nodes (17): FileResponse, ge, le, delete_run(), get_run(), get_run_artifact(), get_run_result(), get_run_trace() (+9 more)

### Community 16 - "Reconcile-Utils"
Cohesion: 0.13
Nodes (35): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatLeaders(), formatUnassignedReasons(), GameFlowCard(), HeaderSection(), matchWinner(), ProgressiveScoreSection() (+27 more)

### Community 17 - "Test Api"
Cohesion: 0.07
Nodes (23): PipelineConfig, Override the default extractor for a specific section., Configuration object that defines which model/provider to use     for each phase, Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider. (+15 more)

### Community 18 - "Tsconfig"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "Exceptions"
Cohesion: 0.13
Nodes (11): ConfigurationError, InputError, OcrEngineError, Any, Exception, Serializar al formato de respuesta de error estandarizado., Error en la configuración del pipeline (.env, providers, API keys)., Error con la imagen de entrada (no existe, corrupta, formato inválido). (+3 more)

### Community 20 - "Runs"
Cohesion: 0.26
Nodes (10): _convert_dict(), _convert_node(), _convert_type(), load_schema(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Load a JSON schema by name, optionally converting for a specific provider. (+2 more)

### Community 21 - "MCP HTTP Client"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "Test Hardening"
Cohesion: 0.12
Nodes (26): BaseModel, FastAPI, File, Form, apply_server_defaults(), build_config(), parse_options_json(), HTTPException (+18 more)

### Community 23 - "Docstrange"
Cohesion: 0.08
Nodes (22): _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest, EnteredFromActivityTest, _ExplodingRule (+14 more)

### Community 24 - "MCP Auth Verifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "Cropper"
Cohesion: 0.21
Nodes (14): Cropper, Responsible for detecting and cropping sections from a FIBA scoresheet image., Extractor, Responsible for extracting structured data from section images.     Uses a Model, CropperFallbackTest, ExtractorFallbackTest, Any, Path (+6 more)

### Community 26 - "Test Mcp Auth"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "Api Keys"
Cohesion: 0.16
Nodes (20): delete_api_key(), get_account_by_id(), list_accounts(), list_api_keys(), List all accounts (admin use). Emails are included for the admin picker., Insert a new API key record in Supabase and return the stored row., Delete an API key row. Returns the deleted row when available., List API keys for an account. Returns prefix, name, status, timestamps only. (+12 more)

### Community 28 - "Registry"
Cohesion: 0.15
Nodes (18): Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug, Validation plugin system for FIBA scoresheet OCR.  Architecture: - base: Validat, get(), get_all(), get_by_category(), get_core_names(), get_names() (+10 more)

### Community 29 - "Toolbox"
Cohesion: 0.21
Nodes (16): _emit(), _is_path_within(), OcrToolbox, Any, Path, Composable OCR operations with structured results and tracing., Return True if ``path`` resolves inside ``parent``., Collects step traces and persists them as JSON. (+8 more)

### Community 30 - "Sections"
Cohesion: 0.15
Nodes (18): readDraft(), pluginsFromWarnings(), ReconcileClient(), ReconcileSectionEditor(), gameTitle(), buildSheetSections(), firstActionableSection(), nextSectionId() (+10 more)

### Community 31 - "Ui"
Cohesion: 0.20
Nodes (9): formatFinalScore(), buildPreview(), SubmitClient(), EmptyState(), NumberField(), Panel(), SeverityChip(), StatusBanner() (+1 more)

### Community 32 - "Tsconfig.Test"
Cohesion: 0.09
Nodes (22): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+14 more)

### Community 33 - "Server"
Cohesion: 0.13
Nodes (13): FastMCP, auth_from_env(), Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "Auth Api Key"
Cohesion: 0.05
Nodes (108): Correction, CorrectionRule, ABC, Any, Base types for the cross-section correction phase.  A correction rule infers a m, One inferred change to the extracted result, with its original reading kept., Base class for correction rules.      Every rule must define:     - name: unique, Write high-confidence values into ``data`` and return one ``Correction`` per fin (+100 more)

### Community 35 - "Artifact Store"
Cohesion: 0.08
Nodes (19): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path., _sum_usage() (+11 more)

### Community 36 - "Account"
Cohesion: 0.14
Nodes (21): POST(), getSafeNextPath(), LoginPayload, POST(), QuickstartPage(), Home(), TestLayout(), Account (+13 more)

### Community 37 - "Test Mcp Client"
Cohesion: 0.20
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Enhancer"
Cohesion: 0.15
Nodes (20): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, create_orientation_thumbnail() (+12 more)

### Community 39 - "Fiba Rules"
Cohesion: 0.13
Nodes (14): create_warning(), Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule)., Validate that teams do not exceed 4 team fouls per quarter (FIBA rule)., TeamFoulsPlugin (+6 more)

### Community 40 - "Smoke Async Api"
Cohesion: 0.24
Nodes (19): Exception, cleanup_run(), get_json(), guess_mime_type(), main(), make_run_id(), parse_args(), parse_json_response() (+11 more)

### Community 41 - "Me"
Cohesion: 0.17
Nodes (19): _apply_clahe(), _apply_gamma(), _enhance_image(), enhance_sections(), _normalize_grid_mode(), ndarray, Path, Enhancer — Image preprocessing phase for FIBA section crops.  Applies three enha (+11 more)

### Community 42 - "Test Phase2 Quality"
Cohesion: 0.13
Nodes (5): Sliding-window limiter for run creation, keyed per token. A limit of 0 disables, RunRateLimiter, _patch_memory_rate_limit_store(), RateLimiterTest, Keep existing HTTP quota tests on the in-memory store despite Supabase env.

### Community 43 - "Preprocessor"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 44 - "Base"
Cohesion: 0.14
Nodes (13): compute_confidence(), determine_match_status(), ABC, Any, Base types for the validation plugin system.  Defines the ValidationPlugin proto, Run validations on extracted data. Returns a list of warnings., Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally (+5 more)

### Community 45 - "Image Utils"
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Ocr Engine Core Types"
Cohesion: 0.17
Nodes (17): invalidate_api_key_cache(), Evict cached API keys by key_hash or account_id after revocation/deletion., engine_error_response(), error_response(), Any, HTTPException, bootstrap_api_key(), create_api_key() (+9 more)

### Community 47 - "Referee Demo Types"
Cohesion: 0.13
Nodes (14): ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, IssueSeverity, OcrFooter, OcrPlayer, OcrTeam, PlayerPoints (+6 more)

### Community 48 - "Test Grid Removal"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Extract only colored ink (red/blue handwriting) onto a clean background. (+8 more)

### Community 49 - "main"
Cohesion: 0.15
Nodes (13): find_active_key_by_hash(), Find an active API key by its hash. Returns the key row or None., Fire-and-forget update of last_used_at for an API key., update_last_used_at(), _cache_get(), _cache_set(), JSONResponse, Return (account_id, status) from cache if present and not expired. (+5 more)

### Community 50 - "Evaluate Dataset"
Cohesion: 0.23
Nodes (14): compare_values(), count_fields(), count_matches(), evaluate_sheet(), main(), print_mismatches(), Any, Evaluate OCR pipeline results against ground truth for all sheets.  Compares eve (+6 more)

### Community 51 - "Gemini"
Cohesion: 0.13
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "Nav"
Cohesion: 0.25
Nodes (6): AdminLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks

### Community 53 - "Club Layout"
Cohesion: 0.17
Nodes (10): ClubDemoLayout(), metadata, metadata, PlayerDemoLayout(), metadata, RefereeDemoLayout(), DemoTabs(), DemoTabs() (+2 more)

### Community 54 - "Cv Progressive Score"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "Tracing"
Cohesion: 0.18
Nodes (8): ProviderRateLimitError, ProviderServerError, Rate limit excedido (429) — reintentable con backoff., Error del lado del servidor (5xx) — reintentable., ParsingHelpersTest, Minimal concrete provider that records request attempts., RetryPolicyTest, _StubProvider

### Community 56 - "Plugins"
Cohesion: 0.25
Nodes (12): DocsLinksTest, extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path, Return tracked/source Markdown files outside ignored/generated directories., Return lines outside fenced code blocks. (+4 more)

### Community 57 - "Validation"
Cohesion: 0.22
Nodes (17): buildSubmissionPayload(), text(), computeReconciliation(), ENGINE_WARNING_TITLES, engineTitle(), finalScore(), normalize(), normalizeSeverity() (+9 more)

### Community 58 - "Tracing"
Cohesion: 0.11
Nodes (26): ALL_QUARTERS, computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal(), extractTeamRegulationQuarters() (+18 more)

### Community 59 - "FibaOcrPipeline Orchestrator"
Cohesion: 0.19
Nodes (7): FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima, Build TokenUsage from another TokenUsage, ProviderUsage, dict, or None.

### Community 60 - "Invite-Setup-Card"
Cohesion: 0.21
Nodes (6): 13 Validation Plugins (11 Default Core, 2 Opt-In) & Confidence, Runs selected validation plugins against extracted data.      Usage:         # D, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "Deploy Cloudrun"
Cohesion: 0.11
Nodes (30): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), find_user_by_email(), main(), parse_args(), Any (+22 more)

### Community 62 - "Repo Guardrails & Contributing"
Cohesion: 0.23
Nodes (4): MemoryRateLimitStore, Path, In-memory sliding-window store, optionally persisted to a JSON file.      Used a, McpPathToolTest

### Community 64 - "Tools"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "Registry"
Cohesion: 0.15
Nodes (10): Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category., Get all registered plugin names. (+2 more)

### Community 66 - "load_schema"
Cohesion: 0.10
Nodes (15): Helpers for recording OCR run artifacts., FibaOcrPipeline — Complete pipeline orchestrator (model-agnostic).  This module, Agent-ready tool layer for the FIBA OCR engine.  The toolbox exposes atomic oper, _exception_to_dict(), Any, Trace recording for OCR engine runs., _timestamp_iso(), _duration_ms() (+7 more)

### Community 67 - "League-Store"
Cohesion: 0.29
Nodes (7): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueRecord

### Community 68 - "Pipeline Config"
Cohesion: 0.09
Nodes (21): Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box., Normalize section names, handling common aliases. (+13 more)

### Community 69 - "GlmProvider"
Cohesion: 0.15
Nodes (11): ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration., GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c (+3 more)

### Community 70 - "resolve_default_extractor_reasoning"
Cohesion: 0.07
Nodes (38): ProviderAuthError, ProviderConnectionError, ProviderError, ProviderInvalidResponseError, ProviderTimeoutError, Excepción base y jerarquía para el OCR Engine.  Toda excepción del engine hereda, Error originado en un provider de IA externo., Error de autenticación (401/403) — API key inválida o sin permisos. (+30 more)

### Community 71 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.13
Nodes (23): INITIAL_STORE, average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractClubQuarterScores(), extractTeamStats() (+15 more)

### Community 72 - "Image Utils"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 73 - "normalize_provider_name"
Cohesion: 0.36
Nodes (4): assertBrowserEnv(), siteConfig, createClient(), useSupabaseSession()

### Community 74 - "Base"
Cohesion: 0.06
Nodes (49): OrientationMode, find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., build_reasoning_config(), default_extractor_reasoning() (+41 more)

### Community 75 - "Submissions Route"
Cohesion: 0.28
Nodes (11): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), LeagueValidationResult (+3 more)

### Community 76 - "main"
Cohesion: 0.08
Nodes (27): Core Cropper — Model-agnostic section detection, validation, and cropping.  This, ExtractionError, PipelineError, Error genérico durante una fase del pipeline., Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Any (+19 more)

### Community 77 - "Test Auth"
Cohesion: 0.18
Nodes (8): AccountPayload, AccountRole, AssignedDemo, demoHomePaths, demoLabels, destinationForAccount(), InviteSetupCard(), InviteStatus

### Community 78 - "detect_and_fix_orientation"
Cohesion: 0.11
Nodes (28): CaptureClient(), ACCEPTED_IMAGE_TYPES, CheckIcon(), extractRunError(), formatFileSize(), RunStatusBadge(), UploadIcon(), CaptureClient() (+20 more)

### Community 79 - "resolve_orientation_model"
Cohesion: 0.24
Nodes (6): generate_api_key(), hash_api_key(), Generate an OCR API key and return (raw_key, key_hash, key_prefix).      The raw, Return the SHA-256 hash of an API key., GenerateApiKeyTest, UpdateLastUsedAtTest

### Community 80 - "Origin"
Cohesion: 0.22
Nodes (15): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), DEMOS, requireAdminAccount(), cleanHost(), firstHeaderValue() (+7 more)

### Community 81 - "run_with_provider_fallback"
Cohesion: 0.22
Nodes (7): Maintainer Warning Signs & Hard Questions, docs/EVALUATION.md (Dataset Ground-Truth Evaluation), Canonical Env, API, MCP, CLI & Supabase Contracts, Documentation Authority Matrix, Documentation Surface Catalog, DOCS.md (Canonical Technical Reference), README.md (Project Landing & Quickstart)

### Community 82 - "OpenrouterProvider"
Cohesion: 0.13
Nodes (12): Whether a provider's structured_completion accepts agentic_mode.      Cached per, _supports_agentic_mode(), Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:, OpenrouterProvider, Any (+4 more)

### Community 83 - "name-match.ts"
Cohesion: 0.32
Nodes (7): OrientationAngle, _call_llm_fallback(), _parse_llm_rotation(), _parse_rotation_angle(), Parse a clockwise rotation angle (0, 90, 180, or 270) from int or string., Extract a valid clockwise rotation angle from a structured completion payload., Classify orientation via the fallback vision ``ModelProvider``.

### Community 84 - "club-demo/storage.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - "verify_supabase_jwt"
Cohesion: 0.50
Nodes (3): Verify a Supabase session JWT and return normalized user claims.      Supabase p, verify_supabase_jwt(), VerifySupabaseJwtTest

### Community 86 - "ApiSettings"
Cohesion: 0.12
Nodes (17): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), Codebase Compass & Runtime Split, Golden Placement Rule & Package Ownership (+9 more)

### Community 87 - "sanitize_for_public_response"
Cohesion: 0.10
Nodes (14): Any, Remove local filesystem paths from API responses in production., _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins() (+6 more)

### Community 88 - "App Layout"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "ErrorCode"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

### Community 90 - "smoke_async_mcp.py"
Cohesion: 0.33
Nodes (10): _assert_success(), _call_tool_data(), main(), parse_args(), Any, Client, Namespace, Path (+2 more)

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
Cohesion: 0.33
Nodes (4): is_api_key_request(), Request, Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th, IsApiKeyRequestTest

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
Cohesion: 0.19
Nodes (9): packages/cli/AGENTS.md (CLI Guardrails Stub), main(), _output_error(), _output_success(), Entry point for running the FIBA OCR pipeline with model selection., Output a successful pipeline result., Output a pipeline error in standardized format., packages/mcp/AGENTS.md (MCP Guardrails Stub) (+1 more)

### Community 118 - "main"
Cohesion: 0.43
Nodes (7): fail(), is_sensitive(), main(), md5_file(), Any, Path, source_locations()

### Community 119 - "_JevDecisionError"
Cohesion: 0.20
Nodes (9): buttonLabel(), CaptureClient(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, OcrResult (+1 more)

### Community 120 - "resolve_orientation_mode"
Cohesion: 0.43
Nodes (7): find_user_by_email(), main(), parse_args(), Any, Namespace, require_env(), resolve_user_id()

### Community 121 - "CONTRIBUTING.md"
Cohesion: 0.33
Nodes (5): Fail-Closed Shared Quotas & Production Sanitization, packages/api/AGENTS.md (API Guardrails Stub), Skill: api-error-envelope, 60s Key Cache & Mandatory Eviction on Delete, Skill: api-key-auth

### Community 122 - "resolve_correction_mode"
Cohesion: 0.50
Nodes (3): _JevDecisionError, Exception, Internal recoverable error signaling fallback from Jev to cropper LLM.

## Knowledge Gaps
- **154 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+149 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PipelineConfig` connect `Test Api` to `load_schema`, `Async Run Execution & Repo`, `main`, `GlmProvider`, `Base`, `Test Provider Http Base`, `Core Pipeline Docs`, `Gemini`, `Test Hardening`, `Docstrange`, `Cropper`, `resolve_correction_mode`, `FibaOcrPipeline Orchestrator`, `Toolbox`?**
  _High betweenness centrality (0.203) - this node is a cross-community bridge._
- **Why does `authorizeDemoApiAccess()` connect `Submissions Route` to `Account`, `main`?**
  _High betweenness centrality (0.194) - this node is a cross-community bridge._
- **Why does `main()` connect `main` to `Enhancer`, `Base`, `Test Api`, `Exceptions`, `FibaOcrPipeline Orchestrator`?**
  _High betweenness centrality (0.190) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 37 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 34 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 34 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split`) actually correct?**
  _`OcrApiClient` has 9 INFERRED edges - model-reasoned connections that need verification._