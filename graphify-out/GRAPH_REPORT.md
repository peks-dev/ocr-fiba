# Graph Report - ocr-engine  (2026-12-06)

## Corpus Check
- 272 files · ~136,713 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2627 nodes · 6561 edges · 118 communities (105 shown, 13 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 513 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bbf7e240`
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
-   Init  
-   Init  
-   Init  
- Next.Config
- Postcss.Config
- Graphify-Check
- Graphify-Update
- Setup-Graphify
- resolve_correction_mode
- prompts/orientation.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 99 edges
2. `OcrToolbox` - 85 edges
3. `TokenUsage` - 75 edges
4. `OcrApiClient` - 55 edges
5. `RunRepository` - 45 edges
6. `Correction` - 45 edges
7. `HttpJsonProvider` - 42 edges
8. `Extractor` - 41 edges
9. `RunTracer` - 39 edges
10. `ToolResult` - 39 edges

## Surprising Connections (you probably didn't know these)
- `60s Key Cache & Mandatory Eviction on Delete` --rationale_for--> `invalidate_api_key_cache()`  [EXTRACTED]
  skills/api-key-auth/SKILL.md → packages/api/src/ocr_engine_api/auth_api_key.py
- `Seven-Phase FIBA OCR Pipeline Flow` --references--> `OcrToolbox`  [EXTRACTED]
  docs/ARCHITECTURE.md → packages/core-engine/src/ocr_engine_core/toolbox.py
- `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split` --conceptually_related_to--> `OcrApiClient`  [INFERRED]
  skills/api-error-envelope/SKILL.md → packages/mcp/src/ocr_engine_mcp/client.py
- `Skill: api-key-auth` --references--> `validate_supabase_session()`  [EXTRACTED]
  skills/api-key-auth/SKILL.md → packages/api/src/ocr_engine_api/auth_supabase.py
- `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split` --rationale_for--> `error_response()`  [EXTRACTED]
  skills/api-error-envelope/SKILL.md → packages/api/src/ocr_engine_api/errors.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Engram-Style Layered Documentation Architecture** — readme_md_landing, docs_md_technical_reference, docs_codebase_guide_landing, agents_md_root_index [INFERRED 0.95]
- **Centralized Agent Skills & Package Stub System** — agents_md_root_index, skills_catalog_index, packages_core_engine_agents_stub, packages_api_agents_stub [INFERRED 0.95]

## Communities (118 total, 13 thin omitted)

### Community 0 - "Result-Utils"
Cohesion: 0.14
Nodes (14): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+6 more)

### Community 1 - "Extractor"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 2 - "Stats-Utils"
Cohesion: 0.18
Nodes (12): ProgressClient(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS, PeriodSummary, roundOneDecimal() (+4 more)

### Community 3 - "Output Builder"
Cohesion: 0.06
Nodes (56): build_final_output(), _coerce_bool(), _compute_points_from_running_score(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell() (+48 more)

### Community 4 - "Async Run Execution & Repo"
Cohesion: 0.07
Nodes (22): Seven-Phase FIBA OCR Pipeline Flow, Future, run_links(), Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor (+14 more)

### Community 5 - "Rate Limit"
Cohesion: 0.07
Nodes (25): Fail-Closed Shared Quotas & Production Sanitization, forbidden_response(), is_auth_exempt(), JSONResponse, unauthorized_response(), create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars. (+17 more)

### Community 6 - "Api"
Cohesion: 0.06
Nodes (46): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountPayload, AccountRole, AssignedDemo, demoHomePaths (+38 more)

### Community 7 - "Package"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "Auth Supabase"
Cohesion: 0.14
Nodes (19): extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set(), JSONResponse, Request, Extract the Bearer token from the Authorization header. (+11 more)

### Community 9 - "FastAPI App & Auth Docs"
Cohesion: 0.07
Nodes (21): create_rate_limit_store(), MemoryRateLimitStore, parse_consume_rate_limit_payload(), Any, Exception, Path, RateLimitBackendError, RateLimitDecision (+13 more)

### Community 10 - "Test Provider Http Base"
Cohesion: 0.11
Nodes (33): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _orientation_questions(), _parse_confidence() (+25 more)

### Community 11 - "Interfaze"
Cohesion: 0.19
Nodes (12): ProviderTimeoutError, Timeout en la llamada al provider — reintentable., DocstrangeProvider, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp (+4 more)

### Community 12 - "Http Base"
Cohesion: 0.07
Nodes (23): ProviderConnectionError, Error de conexión (DNS, network unreachable) — reintentable., Represents token usage from a model call., TokenUsage, HttpJsonProvider, Any, Path, Map an HTTP status code to a typed provider exception. (+15 more)

### Community 13 - "Plugins Core"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "Core Pipeline Docs"
Cohesion: 0.09
Nodes (31): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, ErrorCode, Catálogo de códigos de error machine-readable., detect_and_fix_orientation(), detect_orientation(), _evaluate_decision(), OrientationDecision (+23 more)

### Community 15 - "Test Api"
Cohesion: 0.10
Nodes (18): FileResponse, ge, le, is_authorized(), delete_run(), get_run(), get_run_artifact(), get_run_result() (+10 more)

### Community 16 - "Reconcile-Utils"
Cohesion: 0.13
Nodes (36): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatLeaders(), formatUnassignedReasons(), GameFlowCard(), HeaderSection(), matchWinner(), ProgressiveScoreSection() (+28 more)

### Community 17 - "Test Api"
Cohesion: 0.20
Nodes (5): Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable.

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
Cohesion: 0.21
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "Test Hardening"
Cohesion: 0.11
Nodes (26): BaseModel, FastAPI, File, Form, apply_server_defaults(), build_config(), parse_options_json(), HTTPException (+18 more)

### Community 23 - "Docstrange"
Cohesion: 0.06
Nodes (35): Extractor, Responsible for extracting structured data from section images.     Uses a Model, _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest (+27 more)

### Community 24 - "MCP Auth Verifier"
Cohesion: 0.16
Nodes (5): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, TokenVerifier

### Community 25 - "Cropper"
Cohesion: 0.15
Nodes (19): ProviderAuthError, ProviderError, ProviderRateLimitError, ProviderServerError, Error originado en un provider de IA externo., Error de autenticación (401/403) — API key inválida o sin permisos., Rate limit excedido (429) — reintentable con backoff., Error del lado del servidor (5xx) — reintentable. (+11 more)

### Community 26 - "Test Mcp Auth"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "Api Keys"
Cohesion: 0.07
Nodes (48): delete_api_key(), find_active_key_by_hash(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys() (+40 more)

### Community 28 - "Registry"
Cohesion: 0.15
Nodes (18): Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug, Validation plugin system for FIBA scoresheet OCR.  Architecture: - base: Validat, get(), get_all(), get_by_category(), get_core_names(), get_names() (+10 more)

### Community 29 - "Toolbox"
Cohesion: 0.14
Nodes (22): _add_meta_fallbacks(), _add_meta_tokens(), _emit(), _is_path_within(), OcrToolbox, Any, CellReader, Path (+14 more)

### Community 30 - "Sections"
Cohesion: 0.09
Nodes (28): formatFileSize(), buttonLabel(), CaptureClient(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin (+20 more)

### Community 31 - "Ui"
Cohesion: 0.09
Nodes (41): Correction, One inferred change to the extracted result, with its original reading kept., CorrectionOutcome, Correction Engine — runs the ordered correction rules on a built result.  Runs b, Result of one correction pass., Cross-section correction for FIBA scoresheet OCR.  Infers missing or misread fie, _agrees(), _apply_option() (+33 more)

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
Cohesion: 0.18
Nodes (17): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+9 more)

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
Cohesion: 0.12
Nodes (31): Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), cleanup_run(), get_json(), guess_mime_type(), main(), make_run_id(), parse_args() (+23 more)

### Community 41 - "Me"
Cohesion: 0.17
Nodes (19): _apply_clahe(), _apply_gamma(), _enhance_image(), enhance_sections(), _normalize_grid_mode(), ndarray, Path, Enhancer — Image preprocessing phase for FIBA section crops.  Applies three enha (+11 more)

### Community 42 - "Test Phase2 Quality"
Cohesion: 0.15
Nodes (22): players_match_progressive(), Running score of every mark as an int, or None when unreadable., True when every mark is readable and adds 1..3 points to the previous one., True when a running-score sequence has valid steps and agrees with the footer., Map each readable jersey number to its player index, or None if a number repeats, True when every player's 1/2/3-point counts equal their progressive marks., running_score_values(), scores_fit_footer() (+14 more)

### Community 43 - "Preprocessor"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 44 - "Base"
Cohesion: 0.14
Nodes (13): compute_confidence(), determine_match_status(), ABC, Any, Base types for the validation plugin system.  Defines the ValidationPlugin proto, Run validations on extracted data. Returns a list of warnings., Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally (+5 more)

### Community 45 - "Image Utils"
Cohesion: 0.27
Nodes (8): packages/cli/AGENTS.md (CLI Guardrails Stub), destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Ocr Engine Core Types"
Cohesion: 0.15
Nodes (23): CorrectionRule, ABC, Base types for the cross-section correction phase.  A correction rule infers a m, Base class for correction rules.      Every rule must define:     - name: unique, CorrectionMode, ProgressivePlayerRule, ProgressiveRunningScoreRule, Give unreadable or misattributed progressive marks to the player the box score s (+15 more)

### Community 47 - "Referee Demo Types"
Cohesion: 0.12
Nodes (15): LeagueValidationResult, ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, LeagueSubmissionPayload, OcrFooter, OcrPlayer, OcrTeam (+7 more)

### Community 48 - "Test Grid Removal"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Extract only colored ink (red/blue handwriting) onto a clean background. (+8 more)

### Community 49 - "main"
Cohesion: 0.11
Nodes (19): packages/api/AGENTS.md (API Guardrails Stub), _cache_get(), _cache_set(), JSONResponse, Request, Return (account_id, status) from cache if present and not expired., Store a validated key in the bounded cache., Validate an OCR API key from the request.      Returns None on success (request (+11 more)

### Community 50 - "Evaluate Dataset"
Cohesion: 0.06
Nodes (38): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Maintainer Warning Signs & Hard Questions, Codebase Compass & Runtime Split, Golden Placement Rule & Package Ownership, docs/EVALUATION.md (Dataset Ground-Truth Evaluation) (+30 more)

### Community 51 - "Gemini"
Cohesion: 0.13
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "Nav"
Cohesion: 0.20
Nodes (10): AdminLayout(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks, lookupCurrentUserAccount() (+2 more)

### Community 53 - "Club Layout"
Cohesion: 0.17
Nodes (10): ClubDemoLayout(), metadata, metadata, PlayerDemoLayout(), metadata, RefereeDemoLayout(), DemoTabs(), DemoTabs() (+2 more)

### Community 54 - "Cv Progressive Score"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "Tracing"
Cohesion: 0.16
Nodes (4): Parse bounding boxes from a detection response.          Accepts both the array, ParsingHelpersTest, Minimal concrete provider that records request attempts., _StubProvider

### Community 56 - "Plugins"
Cohesion: 0.25
Nodes (12): DocsLinksTest, extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path, Return tracked/source Markdown files outside ignored/generated directories., Return lines outside fenced code blocks. (+4 more)

### Community 57 - "Validation"
Cohesion: 0.16
Nodes (22): readDraft(), buildSubmissionPayload(), formatFinalScore(), gameTitle(), text(), buildPreview(), SubmitClient(), computeReconciliation() (+14 more)

### Community 58 - "Tracing"
Cohesion: 0.12
Nodes (24): computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal(), extractTeamRegulationQuarters(), GameFlowQuarter (+16 more)

### Community 59 - "FibaOcrPipeline Orchestrator"
Cohesion: 0.17
Nodes (9): packages/core-engine/AGENTS.md (Core Guardrails Stub), FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima, Canonical runs/<run_id>/ Layout & RunTracer.step Contract (+1 more)

### Community 60 - "Invite-Setup-Card"
Cohesion: 0.21
Nodes (6): 13 Validation Plugins (11 Default Core, 2 Opt-In) & Confidence, Runs selected validation plugins against extracted data.      Usage:         # D, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "Deploy Cloudrun"
Cohesion: 0.08
Nodes (39): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), packages/mcp/AGENTS.md (MCP Guardrails Stub), packages/web/AGENTS.md (Web Guardrails Stub), find_user_by_email(), main() (+31 more)

### Community 62 - "Repo Guardrails & Contributing"
Cohesion: 0.17
Nodes (13): HistoryClient(), getPlayerInsight(), isSavedGame(), readSavedGames(), writeSavedGames(), SavedSinglePlayerGame, EmptyState(), formatShotTags() (+5 more)

### Community 64 - "Tools"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "Registry"
Cohesion: 0.15
Nodes (10): Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category., Get all registered plugin names. (+2 more)

### Community 66 - "load_schema"
Cohesion: 0.08
Nodes (22): Helpers for recording OCR run artifacts., FibaOcrPipeline — Complete pipeline orchestrator (model-agnostic).  This module, Agent-ready tool layer for the FIBA OCR engine.  The toolbox exposes atomic oper, _exception_to_dict(), Any, Exception, Trace recording for OCR engine runs., Collects step traces and persists them as JSON. (+14 more)

### Community 67 - "League-Store"
Cohesion: 0.13
Nodes (14): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), IssueSeverity, LeagueRecord (+6 more)

### Community 68 - "Pipeline Config"
Cohesion: 0.08
Nodes (28): Cropper, Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box. (+20 more)

### Community 69 - "GlmProvider"
Cohesion: 0.12
Nodes (14): ProviderType, Factory method to create an Extractor from configuration., GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c, create_provider(), ProviderType (+6 more)

### Community 70 - "resolve_default_extractor_reasoning"
Cohesion: 0.08
Nodes (35): Core Cropper — Model-agnostic section detection, validation, and cropping.  This, ProviderInvalidResponseError, Excepción base y jerarquía para el OCR Engine.  Toda excepción del engine hereda, El provider devolvió una respuesta que no se puede interpretar., Core Extractor — Model-agnostic structured extraction from FIBA sections.  This, Prompts for the Cropping phase (bounding box detection for main sections)., Prompts for the Team Fouls sub-cropping phase (bounding box detection within tea, BoundingBox (+27 more)

### Community 71 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.12
Nodes (26): CaptureClient(), INITIAL_STORE, average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractClubQuarterScores() (+18 more)

### Community 72 - "Image Utils"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 74 - "Base"
Cohesion: 0.04
Nodes (62): OrientationMode, find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., main(), _output_error() (+54 more)

### Community 75 - "Submissions Route"
Cohesion: 0.40
Nodes (9): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), validateLeagueSubmissionPayload() (+1 more)

### Community 76 - "main"
Cohesion: 0.12
Nodes (18): ExtractionError, PipelineError, Error genérico durante una fase del pipeline., Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Any, Path (+10 more)

### Community 77 - "Test Auth"
Cohesion: 0.24
Nodes (18): annotate_team_quarter_scoring(), _build_quarter_leaders(), coerce_int(), _empty_quarter_bucket(), _empty_unassigned_by_quarter(), _empty_unassigned_reasons(), _expected_team_total(), extract_player_shot_counts() (+10 more)

### Community 78 - "detect_and_fix_orientation"
Cohesion: 0.12
Nodes (24): CheckIcon(), extractRunError(), RunStatusBadge(), UploadIcon(), CaptureClient(), StepState, createSavedGame(), extractPlayers() (+16 more)

### Community 79 - "resolve_orientation_model"
Cohesion: 0.19
Nodes (14): INITIAL_STORE, RosterClient(), addDetectedPlayersToRoster(), deleteRosterPlayer(), EMPTY_STORE, isClubGame(), isClubPlayer(), normalizeNumber() (+6 more)

### Community 80 - "Origin"
Cohesion: 0.22
Nodes (14): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), AssignedDemo, cleanHost(), firstHeaderValue(), HeaderReader (+6 more)

### Community 81 - "run_with_provider_fallback"
Cohesion: 0.22
Nodes (6): CorrectionEngine, Any, CellReader, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 82 - "OpenrouterProvider"
Cohesion: 0.13
Nodes (11): Whether a provider's structured_completion accepts agentic_mode.      Cached per, _supports_agentic_mode(), _call_llm_fallback(), Classify orientation via the fallback vision ``ModelProvider``., Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args: (+3 more)

### Community 83 - "name-match.ts"
Cohesion: 0.39
Nodes (4): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon.

### Community 84 - "club-demo/storage.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 87 - "sanitize_for_public_response"
Cohesion: 0.09
Nodes (13): Any, Remove local filesystem paths from API responses in production., _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins() (+5 more)

### Community 88 - "App Layout"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "ErrorCode"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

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
Cohesion: 0.39
Nodes (3): is_api_key_request(), Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th, IsApiKeyRequestTest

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

### Community 122 - "resolve_correction_mode"
Cohesion: 0.50
Nodes (3): _JevDecisionError, Exception, Internal recoverable error signaling fallback from Jev to cropper LLM.

## Knowledge Gaps
- **154 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+149 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **13 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `authorizeDemoApiAccess()` connect `Submissions Route` to `Account`, `Image Utils`, `Nav`?**
  _High betweenness centrality (0.201) - this node is a cross-community bridge._
- **Why does `main()` connect `Base` to `Enhancer`, `Image Utils`, `Core Pipeline Docs`, `Exceptions`, `FibaOcrPipeline Orchestrator`?**
  _High betweenness centrality (0.184) - this node is a cross-community bridge._
- **Why does `PipelineConfig` connect `Core Pipeline Docs` to `load_schema`, `Async Run Execution & Repo`, `Pipeline Config`, `Base`, `Test Provider Http Base`, `Test Api`, `Gemini`, `verify_supabase_jwt`, `Test Hardening`, `Docstrange`, `Cropper`, `resolve_correction_mode`, `FibaOcrPipeline Orchestrator`, `Toolbox`?**
  _High betweenness centrality (0.173) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 42 INFERRED edges - model-reasoned connections that need verification._
- **Are the 51 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 51 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split`) actually correct?**
  _`OcrApiClient` has 9 INFERRED edges - model-reasoned connections that need verification._