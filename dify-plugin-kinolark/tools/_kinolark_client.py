"""Shared HTTP and polling utilities for Kinolark Dify tools."""

from __future__ import annotations

import time
from typing import Any

import requests

DEFAULT_API_BASE = "https://api.kinolark.com"
USER_AGENT = "Dify-Plugin-Kinolark/0.1.0"


def resolve_client_config(credentials: dict[str, Any]) -> tuple[str, str]:
    """Extract and validate (api_base, api_key) from Dify runtime credentials."""
    api_key = str(credentials.get("api_key") or "").strip()
    if not api_key:
        raise ValueError(
            "Kinolark API key is missing. Configure your API key (kl_...) in Dify plugin settings."
        )
    api_base = str(credentials.get("api_base") or DEFAULT_API_BASE).strip().rstrip("/")
    return api_base, api_key


def build_headers(api_key: str, *, json_body: bool = True) -> dict[str, str]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    if json_body:
        headers["Content-Type"] = "application/json"
    return headers


def format_api_error(resp: requests.Response) -> str:
    try:
        payload = resp.json()
        if isinstance(payload, dict):
            err = payload.get("error") or payload.get("message") or payload
            if isinstance(err, dict):
                detail = err.get("message") or err.get("code") or str(err)
            else:
                detail = str(err)
            return f"HTTP {resp.status_code}: {detail}"
    except Exception:
        pass
    snippet = (resp.text or "").strip()[:400]
    return f"HTTP {resp.status_code}: {snippet or resp.reason}"


def poll_video_task(
    api_base: str,
    api_key: str,
    task_id: str,
    *,
    timeout_seconds: int = 600,
    poll_interval_seconds: int = 6,
) -> tuple[str, dict[str, Any]]:
    """Poll GET /v1/videos/{task_id} until completion and return (video_url, poll_data)."""
    poll_url = f"{api_base}/v1/videos/{task_id}"
    headers = build_headers(api_key, json_body=False)
    deadline = time.monotonic() + max(60, min(int(timeout_seconds), 880))

    while True:
        if time.monotonic() > deadline:
            raise TimeoutError(
                f"Kinolark video task {task_id} timed out after {timeout_seconds}s. "
                f"Query GET {poll_url} to retrieve final status."
            )

        poll_resp = requests.get(poll_url, headers=headers, timeout=30)
        if not poll_resp.ok:
            raise RuntimeError(
                f"Kinolark video poll failed for {task_id} ({format_api_error(poll_resp)})"
            )

        poll_data = poll_resp.json()
        status = str(poll_data.get("status") or "").lower()

        if status in ("completed", "succeeded"):
            video_url = str(
                poll_data.get("video_url")
                or (poll_data.get("content") or {}).get("video_url")
                or ""
            ).strip()
            if not video_url:
                raise RuntimeError(
                    f"Kinolark video task {task_id} completed without video_url: {poll_data}"
                )
            return video_url, poll_data

        if status in ("failed", "cancelled", "canceled", "error"):
            err_detail = poll_data.get("error") or poll_data.get("message") or poll_data
            raise RuntimeError(f"Kinolark video task {task_id} {status}: {err_detail}")

        wait_sec = max(3, int(poll_interval_seconds))
        suggested = poll_data.get("poll_after_seconds")
        if isinstance(suggested, (int, float)) and suggested > 0:
            wait_sec = max(wait_sec, min(int(suggested), 25))
        time.sleep(wait_sec)
