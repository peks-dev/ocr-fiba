"""Executable versions of the AGENTS.md non-negotiable rules.

Each test names the rule it enforces. When one fails, fix the code (or the owning doc),
never the test, unless the rule itself changed in AGENTS.md in the same change.
"""

from __future__ import annotations

import ast
import re
import subprocess
import tomllib
import unittest
from collections.abc import Iterator
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
PACKAGES = REPO_ROOT / "packages"
DOCS = REPO_ROOT / "docs"
CORE_SRC = PACKAGES / "core-engine/src/ocr_engine_core"
API_SRC = PACKAGES / "api/src/ocr_engine_api"
CLI_SRC = PACKAGES / "cli/src/ocr_engine_cli"
MCP_SRC = PACKAGES / "mcp/src/ocr_engine_mcp"
WEB_SRC = PACKAGES / "web/src"

PYTHON_PACKAGE_SOURCES = {
    "core-engine": CORE_SRC,
    "api": API_SRC,
    "cli": CLI_SRC,
    "mcp": MCP_SRC,
}

# Rule 1: package -> forbidden top-level import prefixes.
FORBIDDEN_IMPORTS: dict[str, tuple[str, ...]] = {
    "core-engine": (
        "ocr_engine_api",
        "ocr_engine_cli",
        "ocr_engine_mcp",
        "fastapi",
        "starlette",
        "supabase",
        "pydantic",
    ),
    "mcp": ("ocr_engine_core", "ocr_engine_api", "ocr_engine_cli"),
    "api": ("ocr_engine_cli", "ocr_engine_mcp"),
}

# Migrations written before rule 3 existed. They are superseded by
# 20261116033000_restrict_admin_role_to_app_metadata.sql and must never be edited.
LEGACY_ROLE_FROM_USER_METADATA = {"20260620090000_add_admin_invite_demo_access.sql"}


def _python_files(root: Path) -> Iterator[Path]:
    yield from sorted(path for path in root.rglob("*.py") if "__pycache__" not in path.parts)


def _parse(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _imported_modules(tree: ast.AST) -> Iterator[tuple[int, str]]:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield node.lineno, alias.name
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            yield node.lineno, node.module
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "import_module"
            and node.args
            and isinstance(node.args[0], ast.Constant)
            and isinstance(node.args[0].value, str)
        ):
            yield node.lineno, node.args[0].value


def _rel(path: Path) -> str:
    return path.relative_to(REPO_ROOT).as_posix()


def _call_names(node: ast.AST) -> set[str]:
    """Return dotted names of every call inside ``node`` (``foo``, ``mod.foo``)."""
    names: set[str] = set()
    for child in ast.walk(node):
        if not isinstance(child, ast.Call):
            continue
        func = child.func
        if isinstance(func, ast.Name):
            names.add(func.id)
        elif isinstance(func, ast.Attribute):
            names.add(func.attr)
            if isinstance(func.value, ast.Name):
                names.add(f"{func.value.id}.{func.attr}")
    return names


def _decorator_names(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    names = []
    for decorator in node.decorator_list:
        target = decorator.func if isinstance(decorator, ast.Call) else decorator
        names.append(ast.unparse(target))
    return names


def _docs_text() -> str:
    return "\n".join(path.read_text(encoding="utf-8") for path in sorted(DOCS.glob("*.md")))


class PackageBoundaryTests(unittest.TestCase):
    """AGENTS.md rule 1: hard dependency direction."""

    def test_forbidden_imports(self) -> None:
        violations = []
        for package, forbidden in FORBIDDEN_IMPORTS.items():
            for path in _python_files(PYTHON_PACKAGE_SOURCES[package]):
                for lineno, module in _imported_modules(_parse(path)):
                    top = module.split(".")[0]
                    if top in forbidden:
                        violations.append(f"{_rel(path)}:{lineno} imports {module} ({package} must not)")
        self.assertEqual(violations, [], "\n".join(violations))

    def test_package_dependencies_respect_direction(self) -> None:
        """Declared pyproject dependencies must follow the same direction as imports."""
        forbidden_deps = {
            "core-engine": {"ocr-engine-api", "ocr-engine-cli", "ocr-engine-mcp", "fastapi", "supabase", "pydantic"},
            "mcp": {"ocr-engine-core", "ocr-engine-api", "ocr-engine-cli"},
            "api": {"ocr-engine-cli", "ocr-engine-mcp"},
        }
        violations = []
        for package, forbidden in forbidden_deps.items():
            data = tomllib.loads((PACKAGES / package / "pyproject.toml").read_text(encoding="utf-8"))
            for requirement in data.get("project", {}).get("dependencies", []):
                name = re.split(r"[\s<>=!~;\[]", requirement, maxsplit=1)[0].lower()
                if name in forbidden:
                    violations.append(f"packages/{package}/pyproject.toml depends on {name}")
        self.assertEqual(violations, [], "\n".join(violations))


class SecretAndAuthTests(unittest.TestCase):
    """AGENTS.md rule 3: server-side enforcement and secret hygiene."""

    def test_server_only_env_vars_never_public(self) -> None:
        pattern = re.compile(r"NEXT_PUBLIC_(SUPABASE_SERVICE_KEY|AIRTABLE_TOKEN|AIRTABLE_\w+|OCR_ENGINE_API_KEY)")
        candidates = [*WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]
        candidates += [REPO_ROOT / ".env.example", PACKAGES / "web/.env.local.example"]
        violations = [
            _rel(path)
            for path in candidates
            if path.exists() and pattern.search(path.read_text(encoding="utf-8"))
        ]
        self.assertEqual(violations, [], f"Server-only secrets exposed with NEXT_PUBLIC_: {violations}")

    def test_role_never_read_from_user_metadata(self) -> None:
        pattern = re.compile(r"raw_user_meta_data\s*->>?\s*'role'")
        violations = []
        for path in sorted((REPO_ROOT / "supabase/migrations").glob("*.sql")):
            if path.name not in LEGACY_ROLE_FROM_USER_METADATA and pattern.search(path.read_text(encoding="utf-8")):
                violations.append(_rel(path))
        for path in [*_python_files(API_SRC), *WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]:
            text = path.read_text(encoding="utf-8")
            if "raw_user_meta_data" in text or "user_metadata.role" in text or "user_metadata?.role" in text:
                violations.append(_rel(path))
        self.assertEqual(violations, [], f"Role must come from raw_app_meta_data / public.accounts: {violations}")

    def test_admin_supabase_client_is_server_only(self) -> None:
        violations = []
        for path in [*WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]:
            text = path.read_text(encoding="utf-8")
            if re.search(r"""from\s+["'][^"']*supabase/admin["']""", text) and re.search(
                r"""^\s*["']use client["']""", text, re.MULTILINE
            ):
                violations.append(_rel(path))
        self.assertEqual(violations, [], f"Client components import the service-role client: {violations}")


class ErrorBoundaryTests(unittest.TestCase):
    """AGENTS.md rule 4: API & MCP error/sanitization boundaries."""

    def test_api_never_builds_raw_http_exception(self) -> None:
        violations = []
        for path in _python_files(API_SRC):
            if path.name == "errors.py":
                continue  # error_response / engine_error_response live here.
            for node in ast.walk(_parse(path)):
                if isinstance(node, ast.Call) and ast.unparse(node.func).split(".")[-1] == "HTTPException":
                    violations.append(f"{_rel(path)}:{node.lineno}")
        self.assertEqual(violations, [], "Use error_response/engine_error_response instead: " + ", ".join(violations))

    def test_run_routes_are_sanitized(self) -> None:
        tree = _parse(API_SRC / "routes/runs.py")
        functions = {node.name: node for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        sanitizing = {name for name, node in functions.items() if "sanitize_for_public_response" in _call_names(node)}
        violations = []
        for name, node in functions.items():
            if not any(d.startswith("router.") for d in _decorator_names(node)):
                continue
            if not (_call_names(node) & (sanitizing | {"sanitize_for_public_response"})):
                violations.append(name)
        self.assertEqual(violations, [], f"/v1/runs routes must pass through sanitize_for_public_response: {violations}")

    def test_api_key_deletion_invalidates_cache(self) -> None:
        violations = []
        for module in ("me.py", "admin.py"):
            tree = _parse(API_SRC / "routes" / module)
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                for decorator in node.decorator_list:
                    if (
                        isinstance(decorator, ast.Call)
                        and ast.unparse(decorator.func) == "router.delete"
                        and "api-keys" in ast.unparse(decorator.args[0])
                        and "invalidate_api_key_cache" not in _call_names(node)
                    ):
                        violations.append(f"routes/{module}:{node.name}")
        self.assertEqual(violations, [], f"Key deletion must call invalidate_api_key_cache: {violations}")

    def test_mcp_surface_wraps_api_errors(self) -> None:
        tools_tree = _parse(MCP_SRC / "tools.py")
        safe_tools = set()
        for node in tools_tree.body:
            if isinstance(node, ast.FunctionDef):
                for handler in (n for n in ast.walk(node) if isinstance(n, ast.ExceptHandler)):
                    if handler.type is not None and "OcrApiError" in ast.unparse(handler.type):
                        if "handle_api_error" in _call_names(handler):
                            safe_tools.add(node.name)
        violations = []
        for node in ast.walk(_parse(MCP_SRC / "server.py")):
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            decorators = _decorator_names(node)
            if not any(d in {"mcp.tool", "mcp.resource"} for d in decorators):
                continue
            calls = _call_names(node)
            delegated = {name.split(".", 1)[1] for name in calls if name.startswith("mcp_tools.")}
            if "_call_with_client" in calls or (delegated and delegated <= safe_tools):
                continue
            violations.append(node.name)
        self.assertEqual(violations, [], f"MCP tools/resources must map OcrApiError via handle_api_error: {violations}")


class CoreDisciplineTests(unittest.TestCase):
    """AGENTS.md rule 5: pure core and canonical run layout."""

    def test_providers_only_via_create_provider(self) -> None:
        provider_classes = set()
        for path in _python_files(CORE_SRC / "providers"):
            for node in _parse(path).body:
                if isinstance(node, ast.ClassDef) and node.name.endswith("Provider"):
                    provider_classes.add(node.name)
        violations = []
        for package_root in PYTHON_PACKAGE_SOURCES.values():
            for path in _python_files(package_root):
                if (CORE_SRC / "providers") in path.parents:
                    continue
                for node in ast.walk(_parse(path)):
                    if isinstance(node, ast.Call) and ast.unparse(node.func).split(".")[-1] in provider_classes:
                        violations.append(f"{_rel(path)}:{node.lineno}")
        self.assertEqual(violations, [], f"Instantiate providers only via create_provider: {violations}")

    def test_provider_registry_is_consistent(self) -> None:
        """ProviderType, create_provider and PROVIDER_API_KEY_ENV_NAMES must list the same providers."""
        init_tree = _parse(CORE_SRC / "providers/__init__.py")
        literal = next(
            node
            for node in init_tree.body
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "ProviderType" for t in node.targets)
        )
        provider_types = {c.value for c in ast.walk(literal.value) if isinstance(c, ast.Constant)}
        factory = next(n for n in init_tree.body if isinstance(n, ast.FunctionDef) and n.name == "create_provider")
        factory_types = {
            c.value
            for compare in ast.walk(factory)
            if isinstance(compare, ast.Compare) and ast.unparse(compare.left) == "normalized_provider"
            for c in compare.comparators
            if isinstance(c, ast.Constant)
        } - {"google"}

        from ocr_engine_core.utils.image_utils import PROVIDER_API_KEY_ENV_NAMES

        self.assertEqual(provider_types, factory_types, "ProviderType vs create_provider branches")
        self.assertEqual(provider_types, set(PROVIDER_API_KEY_ENV_NAMES), "ProviderType vs PROVIDER_API_KEY_ENV_NAMES")

    def test_provider_lists_stay_in_sync(self) -> None:
        """Every hard-coded provider list (Literal, frozenset, argparse choices) matches create_provider."""
        from ocr_engine_core.utils.image_utils import PROVIDER_API_KEY_ENV_NAMES

        canonical = set(PROVIDER_API_KEY_ENV_NAMES)
        violations = []
        for package_root in PYTHON_PACKAGE_SOURCES.values():
            for path in _python_files(package_root):
                for node in ast.walk(_parse(path)):
                    if not isinstance(node, (ast.Tuple, ast.List, ast.Set)):
                        continue
                    values = {e.value for e in node.elts if isinstance(e, ast.Constant) and isinstance(e.value, str)}
                    # A provider list is any literal collection naming at least three known providers.
                    if len(values & canonical) >= 3 and "cropper" not in values and values != canonical:
                        violations.append(f"{_rel(path)}:{node.lineno} has {sorted(values)}")
        self.assertEqual(violations, [], f"Provider lists out of sync with {sorted(canonical)}: {violations}")

    def test_pipeline_config_has_key_field_per_provider(self) -> None:
        from dataclasses import fields

        from ocr_engine_core.config.pipeline_config import PipelineConfig
        from ocr_engine_core.utils.image_utils import PROVIDER_API_KEY_ENV_NAMES

        names = {f.name for f in fields(PipelineConfig)}
        missing = sorted(p for p in PROVIDER_API_KEY_ENV_NAMES if f"{p}_api_key" not in names)
        self.assertEqual(missing, [], f"Add PipelineConfig.<provider>_api_key and its resolver for: {missing}")

    def test_no_runtime_artifacts_tracked_under_packages(self) -> None:
        tracked = _git_ls_files()
        runtime_dirs = {"runs", "outputs", "artifacts", "raw"}
        violations = [
            path
            for path in tracked
            if path.startswith("packages/") and runtime_dirs & set(Path(path).parts[:-1])
            and not path.startswith(("packages/web/src/", "packages/core-engine/src/"))
        ]
        self.assertEqual(violations, [], f"Runtime artifacts committed under packages/: {violations}")


class ApiCoreContractTests(unittest.TestCase):
    """CORE.md recipe: API run options are a typed view over PipelineConfig."""

    def test_pipeline_options_map_to_pipeline_config(self) -> None:
        from dataclasses import fields

        from ocr_engine_api.schemas import PipelineOptions
        from ocr_engine_core.config.pipeline_config import PipelineConfig

        unknown = sorted(set(PipelineOptions.model_fields) - {f.name for f in fields(PipelineConfig)})
        self.assertEqual(unknown, [], f"PipelineOptions fields with no PipelineConfig counterpart: {unknown}")


class WebDisciplineTests(unittest.TestCase):
    """AGENTS.md rule 6: Web App Router discipline."""

    def test_app_router_only(self) -> None:
        for pages_dir in (PACKAGES / "web/pages", WEB_SRC / "pages"):
            self.assertFalse(pages_dir.exists(), f"{_rel(pages_dir)} introduces Pages Router routes")

    def test_supabase_clients_only_from_lib_helpers(self) -> None:
        helpers = WEB_SRC / "lib/supabase"
        value_import = re.compile(r"""^import\s+(?!type\b)[^;]*from\s+["']@supabase/[^"']+["']""", re.MULTILINE)
        violations = []
        for path in [*WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]:
            if helpers in path.parents:
                continue
            if value_import.search(path.read_text(encoding="utf-8")):
                violations.append(_rel(path))
        self.assertEqual(violations, [], f"Import Supabase clients only via src/lib/supabase/*: {violations}")

    def test_api_keys_never_in_browser_storage(self) -> None:
        storage = re.compile(r"\b(localStorage|sessionStorage)\b")
        secret = re.compile(r"ocr_live_|api_?key|apiKey|access_token|accessToken", re.IGNORECASE)
        violations = []
        for path in [*WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]:
            text = path.read_text(encoding="utf-8")
            if storage.search(text) and secret.search(text):
                violations.append(_rel(path))
        self.assertEqual(violations, [], f"Files touching browser storage must not handle keys/tokens: {violations}")


def _git_ls_files() -> list[str]:
    try:
        output = subprocess.run(
            ["git", "ls-files"], cwd=REPO_ROOT, check=True, capture_output=True, text=True
        ).stdout
    except (OSError, subprocess.CalledProcessError):  # pragma: no cover - source tarball without .git
        raise unittest.SkipTest("git metadata unavailable") from None
    return output.splitlines()


class NeverCommitTests(unittest.TestCase):
    """AGENTS.md rule 8: never commit runtime state or secrets."""

    FORBIDDEN_DIRS = {
        "runs",
        "outputs",
        ".server",
        ".venv",
        ".graphify-venv",
        "node_modules",
        ".next",
        ".codex",
        ".devin",
        ".agents",
        "__pycache__",
        ".pytest_cache",
    }
    FORBIDDEN_FILES = {".server-token", ".cloud-token", ".cloud-image", "engram.db", "settings.local.json"}

    def test_tracked_files_are_clean(self) -> None:
        violations = []
        for path in _git_ls_files():
            parts = Path(path).parts
            name = parts[-1]
            if self.FORBIDDEN_DIRS & set(parts[:-1]) or name in self.FORBIDDEN_FILES:
                violations.append(path)
            elif name.startswith(".env") and not name.endswith(".example"):
                violations.append(path)
            elif parts[0] == "dataset" and len(parts) > 1 and parts[1].startswith("results"):
                violations.append(path)
            elif parts[0] == ".engram" and path != ".engram/config.json":
                violations.append(path)
        self.assertEqual(violations, [], f"Tracked files that must never be committed: {violations}")


class PythonConventionTests(unittest.TestCase):
    """CONTRIBUTING.md section 3: Python conventions."""

    def test_modules_with_definitions_use_future_annotations(self) -> None:
        violations = []
        for package_root in PYTHON_PACKAGE_SOURCES.values():
            for path in _python_files(package_root):
                tree = _parse(path)
                defines = any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for n in tree.body)
                has_future = any(
                    isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
                    for n in tree.body
                )
                if defines and not has_future:
                    violations.append(_rel(path))
        self.assertEqual(violations, [], f"Add `from __future__ import annotations`: {violations}")

    def test_core_contracts_have_no_pydantic(self) -> None:
        for path in _python_files(CORE_SRC):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("BaseModel)", text, f"{_rel(path)}: core contracts are dataclasses, not Pydantic")


class DocumentationSyncTests(unittest.TestCase):
    """AGENTS.md rule 2 / pre-completion gate step 1: every public surface is documented."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.docs = _docs_text()

    def _missing(self, names: set[str], text: str | None = None) -> list[str]:
        haystack = self.docs if text is None else text
        return sorted(name for name in names if name not in haystack)

    def test_env_vars_are_documented(self) -> None:
        py_env = re.compile(r"""(?:getenv|environ\.get|environ\[|_env\w*)\(\s*["']([A-Z][A-Z0-9_]+)["']""")
        web_env = re.compile(r"process\.env\.([A-Z][A-Z0-9_]+)")
        names: set[str] = set()
        for package_root in PYTHON_PACKAGE_SOURCES.values():
            for path in _python_files(package_root):
                names |= set(py_env.findall(path.read_text(encoding="utf-8")))
        for path in [*WEB_SRC.rglob("*.ts"), *WEB_SRC.rglob("*.tsx")]:
            names |= set(web_env.findall(path.read_text(encoding="utf-8")))
        names -= {"NODE_ENV"}
        missing = self._missing(names)
        self.assertEqual(missing, [], f"Env vars read in code but absent from docs/*.md: {missing}")

    def test_api_routes_are_documented(self) -> None:
        api_doc = (DOCS / "API.md").read_text(encoding="utf-8")
        routes = set()
        for path in sorted((API_SRC / "routes").glob("*.py")):
            tree = _parse(path)
            prefix = ""
            for node in tree.body:
                if isinstance(node, ast.Assign) and isinstance(node.value, ast.Call):
                    for keyword in node.value.keywords:
                        if keyword.arg == "prefix" and isinstance(keyword.value, ast.Constant):
                            prefix = keyword.value.value
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for decorator in node.decorator_list:
                        if isinstance(decorator, ast.Call) and ast.unparse(decorator.func).startswith("router."):
                            method = ast.unparse(decorator.func).split(".")[1].upper()
                            routes.add(f"{method} {prefix}{decorator.args[0].value}")
        missing = self._missing(routes, api_doc)
        self.assertEqual(missing, [], f"Routes missing from docs/API.md: {missing}")

    def test_cli_scripts_are_documented(self) -> None:
        cli_doc = (DOCS / "CLI.md").read_text(encoding="utf-8")
        data = tomllib.loads((PACKAGES / "cli/pyproject.toml").read_text(encoding="utf-8"))
        missing = self._missing(set(data["project"]["scripts"]), cli_doc)
        self.assertEqual(missing, [], f"Console scripts missing from docs/CLI.md: {missing}")

    def test_mcp_surface_is_documented(self) -> None:
        mcp_doc = (DOCS / "MCP.md").read_text(encoding="utf-8")
        names = set()
        tool_count = 0
        for node in ast.walk(_parse(MCP_SRC / "server.py")):
            if isinstance(node, ast.FunctionDef):
                decorators = _decorator_names(node)
                if "mcp.tool" in decorators or "mcp.prompt" in decorators:
                    names.add(node.name)
                tool_count += "mcp.tool" in decorators
        missing = self._missing(names, mcp_doc)
        self.assertEqual(missing, [], f"MCP tools/prompts missing from docs/MCP.md: {missing}")
        self.assertIn(f"Tools ({tool_count})", mcp_doc, "Update the MCP tool count in docs/MCP.md")

    def test_validation_plugins_are_documented(self) -> None:
        from ocr_engine_core.validation import (
            plugins,  # noqa: F401  (registers built-ins)
            registry,
        )

        names = set(registry.get_names())
        plugins_doc = (DOCS / "PLUGINS.md").read_text(encoding="utf-8")
        self.assertEqual(self._missing(names, plugins_doc), [], "Plugins missing from docs/PLUGINS.md")
        self.assertIn(f"Registered Plugins ({len(names)})", plugins_doc, "Update the plugin count in docs/PLUGINS.md")
        guide = (DOCS / "CODEBASE-GUIDE.md").read_text(encoding="utf-8")
        self.assertIn(f"({len(names)}", guide, "Update the plugin count in docs/CODEBASE-GUIDE.md")

    def test_web_referee_plugin_list_matches_registry(self) -> None:
        from ocr_engine_core.validation import (
            plugins,  # noqa: F401  (registers built-ins)
            registry,
        )

        web_list = (WEB_SRC / "components/referee-demo/plugins.ts").read_text(encoding="utf-8")
        web_ids = set(re.findall(r'id:\s*"([a-z0-9_]+)"', web_list))
        self.assertEqual(web_ids, set(registry.get_names()), "Sync REFEREE_PLUGINS in packages/web with the registry")

    def test_correction_rules_are_documented(self) -> None:
        from ocr_engine_core.correction.rules import default_rules

        rules = default_rules()
        core_doc = (DOCS / "CORE.md").read_text(encoding="utf-8")
        self.assertEqual(self._missing({r.name for r in rules}, core_doc), [], "Rules missing from docs/CORE.md")
        self.assertIn(f"runs {len(rules)} ordered", core_doc, "Update the rule count in docs/CORE.md")

    def test_providers_are_documented(self) -> None:
        from ocr_engine_core.utils.image_utils import PROVIDER_API_KEY_ENV_NAMES

        core_doc = (DOCS / "CORE.md").read_text(encoding="utf-8")
        missing = self._missing({f"`{name}`" for name in PROVIDER_API_KEY_ENV_NAMES}, core_doc)
        self.assertEqual(missing, [], f"Providers missing from docs/CORE.md: {missing}")

    def test_latest_migration_is_documented(self) -> None:
        migrations = sorted(p.name for p in (REPO_ROOT / "supabase/migrations").glob("*.sql"))
        supabase_doc = (DOCS / "SUPABASE.md").read_text(encoding="utf-8")
        self.assertIn(migrations[-1], supabase_doc, "Mention the newest migration in docs/SUPABASE.md")


if __name__ == "__main__":
    unittest.main()
