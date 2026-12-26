# Graph Report - ocr-fiba  (2026-12-26)

## Corpus Check
- 261 files · ~131,281 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2806 nodes · 7086 edges · 143 communities (126 shown, 17 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 709 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0d1d81b8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- club-demo/capture-client.tsx
- team_markdown_parser.py
- progress-client.tsx
- output_builder.py
- RunRepository
- MemoryRateLimitStore
- api.ts
- devDependencies
- main.py
- enhancer.py
- _post_decision_request
- TokenUsage
- HttpJsonProvider
- core.py
- PipelineConfig
- ApiTest
- reconcile-sections.tsx
- ._resolve_api_key
- compilerOptions
- Any
- extractor.py
- OcrApiClient
- runs.py
- _raw_game
- McpTokenVerifier
- submit-client.tsx
- OcrApiError
- error_response
- validation/__init__.py
- OcrToolbox
- reconcile-client.tsx
- verification.py
- include
- server.py
- rules.py
- Artifact
- account.ts
- FakeSession
- Core Engine (`packages/core-engine`)
- create_warning
- smoke_async_api.py
- image_utils.py
- progressive_rules.py
- preprocessor.py
- test_phase1_robustness.py
- supabase/middleware.ts
- Correction
- referee-demo/types.ts
- main
- auth_api_key.py
- GeminiDefaultsAndWiringTest
- GeminiProvider
- nav.tsx
- requireDemoAccess
- cv_progressive_score.py
- invite-setup-card.tsx
- test_docs_links.py
- validation.ts
- quarter-breakdown.ts
- FibaOcrPipeline
- ValidationEngine
- deploy_cloudrun.sh
- league-store.ts
- pull_request_template.md
- tools.py
- ValidationPlugin
- pipeline_config.py
- web-logic.test.ts
- Cropper
- resolve_default_extractor_reasoning
- _StubProvider
- club-demo/result-utils.ts
- resolve_provider_api_key
- main
- normalize_provider_name
- submissions/route.ts
- Extractor
- coerce_int
- single-player-demo/capture-client.tsx
- club-demo/storage.ts
- admin/page.tsx
- CorrectionEngine
- ocr_engine_core/orientation.py
- OpenrouterProvider
- name-match.ts
- .__post_init__
- toolbox.py
- get_api_settings
- app/layout.tsx
- create_provider
- Path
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
- CroppingError
- commit-msg
- Validation Plugins & Confidence (`core-engine/validation/`)
- pre-commit
- .submit_full_pipeline
- install-git-hooks
- QubridProvider
- referee.py
- use-ocr-run-capture.ts
- docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops)
- main
- resolve_provider_api_key
- Core Engine (`packages/core-engine`)
- auth_supabase.py
- is_api_key_request
- sanitize_for_public_response
- http_exception_handler
- binarize_adaptive
- http_base.py
- glm.py
- serve.sh
- _call_llm_fallback
- .detect_bounding_boxes
- MCP Server (`packages/mcp`)
- prompts/orientation.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 124 edges
2. `OcrToolbox` - 93 edges
3. `TokenUsage` - 76 edges
4. `OcrApiClient` - 63 edges
5. `RunRepository` - 55 edges
6. `Extractor` - 51 edges
7. `Correction` - 48 edges
8. `RunTracer` - 47 edges
9. `RunContext` - 46 edges
10. `ProviderInvalidResponseError` - 42 edges

## Surprising Connections (you probably didn't know these)
- `PathInputTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `RateLimiterTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `ServerDefaultsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `RateLimiterTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py

## Import Cycles
- None detected.

## Communities (143 total, 17 thin omitted)

### Community 0 - "club-demo/capture-client.tsx"
Cohesion: 0.14
Nodes (15): INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow(), formatDateLabel(), playerSeries() (+7 more)

### Community 1 - "team_markdown_parser.py"
Cohesion: 0.05
Nodes (36): AST, AsyncFunctionDef, FunctionDef, Module, ApiCoreContractTests, _call_names(), CoreDisciplineTests, _decorator_names() (+28 more)

### Community 2 - "progress-client.tsx"
Cohesion: 0.18
Nodes (12): ProgressClient(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS, PeriodSummary, roundOneDecimal() (+4 more)

### Community 3 - "output_builder.py"
Cohesion: 0.08
Nodes (45): _coerce_bool(), _compute_points_from_running_score(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+37 more)

### Community 4 - "RunRepository"
Cohesion: 0.09
Nodes (15): run_links(), _is_relative_to(), _list_input_files(), Exception, Path, Reconcile orphaned queued/running statuses when a worker crashed or timed out., Filesystem-backed access to OCR run records., Validate run_id syntax and ensure no run directory already exists for it. (+7 more)

### Community 5 - "MemoryRateLimitStore"
Cohesion: 0.07
Nodes (27): client_key(), create_rate_limit_store(), MemoryRateLimitStore, parse_consume_rate_limit_payload(), Any, Exception, Path, RateLimitBackendError (+19 more)

### Community 6 - "api.ts"
Cohesion: 0.11
Nodes (31): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountRecord, ApiEnvelope, apiFetch(), ApiKeyRecord (+23 more)

### Community 7 - "devDependencies"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "main.py"
Cohesion: 0.07
Nodes (49): Execute OCR runs and update filesystem-backed status., RunExecutor, ConfigurationError, ErrorCode, InputError, OcrEngineError, ProviderAuthError, ProviderConnectionError (+41 more)

### Community 9 - "enhancer.py"
Cohesion: 0.08
Nodes (14): create_app(), _load_project_env(), Load .env from cwd or the repository root without overriding env vars., is_run_creation(), JSONResponse, rate_limit_unavailable_response(), rate_limited_response(), Sliding-window limiter for run creation, keyed per token. A limit of 0 disables (+6 more)

### Community 10 - "_post_decision_request"
Cohesion: 0.10
Nodes (35): OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), detect_and_fix_orientation(), _evaluate_decision(), _orientation_questions() (+27 more)

### Community 11 - "TokenUsage"
Cohesion: 0.22
Nodes (8): Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict., Perform a completion on an image.          If schema is provided, uses JSON outp, Unwrap DocStrange's descriptive wrapper keys.      When no schema is provided, D, Make a call to DocStrange Extraction API using requests library., _unwrap_docstrange_content()

### Community 12 - "HttpJsonProvider"
Cohesion: 0.12
Nodes (14): HttpJsonProvider, Any, Path, Map an HTTP status code to a typed provider exception., Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text. (+6 more)

### Community 13 - "core.py"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "PipelineConfig"
Cohesion: 0.27
Nodes (6): detect_orientation(), Detect the clockwise rotation (0/90/180/270) needed to make a sheet upright., _FakeProvider, GeminiDecisionOrientationTest, _mock_jev_http_response(), OrientationDetectorClientTest

### Community 15 - "ApiTest"
Cohesion: 0.07
Nodes (25): FileResponse, ge, le, is_authorized(), create_run(), delete_run(), get_run(), get_run_artifact() (+17 more)

### Community 16 - "reconcile-sections.tsx"
Cohesion: 0.12
Nodes (37): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatLeaders(), formatUnassignedReasons(), GameFlowCard(), HeaderSection(), matchWinner(), ProgressiveScoreSection() (+29 more)

### Community 17 - "._resolve_api_key"
Cohesion: 0.05
Nodes (35): Future, Any, Path, Raise configuration errors before a run is accepted, not in the background., Submit a local/preview run without holding the HTTP response open., main(), _output_error(), _output_success() (+27 more)

### Community 18 - "compilerOptions"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 20 - "extractor.py"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 21 - "OcrApiClient"
Cohesion: 0.22
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "runs.py"
Cohesion: 0.09
Nodes (33): BaseModel, FastAPI, File, Form, is_auth_exempt(), unauthorized_response(), engine_error_response(), error_response() (+25 more)

### Community 23 - "_raw_game"
Cohesion: 0.05
Nodes (34): _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest, CorrectionRereadWiringTest, EnteredFromActivityTest (+26 more)

### Community 24 - "McpTokenVerifier"
Cohesion: 0.14
Nodes (6): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, McpHardeningPhase3Test, TokenVerifier

### Community 25 - "submit-client.tsx"
Cohesion: 0.16
Nodes (13): readDraft(), buildSubmissionPayload(), formatFinalScore(), gameTitle(), text(), buildPreview(), SubmitClient(), IssueSeverity (+5 more)

### Community 26 - "OcrApiError"
Cohesion: 0.15
Nodes (11): auth_from_env(), probe_ocr_api_key(), _probe_with_session(), Session, Build the HTTP token verifier from the environment.      When MCP_AUTH_TOKEN is, Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "error_response"
Cohesion: 0.07
Nodes (50): delete_api_key(), find_active_key_by_hash(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys() (+42 more)

### Community 28 - "validation/__init__.py"
Cohesion: 0.11
Nodes (24): compute_confidence(), determine_match_status(), Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug (+16 more)

### Community 29 - "OcrToolbox"
Cohesion: 0.24
Nodes (6): _is_red_rgb(), _make_marked_upright_rgb(), ndarray, Path, Create a white portrait RGB image with a bright red square in the top-left corne, ToolboxOrientationIntegrationTest

### Community 30 - "reconcile-client.tsx"
Cohesion: 0.13
Nodes (20): DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, pluginsFromWarnings(), ReconcileClient(), buildSheetSections(), firstActionableSection() (+12 more)

### Community 31 - "verification.py"
Cohesion: 0.10
Nodes (33): _agrees(), _apply_option(), _cell_score(), CellQuery, CellReading, CellReadResult, _cells(), cells_by_team_label() (+25 more)

### Community 32 - "include"
Cohesion: 0.09
Nodes (22): compilerOptions, incremental, isolatedModules, module, moduleResolution, noEmit, outDir, target (+14 more)

### Community 33 - "server.py"
Cohesion: 0.13
Nodes (13): FastMCP, api_key_for_request(), API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Remote MCP adapter for the OCR Engine API., _call_with_client(), _client(), create_mcp(), _json_resource() (+5 more)

### Community 34 - "rules.py"
Cohesion: 0.14
Nodes (40): Counter, boundaries_marked(), extra_points(), final_score(), final_score_corroborated(), footer_section(), numbers_look_alike(), player_label() (+32 more)

### Community 35 - "Artifact"
Cohesion: 0.07
Nodes (41): Build TokenUsage from another TokenUsage, ProviderUsage, dict, or None., _add_meta_fallbacks(), _add_meta_tokens(), _emit(), _is_path_within(), OcrToolbox, Any, CellReader (+33 more)

### Community 36 - "account.ts"
Cohesion: 0.17
Nodes (18): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+10 more)

### Community 37 - "FakeSession"
Cohesion: 0.21
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.12
Nodes (13): Composition Root (`main.py`), Environment Variables (`settings.py`, `main.py`), Error Envelopes (`errors.py`), HTTP API (`packages/api`), HTTP Endpoints, Invariants, Layered Auth, Caches & Troubleshooting, Rate Limiting & Async Run Persistence (+5 more)

### Community 39 - "create_warning"
Cohesion: 0.11
Nodes (16): create_warning(), Any, Run validations on extracted data. Returns a list of warnings., Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule). (+8 more)

### Community 40 - "smoke_async_api.py"
Cohesion: 0.07
Nodes (50): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values() (+42 more)

### Community 41 - "image_utils.py"
Cohesion: 0.13
Nodes (24): _apply_clahe(), _apply_gamma(), _enhance_image(), enhance_sections(), _normalize_grid_mode(), ndarray, Path, Enhancer — Image preprocessing phase for FIBA section crops.  Applies three enha (+16 more)

### Community 42 - "progressive_rules.py"
Cohesion: 0.14
Nodes (10): _exception_to_dict(), Any, Exception, _timestamp_iso(), _duration_ms(), Any, Audit record for one engine step., Convert engine values to plain JSON-compatible structures. (+2 more)

### Community 43 - "preprocessor.py"
Cohesion: 0.14
Nodes (18): CaptureClient(), INITIAL_STORE, createGameFromResult(), teamName(), addClubGame(), ACCEPTED_IMAGE_TYPES, CheckIcon(), extractRunError() (+10 more)

### Community 44 - "test_phase1_robustness.py"
Cohesion: 0.22
Nodes (5): MatchStatusTest, PeriodReassignmentTest, Regression tests for Phase 1 robustness fixes (B2, B3, B4)., B3 — string/odd score types must not crash build_final_output., B4 — warnings without a 'severity' key must not raise KeyError.

### Community 45 - "supabase/middleware.ts"
Cohesion: 0.36
Nodes (7): destinationForMiddlewareAccount(), getAccountForUser(), matchesPrefix(), MiddlewareAccount, updateSession(), config, middleware()

### Community 46 - "Correction"
Cohesion: 0.08
Nodes (50): Correction, CorrectionRule, ABC, Any, Base types for the cross-section correction phase.  A correction rule infers a m, One inferred change to the extracted result, with its original reading kept., Base class for correction rules.      Every rule must define:     - name: unique, Write high-confidence values into ``data`` and return one ``Correction`` per fin (+42 more)

### Community 47 - "referee-demo/types.ts"
Cohesion: 0.12
Nodes (15): ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, OcrFooter, OcrPlayer, OcrResult, OcrTeam, PlayerPoints (+7 more)

### Community 48 - "main"
Cohesion: 0.21
Nodes (16): compare_with_gt(), extract_progressive_score(), isolate_colored_ink(), main(), ndarray, Path, Test: Preprocessing variants for progressive_score section.  Compares multiple p, Remove grid lines via inpainting but restore colored ink pixels afterward. (+8 more)

### Community 49 - "auth_api_key.py"
Cohesion: 0.27
Nodes (5): _cache_get(), _cache_set(), Return (account_id, status) from cache if present and not expired., Store a validated key in the bounded cache., ApiKeyCacheTest

### Community 50 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.32
Nodes (7): find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., load_dotenv(), Load environment variables from a .env file (does not override existing).

### Community 51 - "GeminiProvider"
Cohesion: 0.11
Nodes (12): ProviderInvalidResponseError, El provider devolvió una respuesta que no se puede interpretar., GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio). (+4 more)

### Community 52 - "nav.tsx"
Cohesion: 0.17
Nodes (9): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+1 more)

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
Cohesion: 0.27
Nodes (14): computeReconciliation(), ENGINE_WARNING_TITLES, engineTitle(), finalScore(), normalize(), normalizeSeverity(), playerPointsSum(), quarterLabel() (+6 more)

### Community 58 - "quarter-breakdown.ts"
Cohesion: 0.11
Nodes (27): extractClubQuarterScores(), ALL_QUARTERS, computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal() (+19 more)

### Community 59 - "FibaOcrPipeline"
Cohesion: 0.11
Nodes (11): Represents token usage from a model call., TokenUsage, Extract usage from an OpenAI-compatible ``usage`` object., InterfazeProvider, Any, Path, Interfaze provider implementation., Provider for Interfaze API (https://interfaze.ai). (+3 more)

### Community 60 - "ValidationEngine"
Cohesion: 0.17
Nodes (7): Any, Runs selected validation plugins against extracted data.      Usage:         # D, Run all selected plugins against the data.          Adds 'validation_warnings' a, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "deploy_cloudrun.sh"
Cohesion: 0.30
Nodes (14): build(), deploy_api(), deploy_mcp(), ensure_secret(), g(), grant_secret_access(), infra(), provider_is_gemini() (+6 more)

### Community 62 - "league-store.ts"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

### Community 64 - "tools.py"
Cohesion: 0.36
Nodes (15): OcrApiError, _async_next_actions(), _error_next_actions(), _failed_run_response(), handle_api_error(), inspect_run(), poll_run(), process_submit_response() (+7 more)

### Community 65 - "ValidationPlugin"
Cohesion: 0.14
Nodes (11): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category. (+3 more)

### Community 66 - "pipeline_config.py"
Cohesion: 0.14
Nodes (6): Parse bounding boxes from a detection response.          Accepts both the array, ParsingHelpersTest, Tests for the shared HttpJsonProvider base: retry/backoff and parsing., Minimal concrete provider that records request attempts., RetryPolicyTest, _StubProvider

### Community 67 - "web-logic.test.ts"
Cohesion: 0.26
Nodes (10): _convert_dict(), _convert_node(), _convert_type(), load_schema(), Any, Centralized schemas for the FIBA OCR pipeline.  Schemas are stored in canonical, Convert type field from canonical to Gemini format.      Returns:         Tuple, Load a JSON schema by name, optionally converting for a specific provider. (+2 more)

### Community 68 - "Cropper"
Cohesion: 0.07
Nodes (38): Cropper, Any, Path, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes., Validate a single team fouls bounding box. (+30 more)

### Community 69 - "resolve_default_extractor_reasoning"
Cohesion: 0.23
Nodes (11): build_reasoning_config(), default_extractor_reasoning(), _derive_fallback_extractor_reasoning(), parse_reasoning_config(), Any, Resolve reasoning config for the given extractor provider/model.      Honors OCR, Resolve reasoning config from an optional CLI effort override or defaults., Derive reasoning config for the fallback extractor provider. (+3 more)

### Community 70 - "_StubProvider"
Cohesion: 0.06
Nodes (30): OrientationMode, Helpers for recording OCR run artifacts., Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., Resolve ``OCR_CORRECTION_VERIFY`` (default: True)., Resolve ``OCR_ORIENTATION_CONFIDENCE_THRESHOLD`` in ``[0.0, 1.0]`` (default: 0.8, resolve_correction_verify() (+22 more)

### Community 71 - "club-demo/result-utils.ts"
Cohesion: 0.16
Nodes (19): average(), clubSummary(), computeRegularity(), computeTrend(), extractTeamStats(), normalizeNumber(), normalizeText(), toClubStat() (+11 more)

### Community 72 - "resolve_provider_api_key"
Cohesion: 0.20
Nodes (12): map_model_for_provider(), normalize_provider_name(), ProviderType, Resolve the default extractor provider/model from overrides or env vars.      Re, Resolve an optional provider env var (normalizing ``google`` -> ``gemini``)., Map a primary model name onto an equivalent model slug for ``target_provider``., Normalize and resolve provider/model/reasoning fallback settings., Normalize provider aliases (e.g. ``'google'`` -> ``'gemini'``) to canonical name (+4 more)

### Community 73 - "main"
Cohesion: 0.30
Nodes (8): build_final_output(), _normalize_judge_name(), Build the final output JSON from extraction results.      Applies normalization, Normalize judge name: lowercase, strip whitespace, remove dots.      FIBA scores, _player(), QuarterBreakdownTest, _quarters(), Unit tests for Phase 1 per-player quarter scoring breakdown and period isolation

### Community 74 - "normalize_provider_name"
Cohesion: 0.70
Nodes (4): check_branch(), check_subject(), first_line(), main()

### Community 75 - "submissions/route.ts"
Cohesion: 0.28
Nodes (11): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), LeagueValidationResult (+3 more)

### Community 76 - "Extractor"
Cohesion: 0.06
Nodes (34): ExtractionError, PipelineError, Error genérico durante una fase del pipeline., Error durante la fase de extracción de datos., _convert_interfaze_team_json(), ExtractionTarget, Any, Path (+26 more)

### Community 77 - "coerce_int"
Cohesion: 0.26
Nodes (16): annotate_team_quarter_scoring(), _build_quarter_leaders(), coerce_int(), _empty_quarter_bucket(), _empty_unassigned_by_quarter(), _empty_unassigned_reasons(), _expected_team_total(), extract_player_shot_counts() (+8 more)

### Community 78 - "single-player-demo/capture-client.tsx"
Cohesion: 0.09
Nodes (32): CaptureClient(), StepState, HistoryClient(), createSavedGame(), extractPlayers(), extractTeamPlayers(), formatFinalScore(), formatGameTitle() (+24 more)

### Community 79 - "club-demo/storage.ts"
Cohesion: 0.19
Nodes (14): INITIAL_STORE, RosterClient(), addDetectedPlayersToRoster(), deleteRosterPlayer(), EMPTY_STORE, isClubGame(), isClubPlayer(), normalizeNumber() (+6 more)

### Community 80 - "admin/page.tsx"
Cohesion: 0.22
Nodes (15): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), DEMOS, requireAdminAccount(), cleanHost(), firstHeaderValue() (+7 more)

### Community 81 - "CorrectionEngine"
Cohesion: 0.18
Nodes (10): CorrectionEngine, _finding_key(), Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Identity of a finding across passes: the rule, the field, and the value it propo, Runs correction rules against a built result.      Usage:         engine = Corre (+2 more)

### Community 82 - "ocr_engine_core/orientation.py"
Cohesion: 0.50
Nodes (3): _JevDecisionError, Exception, Internal recoverable error signaling fallback from Jev to cropper LLM.

### Community 84 - "name-match.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - ".__post_init__"
Cohesion: 0.83
Nodes (3): load_baseline(), main(), run_mypy()

### Community 86 - "toolbox.py"
Cohesion: 0.24
Nodes (7): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path.

### Community 87 - "get_api_settings"
Cohesion: 0.29
Nodes (3): ApiSettings, True when the service-role client can be constructed (URL + service key)., validate_api_settings()

### Community 88 - "app/layout.tsx"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "create_provider"
Cohesion: 0.15
Nodes (10): CorrectionMode, Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``)., resolve_correction_mode(), ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration., create_provider() (+2 more)

### Community 90 - "Path"
Cohesion: 0.33
Nodes (5): create_orientation_thumbnail(), Path, Create a JPEG thumbnail (longest side <= ``max_side``) for orientation checks., Rotate an image deterministically by 0, 90, 180, or 270 degrees clockwise., rotate_image_cw()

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

### Community 118 - "CroppingError"
Cohesion: 0.26
Nodes (8): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueRecord, Panel()

### Community 120 - "Validation Plugins & Confidence (`core-engine/validation/`)"
Cohesion: 0.17
Nodes (9): CLI (`packages/cli`), Console Scripts (`packages/cli/pyproject.toml`), Conventions, Invariants, Adding a Plugin, Match Status & Confidence Model (`base.py`), Plugin Selection & Resilience (`engine.py`, `registry.py`), Registered Plugins (14) (+1 more)

### Community 124 - "QubridProvider"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

### Community 125 - "referee.py"
Cohesion: 0.24
Nodes (10): Database Objects, Migration History & Ops Notes, Supabase Schema & Migrations (`supabase/`), find_user_by_email(), main(), parse_args(), Any, Namespace (+2 more)

### Community 126 - "use-ocr-run-capture.ts"
Cohesion: 0.46
Nodes (4): assertBrowserEnv(), siteConfig, createClient(), useSupabaseSession()

### Community 127 - "docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops)"
Cohesion: 0.24
Nodes (10): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), find_user_by_email(), main(), parse_args(), Any (+2 more)

### Community 128 - "main"
Cohesion: 0.29
Nodes (6): FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima

### Community 129 - "resolve_provider_api_key"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 130 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.20
Nodes (10): Core Engine (`packages/core-engine`), Cross-Section Correction (`correction/`), Eight-Phase Pipeline, Extraction Targets (`extractor.py`), Invariants & Extension Recipes, Orchestrators, Orientation Cascade (`orientation.py`), `PipelineConfig` & Core Env Vars (`config/pipeline_config.py`) (+2 more)

### Community 131 - "auth_supabase.py"
Cohesion: 0.13
Nodes (21): forbidden_response(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set(), JSONResponse (+13 more)

### Community 132 - "is_api_key_request"
Cohesion: 0.33
Nodes (4): is_api_key_request(), Request, Return True when the Bearer token is a per-client ``ocr_live_`` API key.      Th, IsApiKeyRequestTest

### Community 133 - "sanitize_for_public_response"
Cohesion: 0.28
Nodes (6): _public_error(), Any, Remove filesystem paths and provider response bodies from API responses in produ, Drop the raw text of unexpected exceptions, which may hold host paths., _sanitize(), sanitize_for_public_response()

### Community 134 - "http_exception_handler"
Cohesion: 0.29
Nodes (8): http_exception_handler(), JSONResponse, Request, Serve every HTTP error with a top-level ``error``, keeping FastAPI's ``detail``., Give FastAPI request validation failures the standard envelope., validation_exception_handler(), RequestValidationError, StarletteHTTPException

### Community 135 - "binarize_adaptive"
Cohesion: 0.36
Nodes (7): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting

### Community 136 - "http_base.py"
Cohesion: 0.25
Nodes (5): ProviderTimeoutError, Timeout en la llamada al provider — reintentable., Gemini provider implementation via Google Generative AI., Shared HTTP/JSON provider base.  Centralizes everything the chat-completion-styl, Qubrid provider implementation via Chat Completion API.  Uses Qubrid's official

### Community 137 - "glm.py"
Cohesion: 0.36
Nodes (5): GlmProvider, Any, Path, GLM (Z.AI) provider implementation via Chat Completion API.  Uses the OpenAI-com, Provider for Z.AI VLM models (GLM-5V-Turbo, GLM-4.6V, etc.)     via the OpenAI-c

### Community 138 - "serve.sh"
Cohesion: 0.50
Nodes (6): ensure_token(), is_running(), print_urls(), serve.sh script, start_service(), stop_service()

### Community 139 - "_call_llm_fallback"
Cohesion: 0.38
Nodes (7): OrientationAngle, _call_llm_fallback(), _parse_llm_rotation(), _parse_rotation_angle(), Parse a clockwise rotation angle (0, 90, 180, or 270) from int or string., Extract a valid clockwise rotation angle from a structured completion payload., Classify orientation via the fallback vision ``ModelProvider``.

### Community 140 - ".detect_bounding_boxes"
Cohesion: 0.40
Nodes (4): Any, Path, Perform a completion on an image.          If schema is provided, uses structure, Detect bounding boxes in an image (used for section cropping).          Args:

### Community 141 - "MCP Server (`packages/mcp`)"
Cohesion: 0.40
Nodes (5): Architecture & Transports, Environment Variables, Invariants, MCP Server (`packages/mcp`), Registered Surface (`create_mcp()` in `server.py`)

## Knowledge Gaps
- **187 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+182 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `PipelineConfig` connect `._resolve_api_key` to `main`, `team_markdown_parser.py`, `main.py`, `_post_decision_request`, `PipelineConfig`, `runs.py`, `_raw_game`, `OcrToolbox`, `Artifact`, `Correction`, `GeminiDefaultsAndWiringTest`, `GeminiProvider`, `Cropper`, `resolve_default_extractor_reasoning`, `_StubProvider`, `resolve_provider_api_key`, `Extractor`, `ocr_engine_core/orientation.py`, `create_provider`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Why does `TokenUsage` connect `FibaOcrPipeline` to `main.py`, `http_base.py`, `_post_decision_request`, `_call_llm_fallback`, `.detect_bounding_boxes`, `TokenUsage`, `PipelineConfig`, `glm.py`, `HttpJsonProvider`, `._resolve_api_key`, `_raw_game`, `OcrToolbox`, `verification.py`, `Artifact`, `GeminiProvider`, `Cropper`, `_StubProvider`, `Extractor`, `OpenrouterProvider`, `QubridProvider`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Why does `OcrApiClient` connect `OcrApiClient` to `tools.py`, `server.py`, `Artifact`, `RunRepository`, `FakeSession`, `main.py`, `McpTokenVerifier`, `OcrApiError`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 62 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `ConfigurationError`) actually correct?**
  _`PipelineConfig` has 62 INFERRED edges - model-reasoned connections that need verification._
- **Are the 61 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 61 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `ApiErrorContractTest`) actually correct?**
  _`OcrApiClient` has 17 INFERRED edges - model-reasoned connections that need verification._