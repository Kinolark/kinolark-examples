from __future__ import annotations

import base64
import re
import time
from collections.abc import Generator
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools._kinolark_client import (
    build_headers,
    format_api_error,
    resolve_client_config,
)


def _extract_image_result(data: dict[str, Any]) -> tuple[str | None, str | None]:
    """Extract (image_url, b64_json) from synchronous or polled /v1/images/generations payloads."""
    items = data.get("data")
    if isinstance(items, list) and items:
        first = items[0] if isinstance(items[0], dict) else {}
        if first.get("url"):
            return str(first["url"]).strip(), None
        if first.get("b64_json"):
            return None, str(first["b64_json"]).strip()

    if data.get("image_url"):
        return str(data["image_url"]).strip(), None

    status = str(data.get("status") or "").lower()
    if data.get("url") and status in ("", "completed", "succeeded"):
        return str(data["url"]).strip(), None

    content = data.get("content")
    if isinstance(content, dict) and content.get("image_url"):
        return str(content["image_url"]).strip(), None

    return None, None


class KinolarkImageGenerateTool(Tool):
    """Generate 1K–4K images via POST https://api.kinolark.com/v1/images/generations."""

    def _invoke(
        self, tool_parameters: dict[str, Any]
    ) -> Generator[ToolInvokeMessage, None, None]:
        api_base, api_key = resolve_client_config(self.runtime.credentials)

        prompt = str(tool_parameters.get("prompt") or "").strip()
        if not prompt:
            raise ValueError("Image prompt cannot be empty.")

        model = str(tool_parameters.get("model") or "image-nbpro-2K").strip()
        aspect_ratio = str(tool_parameters.get("aspect_ratio") or "1:1").strip()
        raw_refs = str(tool_parameters.get("reference_image_urls") or "").strip()
        timeout_seconds = int(tool_parameters.get("timeout_seconds") or 300)

        payload: dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
        }

        if raw_refs:
            ref_list = [u.strip() for u in re.split(r"[\n,]+", raw_refs) if u.strip()]
            if ref_list:
                payload["extra_images"] = ref_list

        gen_resp = requests.post(
            f"{api_base}/v1/images/generations",
            headers=build_headers(api_key, json_body=True),
            json=payload,
            timeout=120,
        )
        if not gen_resp.ok:
            raise RuntimeError(
                f"Kinolark image generation failed ({format_api_error(gen_resp)})"
            )

        resp_data = gen_resp.json()
        image_url, b64_payload = _extract_image_result(resp_data)

        if not image_url and not b64_payload:
            raw_poll_url = str(resp_data.get("poll_url") or "").strip()
            task_id = str(resp_data.get("task_id") or resp_data.get("id") or "").strip()

            if raw_poll_url:
                poll_url = (
                    f"{api_base}{raw_poll_url}"
                    if raw_poll_url.startswith("/")
                    else raw_poll_url
                )
            elif task_id:
                poll_url = f"{api_base}/v1/images/generations/{task_id}"
            else:
                raise RuntimeError(
                    f"Kinolark /v1/images/generations returned neither image URL nor poll_url: {resp_data}"
                )

            poll_headers = build_headers(api_key, json_body=False)
            deadline = time.monotonic() + max(30, min(timeout_seconds, 600))

            while True:
                if time.monotonic() > deadline:
                    raise TimeoutError(
                        f"Kinolark image generation timed out after {timeout_seconds}s ({poll_url})."
                    )
                time.sleep(3)
                poll_resp = requests.get(poll_url, headers=poll_headers, timeout=30)
                if not poll_resp.ok:
                    raise RuntimeError(
                        f"Kinolark image poll failed ({format_api_error(poll_resp)})"
                    )
                poll_data = poll_resp.json()
                status = str(poll_data.get("status") or "").lower()
                if status in ("failed", "cancelled", "canceled", "error"):
                    err_detail = poll_data.get("error") or poll_data.get("message") or poll_data
                    raise RuntimeError(f"Kinolark image generation {status}: {err_detail}")

                image_url, b64_payload = _extract_image_result(poll_data)
                if image_url or b64_payload:
                    resp_data = poll_data
                    break

        if image_url:
            yield self.create_image_message(image_url)
            yield self.create_json_message(
                {
                    "status": "completed",
                    "model": model,
                    "aspect_ratio": aspect_ratio,
                    "image_url": image_url,
                }
            )
            yield self.create_text_message(
                f"Image generated successfully!\nimage_url: {image_url}\nmodel: {model}"
            )
            return

        assert b64_payload is not None
        if "," in b64_payload and b64_payload.startswith("data:"):
            b64_payload = b64_payload.split(",", 1)[1]
        raw_bytes = base64.b64decode(b64_payload)
        yield self.create_blob_message(blob=raw_bytes, meta={"mime_type": "image/png"})
        yield self.create_json_message(
            {
                "status": "completed",
                "model": model,
                "aspect_ratio": aspect_ratio,
                "encoding": "base64_png",
            }
        )
        yield self.create_text_message(f"Image generated successfully (model={model}).")
