from __future__ import annotations

from collections.abc import Generator
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._kinolark_client import (
    build_headers,
    format_api_error,
    poll_video_task,
    resolve_client_config,
)

MASTER_MODEL = "video-kling-4.5-1080p"


class KinolarkKlingDraftUpgradeTool(Tool):
    """Upgrade a completed video-kling-4.5-480p draft task directly to video-kling-4.5-1080p master."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_base, api_key = resolve_client_config(self.runtime.credentials)

        draft_task_id = str(tool_parameters.get("draft_task_id") or "").strip()
        if not draft_task_id:
            raise ValueError(
                "draft_task_id is required (pass the task_id of a completed video-kling-4.5-480p task)."
            )

        raw_wait = tool_parameters.get("wait_for_completion")
        wait_for_completion = True if raw_wait is None else bool(raw_wait)
        timeout_seconds = int(tool_parameters.get("timeout_seconds") or 600)

        payload = {
            "model": MASTER_MODEL,
            "draft_task_id": draft_task_id,
        }

        submit_resp = requests.post(
            f"{api_base}/v1/videos",
            headers=build_headers(api_key, json_body=True),
            json=payload,
            timeout=60,
        )
        if not submit_resp.ok:
            raise RuntimeError(
                f"Kinolark Kling 4.5 1080p upgrade submission failed ({format_api_error(submit_resp)})"
            )

        submit_data = submit_resp.json()
        master_task_id = str(submit_data.get("task_id") or submit_data.get("id") or "").strip()
        if not master_task_id:
            raise RuntimeError(
                f"Kinolark /v1/videos upgrade response did not include task_id: {submit_data}"
            )

        poll_endpoint = f"{api_base}/v1/videos/{master_task_id}"

        if not wait_for_completion:
            async_result = {
                "status": str(submit_data.get("status") or "queued"),
                "task_id": master_task_id,
                "draft_task_id": draft_task_id,
                "model": MASTER_MODEL,
                "poll_url": poll_endpoint,
            }
            yield self.create_json_message(async_result)
            yield self.create_text_message(
                f"Submitted Kling 4.5 1080p upgrade task {master_task_id} "
                f"(from draft_task_id={draft_task_id}). Poll status at {poll_endpoint}"
            )
            return

        video_url, poll_data = poll_video_task(
            api_base,
            api_key,
            master_task_id,
            timeout_seconds=timeout_seconds,
        )

        completed_result = {
            "status": "completed",
            "task_id": master_task_id,
            "draft_task_id": draft_task_id,
            "model": MASTER_MODEL,
            "video_url": video_url,
            "response": poll_data,
        }
        yield self.create_json_message(completed_result)
        yield self.create_text_message(
            f"Kling 4.5 1080p Master upgrade completed!\n"
            f"video_url: {video_url}\n"
            f"task_id: {master_task_id}\n"
            f"draft_task_id: {draft_task_id}"
        )
