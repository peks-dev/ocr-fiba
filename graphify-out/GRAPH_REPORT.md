# Graph Report - ocr-fiba  (2026-12-26)

## Corpus Check
- 253 files · ~126,649 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2716 nodes · 6926 edges · 122 communities (113 shown, 9 thin omitted)
- Extraction: 90% EXTRACTED · 10% INFERRED · 0% AMBIGUOUS · INFERRED: 694 edges (avg confidence: 0.52)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f2de8e94`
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
- evaluate_header.py
- evaluate_player_fouls.py
- evaluate_progressive_score.py
- evaluate_team_identity.py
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
- .submit_full_pipeline
- QubridProvider
- referee.py
- use-ocr-run-capture.ts
- main
- auth_supabase.py

## God Nodes (most connected - your core abstractions)
1. `PipelineConfig` - 115 edges
2. `OcrToolbox` - 93 edges
3. `TokenUsage` - 76 edges
4. `OcrApiClient` - 63 edges
5. `RunRepository` - 55 edges
6. `Extractor` - 53 edges
7. `Correction` - 48 edges
8. `RunTracer` - 47 edges
9. `RunContext` - 46 edges
10. `ProviderInvalidResponseError` - 42 edges

## Surprising Connections (you probably didn't know these)
- `CorsOriginsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `PathInputTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `RateLimiterTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `ServerDefaultsTest` --uses--> `RateLimitBackendError`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py
- `CorsOriginsTest` --uses--> `MemoryRateLimitStore`  [INFERRED]
  tests/test_hardening.py → packages/api/src/ocr_engine_api/rate_limit.py

## Import Cycles
- None detected.

## Communities (122 total, 9 thin omitted)

### Community 0 - "club-demo/capture-client.tsx"
Cohesion: 0.08
Nodes (33): CaptureClient(), INITIAL_STORE, INITIAL_STORE, OverviewClient(), computePlayerTotals(), INITIAL_STORE, PlayersClient(), clubQuarterFlow() (+25 more)

### Community 1 - "team_markdown_parser.py"
Cohesion: 0.12
Nodes (28): FooterMarkdownParseError, _is_separator(), _is_table_header(), _map_period(), parse_footer_markdown(), _parse_int_or_null(), _parse_text_or_null(), ValueError (+20 more)

### Community 2 - "progress-client.tsx"
Cohesion: 0.10
Nodes (25): HistoryClient(), ProgressClient(), getPlayerInsight(), average(), computeSummary(), computeTrend(), GamesPeriod, PERIOD_OPTIONS (+17 more)

### Community 3 - "output_builder.py"
Cohesion: 0.06
Nodes (49): build_final_output(), _coerce_bool(), _derive_entry_flags(), _derive_fouls_from_cells(), _foul_token(), _is_illegible_entry_mark(), _normalize_foul_cell(), _normalize_foul_code() (+41 more)

### Community 4 - "RunRepository"
Cohesion: 0.09
Nodes (15): run_links(), _is_relative_to(), _list_input_files(), Exception, Path, Reconcile orphaned queued/running statuses when a worker crashed or timed out., Filesystem-backed access to OCR run records., Validate run_id syntax and ensure no run directory already exists for it. (+7 more)

### Community 5 - "MemoryRateLimitStore"
Cohesion: 0.07
Nodes (21): create_rate_limit_store(), MemoryRateLimitStore, parse_consume_rate_limit_payload(), Any, Exception, Path, RateLimitBackendError, RateLimitDecision (+13 more)

### Community 6 - "api.ts"
Cohesion: 0.11
Nodes (31): AccountKeysPanel(), KeyStatusChip(), NewApiKeyBanner(), ApiKeysPanel(), AccountRecord, ApiEnvelope, apiFetch(), ApiKeyRecord (+23 more)

### Community 7 - "devDependencies"
Cohesion: 0.05
Nodes (39): eslint, eslint-config-next, next, dependencies, next, react, react-dom, sonner (+31 more)

### Community 8 - "main.py"
Cohesion: 0.06
Nodes (29): is_auth_exempt(), http_exception_handler(), JSONResponse, Request, Serve every HTTP error with a top-level ``error``, keeping FastAPI's ``detail``., Give FastAPI request validation failures the standard envelope., validation_exception_handler(), create_app() (+21 more)

### Community 9 - "enhancer.py"
Cohesion: 0.19
Nodes (17): _apply_clahe(), _apply_gamma(), _enhance_image(), enhance_sections(), ndarray, Path, Enhancer — Image preprocessing phase for FIBA section crops.  Applies three enha, Remove printed grid lines from a document image using morphological operations. (+9 more)

### Community 10 - "_post_decision_request"
Cohesion: 0.09
Nodes (31): OrientationAngle, OrientationSource, _build_gemini_decision_payload(), _build_jev_payload(), _call_gemini_decisions(), _call_jev_decisions(), _JevDecisionError, _orientation_questions() (+23 more)

### Community 11 - "TokenUsage"
Cohesion: 0.08
Nodes (20): _parse_decision_usage(), Normalize Decisions API token usage (OpenRouter or Google Gemini formats)., Represents token usage from a model call., TokenUsage, Any, Path, Extract token usage from DocStrange response., Parse the DocStrange API response into a structured dict. (+12 more)

### Community 12 - "HttpJsonProvider"
Cohesion: 0.07
Nodes (21): HttpJsonProvider, Any, Path, Sleep ``BACKOFF_BASE * 2**(attempt-1)`` (capped) plus jitter., Encode an image as a base64 ``data:`` URI., Encode an image as raw base64 (no data URI prefix)., Strip markdown code fences (```json ... ```) wrapped around JSON., Parse content as JSON, tolerating code fences; fall back to raw_text. (+13 more)

### Community 13 - "core.py"
Cohesion: 0.09
Nodes (25): AppliedCorrectionsPlugin, DuplicateNumbersPlugin, EntryAndFoulsConsistencyPlugin, GhostPlayersPlugin, IllegibleMarksPlugin, _player_shot_counts(), _player_table_points(), PlayerVsProgressivePlugin (+17 more)

### Community 14 - "PipelineConfig"
Cohesion: 0.12
Nodes (18): Raise configuration errors before a run is accepted, not in the background., PipelineConfig, Configuration object that defines which model/provider to use     for each phase, detect_and_fix_orientation(), detect_orientation(), _evaluate_decision(), OrientationDecision, Return a fallback reason if ``decision`` fails geometry or confidence checks. (+10 more)

### Community 15 - "ApiTest"
Cohesion: 0.08
Nodes (26): File, FileResponse, Form, ge, le, is_authorized(), delete_run(), get_run() (+18 more)

### Community 16 - "reconcile-sections.tsx"
Cohesion: 0.15
Nodes (31): collectSuspiciousProgressiveIndices(), FooterScoreSection(), formatUnassignedReasons(), HeaderSection(), matchWinner(), ProgressiveScoreSection(), QUARTERS, SectionProps (+23 more)

### Community 17 - "._resolve_api_key"
Cohesion: 0.14
Nodes (7): Get the API key for the cropper provider., Get the API key for the extractor provider., Resolve the API key for a given provider., Get the override for a section, if any., Get the API key for a section override provider., Return ``(provider, model, api_key)`` for cropper fallback when usable., Return ``(provider, model, api_key, reasoning)`` for extractor fallback.

### Community 18 - "compilerOptions"
Cohesion: 0.07
Nodes (28): compilerOptions, allowJs, esModuleInterop, incremental, isolatedModules, jsx, lib, module (+20 more)

### Community 19 - "Any"
Cohesion: 0.19
Nodes (4): Any, Serializar al formato de respuesta de error estandarizado., Error interno del motor de validación., ValidationEngineError

### Community 20 - "extractor.py"
Cohesion: 0.12
Nodes (20): _convert_interfaze_team_json(), Core Extractor — Model-agnostic structured extraction from FIBA sections.  This, Whether a provider's structured_completion accepts agentic_mode.      Cached per, Convert Interfaze's Spanish-keyed team JSON to the expected format.      Interfa, _supports_agentic_mode(), build_progressive_cells_prompt(), Prompts detallados para extracción de secciones de hojas FIBA. Migrados desde ex, Prompt that asks only about the given cells, keyed by team label ("A" or "B"). (+12 more)

### Community 21 - "OcrApiClient"
Cohesion: 0.21
Nodes (6): OcrApiClient, Any, Response, Session, HTTP client used by the remote MCP adapter., _validate_run_id()

### Community 22 - "runs.py"
Cohesion: 0.13
Nodes (21): BaseModel, FastAPI, engine_error_response(), HTTPException, build_config(), parse_options_json(), HTTPException, unsupported_upload_type_error() (+13 more)

### Community 23 - "_raw_game"
Cohesion: 0.06
Nodes (33): _applied(), BaselineTest, BoxScoreFromProgressiveTest, _built(), CorrectionEngineModesTest, CorrectionModeConfigTest, CorrectionRereadWiringTest, EnteredFromActivityTest (+25 more)

### Community 24 - "McpTokenVerifier"
Cohesion: 0.16
Nodes (5): AccessToken, McpTokenVerifier, Accept the static MCP_AUTH_TOKEN or a validated ``ocr_live_`` API key.      ``oc, McpTokenVerifierTest, TokenVerifier

### Community 25 - "submit-client.tsx"
Cohesion: 0.16
Nodes (13): readDraft(), buildSubmissionPayload(), formatFinalScore(), gameTitle(), text(), buildPreview(), SubmitClient(), IssueSeverity (+5 more)

### Community 26 - "OcrApiError"
Cohesion: 0.14
Nodes (11): api_key_for_request(), probe_ocr_api_key(), _probe_with_session(), Session, API key to send upstream: the caller's ``ocr_live_`` token, else OCR_API_KEY., Return True when the OCR API accepts ``token`` as a bearer key.      Uses GET /v, _encode_artifact_name(), OcrApiError (+3 more)

### Community 27 - "error_response"
Cohesion: 0.08
Nodes (43): delete_api_key(), generate_api_key(), get_account_by_id(), get_account_by_supabase_user_id(), hash_api_key(), list_accounts(), list_api_keys(), List all accounts (admin use). Emails are included for the admin picker. (+35 more)

### Community 28 - "validation/__init__.py"
Cohesion: 0.11
Nodes (24): compute_confidence(), determine_match_status(), Base types for the validation plugin system.  Defines the ValidationPlugin proto, Determine the overall match status based on warning severities., Compute a deterministic, explainable confidence summary per section and globally, _section_for_field(), Validation Engine — orchestrates plugin execution and determines match status., Args:             plugins: List of plugin names, "all" for every registered plug (+16 more)

### Community 29 - "OcrToolbox"
Cohesion: 0.14
Nodes (24): _add_meta_fallbacks(), _add_meta_tokens(), _emit(), _is_path_within(), OcrToolbox, Any, CellReader, Path (+16 more)

### Community 30 - "reconcile-client.tsx"
Cohesion: 0.15
Nodes (18): pluginsFromWarnings(), ReconcileClient(), ReconcileSectionEditor(), buildSheetSections(), firstActionableSection(), nextSectionId(), SECTION_ORDER, sectionFromIssue() (+10 more)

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
Cohesion: 0.16
Nodes (31): boundaries_marked(), extra_points(), final_score(), final_score_corroborated(), footer_section(), numbers_look_alike(), player_label(), progressive_breakdown() (+23 more)

### Community 35 - "Artifact"
Cohesion: 0.10
Nodes (15): ArtifactStore, _guess_image_mime_type(), Any, Path, Small filesystem-backed artifact registry for one run., Copy the source image into the run input directory., Write the final engine result to the run result path., Artifact (+7 more)

### Community 36 - "account.ts"
Cohesion: 0.18
Nodes (17): POST(), getSafeNextPath(), LoginPayload, POST(), Home(), Account, AccountLookupResult, AccountRole (+9 more)

### Community 37 - "FakeSession"
Cohesion: 0.20
Nodes (4): FakeResponse, FakeSession, OcrApiClientTest, Any

### Community 38 - "Core Engine (`packages/core-engine`)"
Cohesion: 0.05
Nodes (37): Composition Root (`main.py`), Environment Variables (`settings.py`, `main.py`), Error Envelopes (`errors.py`), HTTP API (`packages/api`), HTTP Endpoints, Invariants, Layered Auth, Caches & Troubleshooting, Rate Limiting & Async Run Persistence (+29 more)

### Community 39 - "create_warning"
Cohesion: 0.18
Nodes (10): create_warning(), Any, Run validations on extracted data. Returns a list of warnings., Create a standardized validation warning., PlayerFoulsPlugin, Any, FIBA rules validation plugins — rules of the sport of basketball.  These check t, Validate that no player has more than 5 personal fouls (FIBA rule). (+2 more)

### Community 40 - "smoke_async_api.py"
Cohesion: 0.07
Nodes (50): Graphify & Engram Agent Workflow, Hard Inward Dependency Direction, AGENTS.md (Agent Guardrails & Skill Index), CLAUDE.md (@AGENTS.md Pointer), Hybrid Skill Authoring Standard, Trunk-Based Git Workflow (--ff-only), docs/EVALUATION.md (Dataset Ground-Truth Evaluation), compare_values() (+42 more)

### Community 41 - "image_utils.py"
Cohesion: 0.12
Nodes (22): binarize_adaptive(), binarize_otsu(), main(), Path, Binarize a FIBA scoresheet section image for OCR testing.  Standalone utility —, Binarize using adaptive Gaussian thresholding.      Good for images with uneven, Binarize using Otsu's global threshold.      Good for images with even lighting, create_orientation_thumbnail() (+14 more)

### Community 42 - "progressive_rules.py"
Cohesion: 0.15
Nodes (22): players_match_progressive(), Running score of every mark as an int, or None when unreadable., True when every mark is readable and adds 1..3 points to the previous one., True when a running-score sequence has valid steps and agrees with the footer., Map each readable jersey number to its player index, or None if a number repeats, True when every player's 1/2/3-point counts equal their progressive marks., running_score_values(), scores_fit_footer() (+14 more)

### Community 43 - "preprocessor.py"
Cohesion: 0.25
Nodes (18): _apply_inverse_rotation(), _contour_metrics(), _estimate_rotation_angle(), _expand_quad(), _find_best_sheet_contour(), _find_canny_sheet_candidates(), _find_paper_mask_candidates(), _find_sheet_contour() (+10 more)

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
Cohesion: 0.11
Nodes (17): LeagueValidationResult, ConfidenceLevel, ConfidenceSectionKey, ConfidenceSummary, LeagueSubmissionPayload, OcrFooter, OcrPlayer, OcrResult (+9 more)

### Community 48 - "main"
Cohesion: 0.23
Nodes (13): compare_with_gt(), isolate_colored_ink(), main(), ndarray, Path, Extract only colored ink (red/blue handwriting) onto a clean background., Remove grid lines via inpainting but restore colored ink pixels afterward., Remove grid lines via inpainting, protect only handwritten marks (not colored gr (+5 more)

### Community 49 - "auth_api_key.py"
Cohesion: 0.10
Nodes (18): find_active_key_by_hash(), Find an active API key by its hash. Returns the key row or None., Fire-and-forget update of last_used_at for an API key., update_last_used_at(), _cache_get(), _cache_set(), is_api_key_request(), JSONResponse (+10 more)

### Community 50 - "GeminiDefaultsAndWiringTest"
Cohesion: 0.28
Nodes (3): Override the default extractor for a specific section., SectionOverride, GeminiDefaultsAndWiringTest

### Community 51 - "GeminiProvider"
Cohesion: 0.14
Nodes (9): GeminiProvider, Any, Path, Extract non-thought text content from a Gemini response., Attempt to repair truncated JSON by removing incomplete values and closing struc, Provider for Google Gemini models (via Google AI Studio)., Map model family + reasoning effort to Gemini ``thinkingConfig``., Apply a safe output token floor when thinking tokens share ``maxOutputTokens``. (+1 more)

### Community 52 - "nav.tsx"
Cohesion: 0.18
Nodes (11): AdminLayout(), QuickstartPage(), TestLayout(), AccountRole, adminLinks, AssignedDemo, Nav(), testerLinks (+3 more)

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
Nodes (26): ALL_QUARTERS, computeTeamQuarterBreakdown(), createEmptyPointsByQuarter(), emptyBucket(), emptyUnassignedByQuarter(), emptyUnassignedReasons(), expectedTeamTotal(), extractTeamRegulationQuarters() (+18 more)

### Community 59 - "FibaOcrPipeline"
Cohesion: 0.21
Nodes (8): _normalize_grid_mode(), Normalize grid_removal config value to a string mode., FibaOcrPipeline, Any, Path, Save the result JSON to a file., Pipeline completo para procesar hojas de anotación FIBA.     Usa la arquitectura, Run the full pipeline on a FIBA scoresheet image.          Args:             ima

### Community 60 - "ValidationEngine"
Cohesion: 0.17
Nodes (7): Any, Runs selected validation plugins against extracted data.      Usage:         # D, Run all selected plugins against the data.          Adds 'validation_warnings' a, Names of currently active plugins., ValidationEngine, Unit tests for Phase 1 validation plugins, illegible mark propagation, and confi, ValidationAndConfidenceTest

### Community 61 - "deploy_cloudrun.sh"
Cohesion: 0.08
Nodes (40): cloudbuild.yaml (Cloud Run Continuous Deployment), Image-Only Cloud Run Swap Rationale, Vercel Post-Deploy OCR_CORS_ORIGINS Sync, docs/DEPLOYMENT.md (Cloud Run, Vercel & Supabase Ops), Database Objects, Migration History & Ops Notes, Supabase Schema & Migrations (`supabase/`), find_user_by_email() (+32 more)

### Community 62 - "league-store.ts"
Cohesion: 0.26
Nodes (8): LeagueClient(), createSubmission(), errorText(), LeagueStoreError, listSubmissions(), safeJson(), LeagueRecord, Panel()

### Community 64 - "tools.py"
Cohesion: 0.36
Nodes (15): OcrApiError, _async_next_actions(), _error_next_actions(), _failed_run_response(), handle_api_error(), inspect_run(), poll_run(), process_submit_response() (+7 more)

### Community 65 - "ValidationPlugin"
Cohesion: 0.14
Nodes (11): ABC, Base class for validation plugins.      Every plugin must define:     - name: un, ValidationPlugin, Internal singleton-style registry for validation plugins., Register a validation plugin. Overwrites if name already exists., Get a plugin by name, or None if not found., Get all registered plugins., Get all plugins in a given category. (+3 more)

### Community 66 - "pipeline_config.py"
Cohesion: 0.18
Nodes (10): OrientationMode, Pipeline configuration for model selection per phase., Resolve ``OCR_ORIENTATION_ENABLED`` (default: True)., Resolve ``OCR_ORIENTATION_MODE`` (default: ``on_demand``)., Resolve ``OCR_CORRECTION_VERIFY`` (default: True)., Resolve ``OCR_ORIENTATION_CONFIDENCE_THRESHOLD`` in ``[0.0, 1.0]`` (default: 0.8, resolve_correction_verify(), resolve_orientation_confidence_threshold() (+2 more)

### Community 67 - "web-logic.test.ts"
Cohesion: 0.25
Nodes (8): DEFAULT_REFEREE_PLUGIN_IDS, pluginLabel(), REFEREE_PLUGINS, RefereePlugin, formatLeaders(), GameFlowCard(), buildGameFlowSummary(), resolveTeamQuarterBreakdown()

### Community 68 - "Cropper"
Cohesion: 0.08
Nodes (28): Cropper, Any, Path, Core Cropper — Model-agnostic section detection, validation, and cropping.  This, Sub-crop team fouls from already-cropped team sections.          For each team (, Detect team-fouls bounding box for one team with automatic fallback., Detect the team-fouls bounding box for one team (network-bound)., Validate and normalize a list of detected bounding boxes. (+20 more)

### Community 69 - "resolve_default_extractor_reasoning"
Cohesion: 0.23
Nodes (11): build_reasoning_config(), default_extractor_reasoning(), _derive_fallback_extractor_reasoning(), parse_reasoning_config(), Any, Resolve reasoning config for the given extractor provider/model.      Honors OCR, Resolve reasoning config from an optional CLI effort override or defaults., Derive reasoning config for the fallback extractor provider. (+3 more)

### Community 70 - "_StubProvider"
Cohesion: 0.23
Nodes (9): CropperFallbackTest, ExtractorFallbackTest, Any, Path, Unit and integration tests for automatic per-call provider fallback., Configurable stub provider recording schema/max_tokens per call., _StubProvider, _valid_section_boxes() (+1 more)

### Community 71 - "club-demo/result-utils.ts"
Cohesion: 0.16
Nodes (21): average(), clubSummary(), computeRegularity(), computeTrend(), createGameFromResult(), extractClubQuarterScores(), extractTeamStats(), normalizeNumber() (+13 more)

### Community 72 - "resolve_provider_api_key"
Cohesion: 0.22
Nodes (8): env_names_for_provider(), get_api_key(), Candidate env var names for a provider (falls back to the default)., Resolve a provider's API key from its candidate env vars., Resolve an API key from environment variables.      If ``api_key_env`` is given, resolve_provider_api_key(), ApiKeyResolutionTest, M7 — single source of truth for provider → env var names.

### Community 73 - "main"
Cohesion: 0.38
Nodes (6): main(), _output_error(), _output_success(), Entry point for running the FIBA OCR pipeline with model selection., Output a successful pipeline result., Output a pipeline error in standardized format.

### Community 74 - "normalize_provider_name"
Cohesion: 0.20
Nodes (12): apply_server_defaults(), Fill cropper/extractor defaults from server env when the client did not set them, map_model_for_provider(), normalize_provider_name(), ProviderType, Resolve an optional provider env var (normalizing ``google`` -> ``gemini``)., Map a primary model name onto an equivalent model slug for ``target_provider``., Normalize and resolve provider/model/reasoning fallback settings. (+4 more)

### Community 75 - "submissions/route.ts"
Cohesion: 0.40
Nodes (9): AirtableConfig, AirtableRecord, airtableUrl(), GET(), notConfigured(), POST(), readConfig(), validateLeagueSubmissionPayload() (+1 more)

### Community 76 - "Extractor"
Cohesion: 0.06
Nodes (64): Execute OCR runs and update filesystem-backed status., RunExecutor, ConfigurationError, ErrorCode, ExtractionError, InputError, OcrEngineError, PipelineError (+56 more)

### Community 77 - "coerce_int"
Cohesion: 0.17
Nodes (24): _compute_points_from_running_score(), Compute points for each event from running_score differences.      The OCR model, Recompute progressive points/periods and per-player quarter scoring in place., Reassign period numbers in progressive_score using footer quarter scores.      T, _reassign_periods_from_footer(), refresh_derived_scoring(), annotate_team_quarter_scoring(), _build_quarter_leaders() (+16 more)

### Community 78 - "single-player-demo/capture-client.tsx"
Cohesion: 0.11
Nodes (27): CheckIcon(), formatFileSize(), RunStatusBadge(), UploadIcon(), buttonLabel(), CaptureClient(), writeDraft(), CaptureClient() (+19 more)

### Community 80 - "admin/page.tsx"
Cohesion: 0.22
Nodes (14): AdminPage(), demoLabels, inviteTester(), redirectWithMessage(), AssignedDemo, cleanHost(), firstHeaderValue(), HeaderReader (+6 more)

### Community 81 - "CorrectionEngine"
Cohesion: 0.24
Nodes (8): CorrectionEngine, Any, CellReader, Run every rule in order, extend the lists in place, and return the updated copy., Run the rules again after a re-read repaired a progressive score.          Findi, Runs correction rules against a built result.      Usage:         engine = Corre, Names of the rules that run in the current mode., Run every rule and return the (possibly corrected) result.          Each rule wo

### Community 82 - "ocr_engine_core/orientation.py"
Cohesion: 0.06
Nodes (32): _call_llm_fallback(), Orientation detection and deterministic correction for FIBA scoresheets.  Primar, Classify orientation via the fallback vision ``ModelProvider``., Prompt for the orientation detection fallback (0 / 90 / 180 / 270 degrees CW)., ModelProvider, ABC, Any, Path (+24 more)

### Community 83 - "OpenrouterProvider"
Cohesion: 0.27
Nodes (5): OpenrouterProvider, Any, Path, Provider for OpenRouter-hosted models such as google/gemini-4-carbon., ProviderHeadersTest

### Community 84 - "name-match.ts"
Cohesion: 0.36
Nodes (10): findBestRosterNameMatch(), hasRosterNameMatch(), initials(), levenshtein(), NameMatch, nameSimilarity(), normalizePlayerName(), partialTokenScore() (+2 more)

### Community 85 - ".__post_init__"
Cohesion: 0.18
Nodes (10): default_orientation_model_for_provider(), OrientationProvider, Resolve ``OCR_ORIENTATION_PROVIDER`` (default: ``openrouter``).      Accepts ``", Return the default decision model for an orientation provider., Resolve ``OCR_ORIENTATION_MODEL`` based on orientation provider defaults., Resolve ``OCR_ORIENTATION_FALLBACK_PROVIDER`` into ``(is_set, provider)``., Return ``(provider, model, api_key)`` for orientation decision fallback., resolve_optional_orientation_provider() (+2 more)

### Community 86 - "toolbox.py"
Cohesion: 0.07
Nodes (24): Helpers for recording OCR run artifacts., FibaOcrPipeline — Complete pipeline orchestrator (model-agnostic).  This module, Agent-ready tool layer for the FIBA OCR engine.  The toolbox exposes atomic oper, _exception_to_dict(), Any, Exception, Trace recording for OCR engine runs., _sum_usage() (+16 more)

### Community 87 - "get_api_settings"
Cohesion: 0.09
Nodes (14): _public_error(), Any, Remove filesystem paths and provider response bodies from API responses in produ, Drop the raw text of unexpected exceptions, which may hold host paths., _sanitize(), sanitize_for_public_response(), ApiSettings, _env_bool() (+6 more)

### Community 88 - "app/layout.tsx"
Cohesion: 0.33
Nodes (4): bodyFont, headingFont, metadata, AppToaster()

### Community 89 - "create_provider"
Cohesion: 0.10
Nodes (17): CorrectionMode, Resolve ``OCR_CORRECTION_MODE`` (default: ``apply``)., resolve_correction_mode(), ProviderType, Factory method to create a Cropper from configuration., ProviderType, Factory method to create an Extractor from configuration., GlmProvider (+9 more)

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
Cohesion: 0.19
Nodes (11): CroppingError, Error durante la fase de detección y recorte de secciones., DetectionMeta, Metadata from a detection call., ExifAndImageUtilsTest, _is_red_rgb(), _make_marked_upright_rgb(), ndarray (+3 more)

### Community 122 - ".submit_full_pipeline"
Cohesion: 0.33
Nodes (4): Future, Any, Path, Submit a local/preview run without holding the HTTP response open.

### Community 124 - "QubridProvider"
Cohesion: 0.33
Nodes (5): Any, Path, QubridProvider, Provider for Qubrid-hosted multimodal models such as Qwen/Qwen3-VL-Flash., Extract the first choice finish reason, if present.

### Community 125 - "referee.py"
Cohesion: 0.25
Nodes (6): PlayerPointsSumPlugin, Any, Referee use-case validation plugins — checks useful for officials verifying the, Validate that sum of individual player points equals team final score., Validate that the declared winner has the higher final score., WinnerConsistencyPlugin

### Community 126 - "use-ocr-run-capture.ts"
Cohesion: 0.19
Nodes (9): ACCEPTED_IMAGE_TYPES, extractRunError(), RunRecord, assertBrowserEnv(), siteConfig, createClient(), useSupabaseSession(), CaptureMessages (+1 more)

### Community 128 - "main"
Cohesion: 0.32
Nodes (7): find_image(), main(), Path, Batch runner: process the entire FIBA scoresheet dataset through the pipeline., Find the .jpg image inside a sheet directory., Resolve the default extractor provider/model from overrides or env vars.      Re, resolve_default_extractor()

### Community 131 - "auth_supabase.py"
Cohesion: 0.12
Nodes (22): forbidden_response(), JSONResponse, extract_bearer_token(), is_jwt_request(), _jwt_cache_get(), _jwt_cache_key(), _jwt_cache_set(), JSONResponse (+14 more)

## Knowledge Gaps
- **187 isolated node(s):** `ocr-engine-mcp`, `__filename`, `__dirname`, `compat`, `eslintConfig` (+182 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TokenUsage` connect `TokenUsage` to `Cropper`, `_StubProvider`, `Extractor`, `HttpJsonProvider`, `PipelineConfig`, `test_phase1_robustness.py`, `ocr_engine_core/orientation.py`, `GeminiProvider`, `extractor.py`, `OpenrouterProvider`, `toolbox.py`, `CroppingError`, `create_provider`, `FibaOcrPipeline`, `QubridProvider`, `OcrToolbox`, `verification.py`?**
  _High betweenness centrality (0.054) - this node is a cross-community bridge._
- **Why does `PipelineConfig` connect `PipelineConfig` to `main`, `_post_decision_request`, `TokenUsage`, `._resolve_api_key`, `runs.py`, `_raw_game`, `OcrToolbox`, `GeminiDefaultsAndWiringTest`, `GeminiProvider`, `FibaOcrPipeline`, `pipeline_config.py`, `resolve_default_extractor_reasoning`, `_StubProvider`, `main`, `normalize_provider_name`, `Extractor`, `ocr_engine_core/orientation.py`, `OpenrouterProvider`, `.__post_init__`, `toolbox.py`, `create_provider`, `CroppingError`, `.submit_full_pipeline`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Why does `OcrApiClient` connect `OcrApiClient` to `tools.py`, `server.py`, `Artifact`, `RunRepository`, `FakeSession`, `Extractor`, `McpTokenVerifier`, `OcrApiError`, `OcrToolbox`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 53 inferred relationships involving `PipelineConfig` (e.g. with `RunExecutor` and `ConfigurationError`) actually correct?**
  _`PipelineConfig` has 53 INFERRED edges - model-reasoned connections that need verification._
- **Are the 61 inferred relationships involving `OcrToolbox` (e.g. with `RunExecutor` and `FibaOcrPipeline`) actually correct?**
  _`OcrToolbox` has 61 INFERRED edges - model-reasoned connections that need verification._
- **Are the 9 inferred relationships involving `TokenUsage` (e.g. with `DocstrangeProvider` and `FallbackCallResult`) actually correct?**
  _`TokenUsage` has 9 INFERRED edges - model-reasoned connections that need verification._
- **Are the 17 inferred relationships involving `OcrApiClient` (e.g. with `McpTokenVerifier` and `ApiErrorContractTest`) actually correct?**
  _`OcrApiClient` has 17 INFERRED edges - model-reasoned connections that need verification._