# Graph Report - ocr-engine  (2026-12-03)

## Corpus Check
- 257 files · ~111,347 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2158 nodes · 4997 edges · 106 communities (94 shown, 12 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 369 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7bb9c07e`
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
- Docs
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
- Test Auth
- League-Store
- Pipeline Config
- GlmProvider
- _supports_agentic_mode
- .from_config
- Image Utils
- Any
- Base
- Submissions Route
- CLI & Adapters Docs
- Test Auth
- Qubrid
- Origin
- App Layout
- Evaluate Header
- Evaluate Player Fouls
- Evaluate Progressive Score
- Evaluate Team Identity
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

## God Nodes (most connected - your core abstractions)
1. `TokenUsage` - 84 edges
2. `OcrApiClient` - 55 edges
3. `OcrToolbox` - 54 edges
4. `PipelineConfig` - 51 edges
5. `RunRepository` - 45 edges
6. `HttpJsonProvider` - 42 edges
7. `RunTracer` - 37 edges
8. `ToolResult` - 37 edges
9. `RunContext` - 35 edges
10. `get_api_settings()` - 34 edges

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

## Communities (106 total, 12 thin omitted)

### Community 0 - "Result-Utils"
Cohesion: 0.05
Nodes (63): CaptureClient(), INITIAL_STORE, findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity() (+55 more)

### Community 1 - "Extractor"
Cohesion: 0.16
Nodes (14): ExtractionError, Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Extractor, Any, Path, Core Extractor — Model-agnostic structured extraction from FIBA sections.  This (+6 more)

### Community 2 - "Stats-Utils"
Cohesion: 0.07
Nodes (42): CheckIcon(), CaptureClient(), StepState, HistoryClient(), ProgressClient(), createSavedGame(), extractPlayers(), extractTeamPlayers() (+34 more)

### Community 3 - "Output Builder"
Cohesion: 0.17
Nodes (17): _coerce_bool(), _derive_entry_flags(), _derive_fouls_from_cells(), _is_illegible_entry_mark(), _normalize_personal_fouls(), _normalize_players(), _normalize_team(), _normalize_team_fouls_quarters() (+9 more)

### Community 4 - "Async Run Execution & Repo"
Cohesion: 0.07
Nodes (22): Future, run_links(), Any, Path, Execute OCR runs and update filesystem-backed status., Submit a local/preview run without holding the HTTP response open., RunExecutor, _is_relative_to() (+14 more)

### Community 5 - "Rate Limit"
Cohesion: 0.17
Nodes (15): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+7 more)

### Community 6 - "Api"
Cohesion: 0.10
Nodes (35): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountRecord, ApiEnvelope, apiFetch(), ApiKeyRecord (+27 more)

### Community 7 - "Package"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "Auth Supabase"
Cohesion: 0.11
Nodes (25): forbidden_response(), is_auth_exempt(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set() (+17 more)

### Community 9 - "FastAPI App & Auth Docs"
Cohesion: 0.04
Nodes (39): create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars., client_key(), create_rate_limit_store(), is_run_creation(), MemoryRateLimitStore, parse_consume_rate_limit_payload() (+31 more)

### Community 10 - "Test Provider Http Base"
Cohesion: 0.30
Nodes (13): is_placeholder_row(), is_separator_row(), normalize_token(), parse_fouls(), parse_mark_flag(), parse_nullable_int(), parse_nullable_text(), parse_player_row() (+5 more)

### Community 11 - "Interfaze"
Cohesion: 0.11
Nodes (30): ProviderAuthError, ProviderConnectionError, ProviderError, ProviderInvalidResponseError, ProviderRateLimitError, ProviderServerError, ProviderTimeoutError, Excepción base y jerarquía para el OCR Engine.  Toda excepción del engine hereda (+22 more)

### Community 12 - "Http Base"
Cohesion: 0.07
Nodes (14): Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text., Provider-specific request + response parsing., Parse bounding boxes from a detection response.          Accepts both the array, Default OpenAI-compatible auth headers. Override as needed. (+6 more)

### Community 13 - "Plugins Core"
Cohesion: 0.10
Nodes (23): DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin, PreprocessFallbackPlugin (+15 more)

### Community 14 - "Core Pipeline Docs"
Cohesion: 0.12
Nodes (19): PipelineConfig, Configuration object that defines which model/provider to use     for each phase, detect_orientation(), OrientationDecision, Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., Structured outcome of an image orientation classification., ExifAndImageUtilsTest, _FakeProvider (+11 more)

### Community 15 - "Test Api"
Cohesion: 0.09
Nodes (18): FileResponse, ge, le, is_authorized(), delete_run(), get_run(), get_run_artifact(), get_run_result() (+10 more)

### Community 16 - "Reconcile-Utils"
Cohesion: 0.16
Nodes (28): collectSuspiciousProgressiveIndices(), FooterScoreSection(), HeaderSection(), matchWinner(), ProgressiveScoreSection(), QUARTERS, SectionProps, TeamFoulsSection() (+20 more)

### Community 17 - "Test Api"
Cohesion: 0.10
Nodes (14): Any, Remove local filesystem paths from API responses in production., _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool(), get_api_settings(), parse_cors_origins() (+6 more)

### Community 18 - "Tsconfig"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "Exceptions"
Cohesion: 0.11
Nodes (13): ConfigurationError, InputError, OcrEngineError, PipelineError, Any, Exception, Serializar al formato de respuesta de error estandarizado., Error en la configuración del pipeline (.env, providers, API keys). (+5 more)

### Community 20 - "Runs"
Cohesion: 0.18
Nodes (8): AccountPayload, AccountRole, AssignedDemo, demoHomePaths, demoLabels, destinationForAccount(), InviteSetupCard(), InviteStatus

### Community 21 - "MCP HTTP Client"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "Test Hardening"
Cohesion: 0.12
Nodes (29): BaseModel, FastAPI, File, Form, engine_error_response(), error_response(), Any, HTTPException (+21 more)

### Community 23 - "Docstrange"
Cohesion: 0.09
Nodes (20): Represents token usage from a model call., TokenUsage, DocstrangeProvider, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp (+12 more)

### Community 24 - "MCP Auth Verifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "Cropper"
Cohesion: 0.08
Nodes (37): Cropper, Any, Path, Core Cropper — Model-agnostic section detection, validation, and cropping.  This, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box. (+29 more)

### Community 26 - "Test Mcp Auth"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "Api Keys"
Cohesion: 0.07
Nodes (46): delete_api_key(), find_active_key_by_hash(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys() (+38 more)

### Community 28 - "Registry"
Cohesion: 0.12
Nodes (24): compute_confidence(), determine_match_status(), Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug (+16 more)

### Community 29 - "Toolbox"
Cohesion: 0.22
Nodes (15): _emit(), _is_path_within(), OcrToolbox, Any, Path, Composable OCR operations with structured results and tracing., Return True if ``path`` resolves inside ``parent``., Collects step traces and persists them as JSON. (+7 more)

### Community 30 - "Sections"
Cohesion: 0.10
Nodes (25): buttonLabel(), CaptureClient(), writeDraft(), DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, pluginsFromWarnings() (+17 more)

### Community 31 - "Ui"
Cohesion: 0.15
Nodes (14): readDraft(), buildSubmissionPayload(), formatFinalScore(), gameTitle(), text(), buildPreview(), SubmitClient(), IssueSeverity (+6 more)

### Community 32 - "Tsconfig.Test"
Cohesion: 0.09
Nodes (21): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+13 more)

### Community 33 - "Server"
Cohesion: 0.13
Nodes (13): FastMCP, auth_from_env(), Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "Auth Api Key"
Cohesion: 0.19
Nodes (9): build_final_output(), _normalize_judge_name(), _object_result(), Build the final output JSON from extraction results.      Applies normalization, Normalize judge name: lowercase, strip whitespace, remove dots.      FIBA scores, Safely extract a dict result from the results map., PeriodReassignmentTest, Regression tests for Phase 1 robustness fixes (B2, B3, B4). (+1 more)

### Community 35 - "Artifact Store"
Cohesion: 0.10
Nodes (16): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path., Artifact (+8 more)

### Community 36 - "Account"
Cohesion: 0.18
Nodes (17): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+9 more)

### Community 37 - "Test Mcp Client"
Cohesion: 0.20
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Enhancer"
Cohesion: 0.05
Nodes (65): OrientationAngle, binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting (+57 more)

### Community 39 - "Fiba Rules"
Cohesion: 0.18
Nodes (10): create_warning(), Create a standardized validation warning., Any, Run all selected plugins against the data.          Adds 'validation_warnings' a, PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule). (+2 more)

### Community 40 - "Smoke Async Api"
Cohesion: 0.05
Nodes (60): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), Seven-Phase FIBA OCR Pipeline Flow, Maintainer Warning Signs & Hard Questions (+52 more)

### Community 41 - "Me"
Cohesion: 0.17
Nodes (7): Override the default extractor for a specific section., Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider., SectionOverride

### Community 42 - "Test Phase2 Quality"
Cohesion: 0.21
Nodes (10): _coerce_int(), _compute_points_from_running_score(), _normalize_player_points(), Output Builder — Normalization and construction of the final JSON result.  This, Compute points for each event from running_score differences.      The OCR model, Coerce a score-like value to int, tolerating strings ('21') and floats.      OCR, Normalize player points dict to integer one_point/two_point/tree_point counts., Reassign period numbers in progressive_score using footer quarter scores.      T (+2 more)

### Community 43 - "Preprocessor"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 45 - "Image Utils"
Cohesion: 0.24
Nodes (10): _foul_token(), _normalize_foul_cell(), _normalize_foul_code(), _normalize_foul_kind(), Normalize one atomic foul cell object or legacy string value., Lowercase/strip a raw foul token and map aliases; None if it means empty., Normalize one foul cell/list token, preserving FIBA code detail., Normalize a base foul kind from object-style foul_cells. (+2 more)

### Community 46 - "Ocr Engine Core Types"
Cohesion: 0.29
Nodes (10): _convert_dict(), _convert_node(), _convert_type(), load_schema(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Load a JSON schema by name, optionally converting for a specific provider. (+2 more)

### Community 47 - "Referee Demo Types"
Cohesion: 0.14
Nodes (13): ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, OcrFooter, OcrPlayer, OcrTeam, PlayerPoints, ProgressiveEvent (+5 more)

### Community 48 - "Test Grid Removal"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Extract only colored ink (red/blue handwriting) onto a clean background. (+8 more)

### Community 49 - "Docs"
Cohesion: 0.25
Nodes (6): PlayerPointsSumPlugin, Any, Referee use-case validation plugins — checks useful for officials verifying the, Validate that sum of individual player points equals team final score., Validate that the declared winner has the higher final score., WinnerConsistencyPlugin

### Community 50 - "Evaluate Dataset"
Cohesion: 0.19
Nodes (14): docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values(), count_fields(), count_matches(), evaluate_sheet(), main(), print_mismatches(), Any (+6 more)

### Community 51 - "Gemini"
Cohesion: 0.10
Nodes (12): GeminiProvider, Any, Path, Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Extract text content from a Gemini response., Encode an image as a base64 ``data:`` URI., Encode an image as raw base64 (no data URI prefix). (+4 more)

### Community 52 - "Nav"
Cohesion: 0.16
Nodes (11): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+3 more)

### Community 53 - "Club Layout"
Cohesion: 0.17
Nodes (10): ClubDemoLayout(), metadata, metadata, PlayerDemoLayout(), metadata, RefereeDemoLayout(), DemoTabs(), DemoTabs() (+2 more)

### Community 54 - "Cv Progressive Score"
Cohesion: 0.21
Nodes (14): cell_has_ink(), create_ink_masks(), detect_row_positions(), evaluate(), extract_progressive_score(), main(), ndarray, Path (+6 more)

### Community 55 - "Tracing"
Cohesion: 0.17
Nodes (9): ProviderType, Factory method to create a Cropper from configuration., create_provider(), ProviderType, Create a ModelProvider instance from configuration.      Extra kwargs are passed, OpenrouterProvider, Any, Path (+1 more)

### Community 56 - "Plugins"
Cohesion: 0.25
Nodes (12): DocsLinksTest, extract_heading_anchors(), extract_relative_targets(), github_slug(), iter_markdown_files(), Path, Return tracked/source Markdown files outside ignored/generated directories., Return lines outside fenced code blocks. (+4 more)

### Community 57 - "Validation"
Cohesion: 0.28
Nodes (14): computeReconciliation(), ENGINE_WARNING_TITLES, engineTitle(), finalScore(), normalize(), normalizeSeverity(), playerPointsSum(), quarterLabel() (+6 more)

### Community 58 - "Tracing"
Cohesion: 0.10
Nodes (17): Helpers for recording OCR run artifacts., FibaOcrPipeline — Complete pipeline orchestrator (model-agnostic).  This module, Agent-ready tool layer for the FIBA OCR engine.  The toolbox exposes atomic oper, _exception_to_dict(), Any, Exception, Trace recording for OCR engine runs., _sum_usage() (+9 more)

### Community 59 - "FibaOcrPipeline Orchestrator"
Cohesion: 0.19
Nodes (7): FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima, Build TokenUsage from another TokenUsage, ProviderUsage, dict, or None.

### Community 60 - "Invite-Setup-Card"
Cohesion: 0.15
Nodes (6): 13 Validation Plugins (11 Default Core, 2 Opt-In) & Confidence, Runs selected validation plugins against extracted data.      Usage:         # D, Names of currently active plugins., ValidationEngine, ToolboxTest, ValidationAndConfidenceTest

### Community 61 - "Deploy Cloudrun"
Cohesion: 0.09
Nodes (34): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), find_user_by_email(), main(), parse_args(), Any (+26 more)

### Community 62 - "Repo Guardrails & Contributing"
Cohesion: 0.52
Nodes (3): assertBrowserEnv(), siteConfig, createClient()

### Community 64 - "Tools"
Cohesion: 0.42
Nodes (12): OcrApiError, _async_next_actions(), handle_api_error(), inspect_run(), poll_run(), process_submit_response(), Any, _resources() (+4 more)

### Community 65 - "Registry"
Cohesion: 0.14
Nodes (11): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category. (+3 more)

### Community 66 - "Test Auth"
Cohesion: 0.33
Nodes (6): _normalize_string(), _normalize_strings_in_obj(), Remove diacritical marks (tildes, accents) from a string, preserving ñ/Ñ.      e, Recursively normalize all strings in a data structure to lowercase., Convert string to lowercase, strip whitespace, and remove diacritics. None stays, _strip_diacritics()

### Community 67 - "League-Store"
Cohesion: 0.29
Nodes (7): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueRecord

### Community 68 - "Pipeline Config"
Cohesion: 0.07
Nodes (36): OrientationMode, OrientationProvider, find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., main() (+28 more)

### Community 69 - "GlmProvider"
Cohesion: 0.53
Nodes (4): GlmProvider, Any, Path, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c

### Community 70 - "_supports_agentic_mode"
Cohesion: 0.40
Nodes (4): Whether a provider's structured_completion accepts agentic_mode.      Cached per, _supports_agentic_mode(), AgenticCapabilityTest, P3 — capability detection is cached per provider class.

### Community 72 - "Image Utils"
Cohesion: 0.16
Nodes (9): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, Tests for Phase 3 cleanup (M3 foul aliases, M7 key resolution, P3 capability). (+1 more)

### Community 74 - "Base"
Cohesion: 0.22
Nodes (7): ModelProvider, ABC, Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:, Abstract base class for all model providers.      Each provider (Interfaze, Gemi

### Community 75 - "Submissions Route"
Cohesion: 0.28
Nodes (11): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), LeagueValidationResult (+3 more)

### Community 76 - "CLI & Adapters Docs"
Cohesion: 0.18
Nodes (10): packages/cli/AGENTS.md (CLI Guardrails Stub), packages/mcp/AGENTS.md (MCP Guardrails Stub), packages/web/AGENTS.md (Web Guardrails Stub), destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession() (+2 more)

### Community 77 - "Test Auth"
Cohesion: 0.09
Nodes (19): Fail-Closed Shared Quotas & Production Sanitization, packages/api/AGENTS.md (API Guardrails Stub), _cache_get(), _cache_set(), is_api_key_request(), JSONResponse, Request, Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th (+11 more)

### Community 79 - "Qubrid"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

### Community 80 - "Origin"
Cohesion: 0.22
Nodes (14): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), AssignedDemo, cleanHost(), firstHeaderValue(), HeaderReader (+6 more)

### Community 88 - "App Layout"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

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

### Community 96 - "Login Page"
Cohesion: 0.47
Nodes (3): flowSteps, AuthCard(), getSafeNextPath()

### Community 97 - "Evaluate Entry Marks"
Cohesion: 0.50
Nodes (4): evaluate_sheet(), main(), Any, Evaluate player entered/started extraction against ground truth.  Usage:     pyt

### Community 98 - "Evaluate Player Points"
Cohesion: 0.50
Nodes (4): evaluate_sheet(), main(), Any, Evaluate player points extraction against ground truth.  Usage:     python evalu

### Community 99 - "Eslint.Config"
Cohesion: 0.40
Nodes (4): compat, __dirname, eslintConfig, __filename

### Community 100 - "Pyproject"
Cohesion: 0.60
Nodes (5): ocr-engine-api, ocr-engine-cli, ocr-engine-core, ocr-engine-mcp, ocr-engine-workspace

## Knowledge Gaps
- **140 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+135 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `main()` connect `Pipeline Config` to `Enhancer`, `Me`, `CLI & Adapters Docs`, `Core Pipeline Docs`, `Exceptions`, `FibaOcrPipeline Orchestrator`?**
  _High betweenness centrality (0.175) - this node is a cross-community bridge._
- **Why does `authorizeDemoApiAccess()` connect `Submissions Route` to `CLI & Adapters Docs`, `Account`, `Nav`?**
  _High betweenness centrality (0.154) - this node is a cross-community bridge._
- **Why does `PipelineConfig` connect `Core Pipeline Docs` to `Async Run Execution & Repo`, `Pipeline Config`, `Enhancer`, `Image Utils`, `Me`, `Test Hardening`, `Cropper`, `Tracing`, `FibaOcrPipeline Orchestrator`, `Invite-Setup-Card`, `Toolbox`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 32 inferred relationships involving `TokenUsage` (e.g. with `Cropper` and `ExtractionTarget`) actually correct?**
  _`TokenUsage` has 32 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `Middleware JSONResponse vs FastAPI HTTPException(detail=...) Split`) actually correct?**
  _`OcrApiClient` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 27 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 27 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `_JevDecisionError`) actually correct?**
  _`PipelineConfig` has 17 INFERRED edges - model-reasoned connections that need verification._