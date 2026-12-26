from __future__ import annotations

from typing import Any

from ocr_engine_mcp.client import OcrApiClient, OcrApiError


def handle_api_error(exc: OcrApiError) -> dict[str, Any]:
    return {
        "success": False,
        "error": exc.to_dict(),
        "next_actions": _error_next_actions(exc.to_dict()),
    }


_NEXT_ACTIONS_BY_CODE = {
    "API_CONNECTION_ERROR": "Check that the OCR API is running and that OCR_API_BASE_URL is correct, then retry.",
    "UNAUTHORIZED": "Check OCR_API_KEY.",
    "FORBIDDEN": "Check that the account behind OCR_API_KEY is active and allowed to do this.",
    "RUN_ALREADY_EXISTS": "Submit again with a different run_id, or omit run_id.",
    "RUN_NOT_COMPLETED": "Poll the run until its status is completed or failed.",
    "PROVIDER_AUTH": "Do not retry: the server's model provider key must be fixed first.",
}


def _error_next_actions(error: dict[str, Any], *, run_failed: bool = False) -> list[str]:
    """Suggest one next step that fits the error's code and retryability."""
    details = error.get("details")
    cause = details.get("cause") if isinstance(details, dict) else None
    if error.get("code") == "RUN_FAILED" and isinstance(cause, dict):
        return _error_next_actions(cause, run_failed=True)

    code = str(error.get("code") or "")
    if code in _NEXT_ACTIONS_BY_CODE:
        return [_NEXT_ACTIONS_BY_CODE[code]]
    if error.get("retryable"):
        if run_failed:
            return ["Temporary failure: wait, then submit the image again as a new run."]
        return ["Temporary failure: wait, then retry the same request."]
    if code.startswith("CONFIG_"):
        return ["Do not retry unchanged: fix the option or server setting named in the error."]
    if code.startswith(("INPUT_", "CROP_")):
        return ["Do not retry the same image: submit a complete, readable photo of the scoresheet."]
    if run_failed:
        return ["Read the error, then inspect the run trace before submitting again."]
    return ["Do not retry unchanged: read the error message and correct the request."]


def _failed_run_response(run_id: str, run: dict[str, Any]) -> dict[str, Any]:
    raw_error = run.get("error")
    error = raw_error if isinstance(raw_error, dict) else {"code": "RUN_FAILED", "message": "Run failed"}
    return {
        "success": False,
        "run_id": run_id,
        "status": "failed",
        "error": error,
        "run": run,
        "resources": _resources(run_id),
        "next_actions": _error_next_actions(error, run_failed=True),
    }


def process_submit_response(response: dict[str, Any]) -> dict[str, Any]:
    run_id = str(response.get("run_id") or "")
    status = response.get("status")
    return {
        "success": bool(response.get("success", True)),
        "run_id": run_id or None,
        "status": status,
        "summary": {
            "status": status,
            "links": response.get("links") if isinstance(response.get("links"), dict) else {},
        },
        "resources": _resources(run_id),
        "next_actions": _async_next_actions(run_id),
        "raw": response,
    }


def submit_scoresheet_from_path(
    client: OcrApiClient,
    image_path: str,
    *,
    run_id: str | None = None,
    runs_dir: str | None = None,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        return process_submit_response(
            client.submit_scoresheet_from_path(
                image_path,
                run_id=run_id,
                runs_dir=runs_dir,
                options=options,
            )
        )
    except OcrApiError as exc:
        return handle_api_error(exc)


def submit_scoresheet_base64(
    client: OcrApiClient,
    image_base64: str,
    *,
    filename: str = "scoresheet.jpg",
    run_id: str | None = None,
    runs_dir: str | None = None,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    try:
        return process_submit_response(
            client.submit_scoresheet_base64(
                image_base64,
                filename=filename,
                run_id=run_id,
                runs_dir=runs_dir,
                options=options,
            )
        )
    except OcrApiError as exc:
        return handle_api_error(exc)


def poll_run(client: OcrApiClient, run_id: str, *, runs_dir: str | None = None) -> dict[str, Any]:
    try:
        run = client.poll_run(run_id, runs_dir=runs_dir)
        return _run_status_response(run_id, run)
    except OcrApiError as exc:
        return handle_api_error(exc)


def wait_for_run(
    client: OcrApiClient,
    run_id: str,
    *,
    timeout_seconds: float = 300,
    poll_interval_seconds: float = 2,
    runs_dir: str | None = None,
) -> dict[str, Any]:
    try:
        run = client.wait_for_run(
            run_id,
            timeout_seconds=timeout_seconds,
            poll_interval_seconds=poll_interval_seconds,
            runs_dir=runs_dir,
        )
        return _run_status_response(run_id, run)
    except OcrApiError as exc:
        if exc.code == "RUN_TIMEOUT":
            last_run = exc.details.get("run") if isinstance(exc.details, dict) else None
            return {
                "success": False,
                "run_id": run_id,
                "status": last_run.get("status") if isinstance(last_run, dict) else "unknown",
                "error": {
                    "code": "RUN_TIMEOUT",
                    "message": exc.message,
                    "retryable": exc.retryable,
                },
                "run": last_run,
                "resources": _resources(run_id),
                "next_actions": ["Poll the run again later.", "Increase timeout_seconds if this run is expected to be slow."],
            }
        if isinstance(exc.details, dict) and exc.details.get("terminal_status") == "failed":
            return _failed_run_response(run_id, exc.details["run"])
        return handle_api_error(exc)


def inspect_run(client: OcrApiClient, run_id: str, *, runs_dir: str | None = None) -> dict[str, Any]:
    try:
        run = client.get_run(run_id, runs_dir=runs_dir)
        return {
            "success": True,
            "run_id": run_id,
            "run": run,
            "resources": _resources(run_id),
            "next_actions": ["Read result or trace if the run needs review."],
        }
    except OcrApiError as exc:
        return handle_api_error(exc)


def _run_status_response(run_id: str, run: dict[str, Any]) -> dict[str, Any]:
    status = run.get("status")
    if status == "failed":
        return _failed_run_response(run_id, run)
    next_actions = ["Poll again until completed.", "Read result when completed."]
    if status == "completed":
        next_actions = ["Read result.json.", "Read trace.json if review is needed."]
    return {
        "success": True,
        "run_id": run_id,
        "status": status,
        "run": run,
        "resources": _resources(run_id),
        "next_actions": next_actions,
    }


def _resources(run_id: str) -> dict[str, str]:
    if not run_id:
        return {}
    return {
        "run": f"run://{run_id}",
        "result": f"result://{run_id}",
        "trace": f"trace://{run_id}",
    }


def _async_next_actions(run_id: str) -> list[str]:
    if not run_id:
        return []
    return [
        "Poll run status with poll_run.",
        "Use wait_for_run if you want the MCP tool to wait until completion.",
        "Read result.json after the run is completed.",
    ]
