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


class KinolarkVideoGenerateTool(Tool):
    """Generate AI videos via POST https://api.kinolark.com/v1/videos."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_base, api_key = resolve_client_config(self.runtime.credentials)

        prompt = str(tool_parameters.get("prompt") or "").strip()
        if not prompt:
            raise ValueError("Video prompt cannot be empty.")

        model = str(tool_parameters.get("model") or "video-flash-2.6-720p").strip()
        duration = int(tool_parameters.get("duration") or 6)
        aspect_ratio = str(tool_parameters.get("aspect_ratio") or "16:9").strip()
        first_frame_url = str(tool_parameters.get("first_frame_url") or "").strip()
        last_frame_url = str(tool_parameters.get("last_frame_url") or "").strip()

        raw_audio = tool_parameters.get("generate_audio")
        generate_audio = True if raw_audio is None else bool(raw_audio)

        raw_wait = tool_parameters.get("wait_for_completion")
        wait_for_completion = True if raw_wait is None else bool(raw_wait)

        timeout_seconds = int(tool_parameters.get("timeout_seconds") or 600)

        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            "generate_audio": generate_audio,
        }
        if first_frame_url:
            payload["first_frame_url"] = first_frame_url
        if last_frame_url:
            payload["last_frame_url"] = last_frame_url

        submit_resp = requests.post(
            f"{api_base}/v1/videos",
            headers=build_headers(api_key, json_body=True),
            json=payload,
            timeout=60,
        )
        if not submit_resp.ok:
            raise RuntimeError(
                f"Kinolark video task submission failed ({format_api_error(submit_resp)})"
            )

        submit_data = submit_resp.json()
        task_id = str(submit_data.get("task_id") or submit_data.get("id") or "").strip()
        if not task_id:
            raise RuntimeError(
                f"Kinolark /v1/videos response did not include task_id: {submit_data}"
            )

        poll_endpoint = f"{api_base}/v1/videos/{task_id}"

        if not wait_for_completion:
            async_result = {
                "status": str(submit_data.get("status") or "queued"),
                "task_id": task_id,
                "model": model,
                "duration": duration,
                "aspect_ratio": aspect_ratio,
                "poll_url": poll_endpoint,
            }
            yield self.create_json_message(async_result)
            yield self.create_text_message(
                f"Submitted Kinolark video task {task_id} (model={model}). "
                f"Poll status at {poll_endpoint}"
            )
            return

        video_url, poll_data = poll_video_task(
            api_base,
            api_key,
            task_id,
            timeout_seconds=timeout_seconds,
        )

        completed_result = {
            "status": "completed",
            "task_id": task_id,
            "model": model,
            "duration": duration,
            "aspect_ratio": aspect_ratio,
            "generate_audio": generate_audio,
            "video_url": video_url,
            "response": poll_data,
        }
        yield self.create_json_message(completed_result)
        yield self.create_text_message(
            f"Video generated successfully!\nvideo_url: {video_url}\ntask_id: {task_id}\nmodel: {model}"
        )
