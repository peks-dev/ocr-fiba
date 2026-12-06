# Graph Report - ocr-engine  (2026-12-06)

## Corpus Check
- 272 files · ~137,321 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2638 nodes · 6597 edges · 119 communities (109 shown, 10 thin omitted)
- Extraction: 92% EXTRACTED · 8% INFERRED · 0% AMBIGUOUS · INFERRED: 515 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d528480b`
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
- ExtractorDefaultsAndHelpersTest

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 99 edges
2. `OcrToolbox` - 85 edges
3. `TokenUsage` - 75 edges
4. `OcrApiClient` - 55 edges
5. `Correction` - 48 edges
6. `RunRepository` - 45 edges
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

## Communities (119 total, 10 thin omitted)

### Community 0 - "Result-Utils"
Cohesion: 0.16
Nodes (12): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+4 more)

### Community 1 - "Extractor"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 2 - "Stats-Utils"
Cohesion: 0.10
Nodes (26): HistoryClient(), ProgressClient(), getPlayerInsight(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS (+18 more)

### Community 3 - "Output Builder"
Cohesion: 0.06
Nodes (52): build_final_output(), _coerce_bool(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+44 more)

### Community 4 - "Async Run Execution & Repo"
Cohesion: 0.07
Nodes (22): Seven-Phase FIBA OCR Pipeline Flow, Future, run_links(), Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor (+14 more)

### Community 5 - "Rate Limit"
Cohesion: 0.04
Nodes (41): is_auth_exempt(), create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars., Run the API app with uvicorn for the ocr-api console script., run(), client_key(), create_rate_limit_store() (+33 more)

### Community 6 - "Api"
Cohesion: 0.09
Nodes (36): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), ACCEPTED_IMAGE_TYPES, extractRunError(), AccountRecord, ApiEnvelope (+28 more)

### Community 7 - "Package"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "Auth Supabase"
Cohesion: 0.13
Nodes (20): forbidden_response(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set(), JSONResponse (+12 more)

### Community 9 - "FastAPI App & Auth Docs"
Cohesion: 0.14
Nodes (10): _is_path_within(), Path, Return True if ``path`` resolves inside ``parent``., new_run_id(), ProviderUsage, Path, Create a compact, sortable-enough run identifier for local executions., Usage reported by a model/provider call. (+2 more)

### Community 10 - "Test Provider Http Base"
Cohesion: 0.06
Nodes (53): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _call_llm_fallback(), detect_and_fix_orientation() (+45 more)

### Community 11 - "Interfaze"
Cohesion: 0.15
Nodes (17): ProviderAuthError, ProviderConnectionError, ProviderTimeoutError, Error de autenticación (401/403) — API key inválida o sin permisos., Timeout en la llamada al provider — reintentable., Error de conexión (DNS, network unreachable) — reintentable., DocstrangeProvider, Any (+9 more)

### Community 12 - "Http Base"
Cohesion: 0.07
Nodes (19): HttpJsonProvider, Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Encode an image as a base64 ``data:`` URI., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text. (+11 more)

### Community 13 - "Plugins Core"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "Core Pipeline Docs"
Cohesion: 0.17
Nodes (12): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, detect_orientation(), Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., DetectionMeta, Metadata from a detection call., _FakeProvider, GeminiDecisionOrientationTest (+4 more)

### Community 15 - "Test Api"
Cohesion: 0.09
Nodes (18): FileResponse, ge, le, is_authorized(), delete_run(), get_run(), get_run_artifact(), get_run_result() (+10 more)

### Community 16 - "Reconcile-Utils"
Cohesion: 0.17
Nodes (27): collectSuspiciousProgressiveIndices(), FooterScoreSection(), HeaderSection(), matchWinner(), ProgressiveScoreSection(), QUARTERS, SectionProps, TeamFoulsSection() (+19 more)

### Community 17 - "Test Api"
Cohesion: 0.20
Nodes (5): Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable.

### Community 18 - "Tsconfig"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "Exceptions"
Cohesion: 0.11
Nodes (13): ConfigurationError, InputError, OcrEngineError, PipelineError, Any, Exception, Serializar al formato de respuesta de error estandarizado., Error en la configuración del pipeline (.env, providers, API keys). (+5 more)

### Community 20 - "Runs"
Cohesion: 0.26
Nodes (10): _convert_dict(), _convert_node(), _convert_type(), load_schema(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Load a JSON schema by name, optionally converting for a specific provider. (+2 more)

### Community 21 - "MCP HTTP Client"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "Test Hardening"
Cohesion: 0.11
Nodes (26): BaseModel, FastAPI, File, Form, apply_server_defaults(), build_config(), parse_options_json(), HTTPException (+18 more)

### Community 23 - "Docstrange"
Cohesion: 0.05
Nodes (35): _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest, CorrectionRereadWiringTest, EnteredFromActivityTest (+27 more)

### Community 24 - "MCP Auth Verifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "Cropper"
Cohesion: 0.20
Nodes (9): buttonLabel(), CaptureClient(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, OcrResult (+1 more)

### Community 26 - "Test Mcp Auth"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "Api Keys"
Cohesion: 0.07
Nodes (50): delete_api_key(), find_active_key_by_hash(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys() (+42 more)

### Community 28 - "Registry"
Cohesion: 0.15
Nodes (18): Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug, Validation plugin system for FIBA scoresheet OCR.  Architecture: - base: Validat, get(), get_all(), get_by_category(), get_core_names(), get_names() (+10 more)

### Community 29 - "Toolbox"
Cohesion: 0.14
Nodes (23): _add_meta_fallbacks(), _add_meta_tokens(), _emit(), OcrToolbox, Any, CellReader, Composable OCR operations with structured results and tracing., Re-read doubtful progressive cells on the run's progressive_score crop, if enabl (+15 more)

### Community 30 - "Sections"
Cohesion: 0.15
Nodes (18): readDraft(), pluginsFromWarnings(), ReconcileClient(), ReconcileSectionEditor(), buildSheetSections(), firstActionableSection(), nextSectionId(), SECTION_ORDER (+10 more)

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
Cohesion: 0.17
Nodes (10): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path., Artifact (+2 more)

### Community 36 - "Account"
Cohesion: 0.17
Nodes (18): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+10 more)

### Community 37 - "Test Mcp Client"
Cohesion: 0.20
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Enhancer"
Cohesion: 0.23
Nodes (14): compare_values(), count_fields(), count_matches(), evaluate_sheet(), main(), print_mismatches(), Any, Evaluate OCR pipeline results against ground truth for all sheets.  Compares eve (+6 more)

### Community 39 - "Fiba Rules"
Cohesion: 0.13
Nodes (14): create_warning(), Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule)., Validate that teams do not exceed 4 team fouls per quarter (FIBA rule)., TeamFoulsPlugin (+6 more)

### Community 40 - "Smoke Async Api"
Cohesion: 0.26
Nodes (18): cleanup_run(), get_json(), guess_mime_type(), main(), make_run_id(), parse_args(), parse_json_response(), Any (+10 more)

### Community 41 - "Me"
Cohesion: 0.10
Nodes (29): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, _apply_clahe() (+21 more)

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
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Ocr Engine Core Types"
Cohesion: 0.11
Nodes (37): Correction, CorrectionRule, ABC, Any, Base types for the cross-section correction phase.  A correction rule infers a m, One inferred change to the extracted result, with its original reading kept., Base class for correction rules.      Every rule must define:     - name: unique, Write high-confidence values into ``data`` and return one ``Correction`` per fin (+29 more)

### Community 47 - "Referee Demo Types"
Cohesion: 0.12
Nodes (15): LeagueValidationResult, ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, LeagueSubmissionPayload, OcrFooter, OcrPlayer, OcrTeam (+7 more)

### Community 48 - "Test Grid Removal"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Extract only colored ink (red/blue handwriting) onto a clean background. (+8 more)

### Community 49 - "main"
Cohesion: 0.08
Nodes (21): Fail-Closed Shared Quotas & Production Sanitization, packages/api/AGENTS.md (API Guardrails Stub), _cache_get(), _cache_set(), is_api_key_request(), JSONResponse, Request, Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th (+13 more)

### Community 50 - "Evaluate Dataset"
Cohesion: 0.16
Nodes (12): Graphify & Engram Agent Workflow, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Maintainer Warning Signs & Hard Questions, docs/EVALUATION.md (Dataset Ground-Truth Evaluation), docs/graphify.md (Pinned Graphify 0.9.26 Workflow), Canonical Env, API, MCP, CLI & Supabase Contracts, Documentation Authority Matrix (+4 more)

### Community 51 - "Gemini"
Cohesion: 0.14
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "Nav"
Cohesion: 0.14
Nodes (13): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+5 more)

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
Cohesion: 0.25
Nodes (12): DocsLinksTest, extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path, Return tracked/source Markdown files outside ignored/generated directories., Return lines outside fenced code blocks. (+4 more)

### Community 57 - "Validation"
Cohesion: 0.17
Nodes (21): buildSubmissionPayload(), formatFinalScore(), gameTitle(), text(), buildPreview(), SubmitClient(), computeReconciliation(), ENGINE_WARNING_TITLES (+13 more)

### Community 58 - "Tracing"
Cohesion: 0.09
Nodes (35): extractClubQuarterScores(), formatLeaders(), formatUnassignedReasons(), GameFlowCard(), summaryBadge(), TeamQuarterBreakdownCard(), ALL_QUARTERS, buildGameFlowSummary() (+27 more)

### Community 59 - "FibaOcrPipeline Orchestrator"
Cohesion: 0.16
Nodes (10): packages/core-engine/AGENTS.md (Core Guardrails Stub), _normalize_grid_mode(), Normalize grid_removal config value to a string mode., FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura (+2 more)

### Community 60 - "Invite-Setup-Card"
Cohesion: 0.19
Nodes (6): 13 Validation Plugins (11 Default Core, 2 Opt-In) & Confidence, Runs selected validation plugins against extracted data.      Usage:         # D, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "Deploy Cloudrun"
Cohesion: 0.08
Nodes (39): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), packages/mcp/AGENTS.md (MCP Guardrails Stub), packages/web/AGENTS.md (Web Guardrails Stub), find_user_by_email(), main() (+31 more)

### Community 62 - "Repo Guardrails & Contributing"
Cohesion: 0.17
Nodes (10): Hard Inward Dependency Direction, Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), Codebase Compass & Runtime Split, Golden Placement Rule & Package Ownership, Skill: architecture-guardrails, skills/catalog.md (Centralized Skills Catalog), Skill: commit-hygiene (+2 more)

### Community 64 - "Tools"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "Registry"
Cohesion: 0.15
Nodes (10): Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category., Get all registered plugin names. (+2 more)

### Community 66 - "load_schema"
Cohesion: 0.09
Nodes (23): OrientationMode, Entry point for running the FIBA OCR pipeline with model selection., Helpers for recording OCR run artifacts., CorrectionMode, Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``). (+15 more)

### Community 67 - "League-Store"
Cohesion: 0.13
Nodes (14): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), IssueSeverity, LeagueRecord (+6 more)

### Community 68 - "Pipeline Config"
Cohesion: 0.08
Nodes (33): Cropper, Any, Path, Core Cropper — Model-agnostic section detection, validation, and cropping.  This, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes. (+25 more)

### Community 69 - "GlmProvider"
Cohesion: 0.12
Nodes (12): Represents token usage from a model call., TokenUsage, GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c, Extract usage from an OpenAI-compatible ``usage`` object., InterfazeProvider (+4 more)

### Community 70 - "resolve_default_extractor_reasoning"
Cohesion: 0.07
Nodes (33): ProviderError, ProviderInvalidResponseError, ProviderRateLimitError, ProviderServerError, Excepción base y jerarquía para el OCR Engine.  Toda excepción del engine hereda, Error originado en un provider de IA externo., Rate limit excedido (429) — reintentable con backoff., Error del lado del servidor (5xx) — reintentable. (+25 more)

### Community 71 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.12
Nodes (26): CaptureClient(), INITIAL_STORE, average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractTeamStats() (+18 more)

### Community 72 - "Image Utils"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 73 - "normalize_provider_name"
Cohesion: 0.21
Nodes (6): _exception_to_dict(), Any, Exception, _sum_usage(), _timestamp_iso(), Aggregate multiple ``ProviderUsage`` records, joining distinct providers/models.

### Community 74 - "Base"
Cohesion: 0.06
Nodes (39): packages/cli/AGENTS.md (CLI Guardrails Stub), find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., main(), _output_error() (+31 more)

### Community 75 - "Submissions Route"
Cohesion: 0.40
Nodes (9): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), validateLeagueSubmissionPayload() (+1 more)

### Community 76 - "main"
Cohesion: 0.09
Nodes (32): ErrorCode, ExtractionError, Error durante la fase de extracción de datos., Catálogo de códigos de error machine-readable., _convert_interfaze_team_json(), ExtractionTarget, Extractor, Any (+24 more)

### Community 77 - "Test Auth"
Cohesion: 0.17
Nodes (24): _compute_points_from_running_score(), Compute points for each event from running_score differences.      The OCR model, Recompute progressive points/periods and per-player quarter scoring in place., Reassign period numbers in progressive_score using footer quarter scores.      T, _reassign_periods_from_footer(), refresh_derived_scoring(), annotate_team_quarter_scoring(), _build_quarter_leaders() (+16 more)

### Community 78 - "detect_and_fix_orientation"
Cohesion: 0.12
Nodes (24): CheckIcon(), formatFileSize(), RunStatusBadge(), UploadIcon(), CaptureClient(), StepState, createSavedGame(), extractPlayers() (+16 more)

### Community 79 - "resolve_orientation_model"
Cohesion: 0.19
Nodes (14): INITIAL_STORE, RosterClient(), addDetectedPlayersToRoster(), deleteRosterPlayer(), EMPTY_STORE, isClubGame(), isClubPlayer(), normalizeNumber() (+6 more)

### Community 80 - "Origin"
Cohesion: 0.20
Nodes (15): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), AssignedDemo, requireAdminAccount(), cleanHost(), firstHeaderValue() (+7 more)

### Community 81 - "run_with_provider_fallback"
Cohesion: 0.24
Nodes (8): CorrectionEngine, Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 82 - "OpenrouterProvider"
Cohesion: 0.20
Nodes (7): ModelProvider, ABC, Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:, Abstract base class for all model providers.      Each provider (Interfaze, Gemi

### Community 83 - "name-match.ts"
Cohesion: 0.17
Nodes (8): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon., PreprocessorSingleWriteTest, ProviderHeadersTest, AgenticCapabilityTest, P3 — capability detection is cached per provider class.

### Community 84 - "club-demo/storage.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - "verify_supabase_jwt"
Cohesion: 0.20
Nodes (10): default_orientation_model_for_provider(), OrientationProvider, Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``).      Accepts ``", Return the default decision model for an orientation provider., Resolve ``OCR_ORIENTATION_MODEL`` based on orientation provider defaults., Resolve ``OCR_ORIENTATION_FALLBACK_PROVIDER`` into ``(is_set, provider)``., Return ``(provider, model, api_key)`` for orientation decision fallback., resolve_optional_orientation_provider() (+2 more)

### Community 86 - "ApiSettings"
Cohesion: 0.29
Nodes (4): _duration_ms(), Any, Convert engine values to plain JSON-compatible structures., to_jsonable()

### Community 87 - "sanitize_for_public_response"
Cohesion: 0.10
Nodes (14): Any, Remove local filesystem paths from API responses in production., _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins() (+6 more)

### Community 88 - "App Layout"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "ErrorCode"
Cohesion: 0.13
Nodes (12): ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration., create_provider(), ProviderType, Create a ModelProvider instance from configuration.      Extra kwargs are passed, Any (+4 more)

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
Cohesion: 0.25
Nodes (6): normalize_exif_orientation(), Materialize EXIF orientation into real pixels and save without EXIF tags.      A, _is_red_rgb(), _make_marked_upright_rgb(), ndarray, Create a white portrait RGB image with a bright red square in the top-left corne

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

## Knowledge Gaps
- **154 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+149 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `authorizeDemoApiAccess()` connect `Submissions Route` to `Base`, `Account`?**
  _High betweenness centrality (0.193) - this node is a cross-community bridge._
- **Why does `main()` connect `Base` to `load_schema`, `Test Provider Http Base`, `Core Pipeline Docs`, `Exceptions`, `FibaOcrPipeline Orchestrator`?**
  _High betweenness centrality (0.178) - this node is a cross-community bridge._
- **Why does `PipelineConfig` connect `Core Pipeline Docs` to `load_schema`, `Async Run Execution & Repo`, `Pipeline Config`, `resolve_default_extractor_reasoning`, `Base`, `Test Provider Http Base`, `main`, `Test Api`, `Gemini`, `name-match.ts`, `verify_supabase_jwt`, `Test Hardening`, `Docstrange`, `ExtractorDefaultsAndHelpersTest`, `ErrorCode`, `FibaOcrPipeline Orchestrator`, `Invite-Setup-Card`, `Toolbox`?**
  _High betweenness centrality (0.177) - this node is a cross-community bridge._
- **Are the 42 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 42 INFERRED edges - model-reasoned connections that need verification._
- **Are the 51 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 51 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split`) actually correct?**
  _`OcrApiClient` has 9 INFERRED edges - model-reasoned connections that need verification._