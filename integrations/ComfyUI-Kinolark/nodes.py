"""
ComfyUI-Kinolark — Official ComfyUI Custom Nodes for Kinolark API
https://kinolark.com | https://kinolark.com/docs.html

Supports 46 production AI Video & Image endpoints under one unified API key:
- Video (28 endpoints): Seedance 2.6 / 2.5 / 2.0, Kling 4.5 (with 480p -> 1080p
  draft_task_id upgrade), HappyWan & HappyWan Prime.
- Image (18 endpoints): Nano Banana Pro / 3.0 / 2.1, GPT Image 2.6 / 2.5,
  Seedream 5.5.
"""

from __future__ import annotations

import base64
import io
import os
import re
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import requests
import torch
from PIL import Image, ImageOps

API_BASE_URL = os.environ.get("KINOLARK_API_BASE", "https://api.kinolark.com").rstrip("/")
USER_AGENT = "ComfyUI-Kinolark/1.1.0"

VIDEO_MODELS: List[str] = [
    "video-pro-2.6-720p",
    "video-pro-2.6-1080p",
    "video-pro-2.6-4k",
    "video-flash-2.6-480p",
    "video-flash-2.6-720p",
    "video-flash-2.6-1080p",
    "video-kling-4.5-480p",
    "video-kling-4.5-1080p",
    "video-pro-2.5-720p",
    "video-pro-2.5-1080p",
    "video-pro-2.5-480p",
    "video-pro-2.5-4k",
    "video-flash-2.5-720p",
    "video-flash-2.5-480p",
    "video-pro-720p",
    "video-pro-1080p",
    "video-pro-4k",
    "video-pro-480p",
    "video-fast-720p",
    "video-fast-480p",
    "video-mini-480p",
    "video-mini-720p",
    "video-happywan-720p",
    "video-happywan-1080p",
    "video-happywan-480p",
    "video-happywan-prime-720p",
    "video-happywan-prime-1080p",
    "video-happywan-prime-480p",
]

IMAGE_MODELS: List[str] = [
    "image-seedream55-1.5K",
    "image-seedream55-2K",
    "image-seedream55-3K",
    "image-nbpro-1K",
    "image-nbpro-2K",
    "image-nbpro-4K",
    "image-nb3-1K",
    "image-nb3-2K",
    "image-nb3-4K",
    "image-nb21-1K",
    "image-nb21-2K",
    "image-nb21-4K",
    "image-2.6-1K",
    "image-2.6-2K",
    "image-2.6-4K",
    "image-2.5-1K",
    "image-2.5-2K",
    "image-2.5-4K",
]

VIDEO_ASPECT_RATIOS: List[str] = ["16:9", "9:16", "1:1", "4:3", "3:4", "21:9"]
IMAGE_ASPECT_RATIOS: List[str] = ["1:1", "16:9", "9:16", "4:3", "3:4", "3:2", "2:3", "21:9"]


def _check_comfy_interrupt() -> None:
    """Allow users to cancel an in-flight polling loop from the ComfyUI UI."""
    try:
        import comfy.model_management as model_management  # type: ignore

        model_management.throw_exception_if_processing_interrupted()
    except ImportError:
        return


def _resolve_api_key(api_key: str) -> str:
    key = (api_key or "").strip() or os.environ.get("KINOLARK_API_KEY", "").strip()
    if not key:
        raise ValueError(
            "Kinolark API key is required. Paste your key (kl_...) into the node's "
            "'api_key' field or export KINOLARK_API_KEY in your environment. "
            "Sign in with Google at https://kinolark.com for 1 free 12s Seedance 2.6 Flash (480p) clip."
        )
    return key


def _build_headers(api_key: str, json_body: bool = True) -> Dict[str, str]:
    headers = {
        "Authorization": f"Bearer {api_key}",
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    if json_body:
        headers["Content-Type"] = "application/json"
    return headers


def _format_api_error(resp: requests.Response) -> str:
    try:
        payload = resp.json()
        if isinstance(payload, dict):
            err = payload.get("error") or payload.get("message") or payload
            if isinstance(err, dict):
                msg = err.get("message") or err.get("code") or str(err)
            else:
                msg = str(err)
            return f"HTTP {resp.status_code}: {msg}"
    except Exception:
        pass
    snippet = (resp.text or "").strip()[:400]
    return f"HTTP {resp.status_code}: {snippet or resp.reason}"


def _single_frame_to_png_data_uri(frame_tensor: torch.Tensor) -> str:
    """Convert a single [H, W, C] float32 (0..1) ComfyUI frame tensor to a PNG data URI."""
    arr = frame_tensor.detach().cpu().numpy()
    arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
    if arr.ndim == 2:
        pil_img = Image.fromarray(arr, mode="L").convert("RGB")
    elif arr.shape[-1] == 4:
        pil_img = Image.fromarray(arr, mode="RGBA")
    elif arr.shape[-1] == 1:
        pil_img = Image.fromarray(arr[:, :, 0], mode="L").convert("RGB")
    else:
        pil_img = Image.fromarray(arr[:, :, :3], mode="RGB")

    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _tensor_to_first_png_data_uri(image_tensor: torch.Tensor) -> str:
    """Convert a ComfyUI IMAGE tensor [B, H, W, C] (takes frame 0) into a PNG data URI."""
    if image_tensor.ndim == 4:
        return _single_frame_to_png_data_uri(image_tensor[0])
    if image_tensor.ndim == 3:
        return _single_frame_to_png_data_uri(image_tensor)
    raise ValueError(f"Unsupported ComfyUI IMAGE tensor shape: {tuple(image_tensor.shape)}")


def _tensor_batch_to_png_data_uris(image_tensor: torch.Tensor) -> List[str]:
    """Convert all frames in a ComfyUI IMAGE batch [B, H, W, C] into PNG data URIs."""
    if image_tensor.ndim == 3:
        return [_single_frame_to_png_data_uri(image_tensor)]
    if image_tensor.ndim == 4:
        return [_single_frame_to_png_data_uri(image_tensor[i]) for i in range(image_tensor.shape[0])]
    raise ValueError(f"Unsupported ComfyUI IMAGE tensor shape: {tuple(image_tensor.shape)}")


def _bytes_to_comfy_image_tensor(raw_bytes: bytes) -> torch.Tensor:
    """Decode raw image bytes into a standard ComfyUI [1, H, W, 3] float32 (0..1) tensor."""
    pil_img = Image.open(io.BytesIO(raw_bytes))
    pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
    arr = np.asarray(pil_img, dtype=np.float32) / 255.0
    return torch.from_numpy(arr).unsqueeze(0)


def _get_kinolark_output_dir() -> str:
    """Return <ComfyUI output>/kinolark/ directory, creating it if needed."""
    try:
        import folder_paths  # type: ignore

        base_output = folder_paths.get_output_directory()
    except Exception:
        base_output = os.path.join(os.getcwd(), "output")

    out_dir = os.path.join(base_output, "kinolark")
    os.makedirs(out_dir, exist_ok=True)
    return out_dir


class KinolarkVideoNode:
    """
    Generate AI videos via Kinolark (/v1/videos) using Seedance 2.6 / 2.5 / 2.0,
    Kling 4.5 (including 480p-to-1080p draft_task_id upgrades), and HappyWan.
    """

    CATEGORY = "Kinolark"
    FUNCTION = "generate_video"
    RETURN_TYPES = ("STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_url", "local_mp4_path", "task_id")
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": (
                            "Cinematic tracking shot of rain over neon-lit city streets at dusk, "
                            "shallow depth of field, natural rain and street ambience"
                        ),
                    },
                ),
                "model": (VIDEO_MODELS, {"default": "video-pro-2.6-720p"}),
                "duration": ("INT", {"default": 6, "min": 4, "max": 45, "step": 1}),
                "aspect_ratio": (VIDEO_ASPECT_RATIOS, {"default": "16:9"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
                "download_to_output": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "first_frame": ("IMAGE",),
                "last_frame": ("IMAGE",),
                "draft_task_id": ("STRING", {"default": "", "multiline": False}),
                "model_override": ("STRING", {"default": "", "multiline": False}),
                "poll_interval_sec": ("INT", {"default": 8, "min": 3, "max": 60, "step": 1}),
                "timeout_sec": ("INT", {"default": 900, "min": 60, "max": 3600, "step": 30}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs: Any) -> float:
        return float("nan")

    def generate_video(
        self,
        prompt: str,
        model: str,
        duration: int,
        aspect_ratio: str,
        generate_audio: bool,
        download_to_output: bool,
        api_key: str = "",
        first_frame: Optional[torch.Tensor] = None,
        last_frame: Optional[torch.Tensor] = None,
        draft_task_id: str = "",
        model_override: str = "",
        poll_interval_sec: int = 8,
        timeout_sec: int = 900,
    ) -> Tuple[str, str, str]:
        resolved_key = _resolve_api_key(api_key)
        headers = _build_headers(resolved_key, json_body=True)
        target_model = (model_override or "").strip() or model
        clean_draft_id = (draft_task_id or "").strip()

        if clean_draft_id:
            # Kling 4.5 480p -> 1080p master upgrade via draft_task_id
            payload: Dict[str, Any] = {
                "model": target_model,
                "draft_task_id": clean_draft_id,
            }
        else:
            if not (prompt or "").strip():
                raise ValueError("Prompt cannot be empty unless draft_task_id is provided.")
            payload = {
                "model": target_model,
                "prompt": prompt.strip(),
                "duration": int(duration),
                "aspect_ratio": aspect_ratio,
                "generate_audio": bool(generate_audio),
            }
            if first_frame is not None:
                payload["first_frame_url"] = _tensor_to_first_png_data_uri(first_frame)
            if last_frame is not None:
                payload["last_frame_url"] = _tensor_to_first_png_data_uri(last_frame)

        submit_url = f"{API_BASE_URL}/v1/videos"
        resp = requests.post(submit_url, headers=headers, json=payload, timeout=60)
        if not resp.ok:
            raise RuntimeError(f"Kinolark video task submission failed ({_format_api_error(resp)})")

        submit_data = resp.json()
        task_id = str(submit_data.get("task_id") or submit_data.get("id") or "").strip()
        if not task_id:
            raise RuntimeError(f"Kinolark /v1/videos response did not include task_id: {submit_data}")

        print(f"[ComfyUI-Kinolark] Submitted video task {task_id} (model={target_model})")

        poll_url = f"{API_BASE_URL}/v1/videos/{task_id}"
        poll_headers = _build_headers(resolved_key, json_body=False)
        deadline = time.monotonic() + max(60, int(timeout_sec))
        video_url = ""

        while True:
            _check_comfy_interrupt()
            if time.monotonic() > deadline:
                raise TimeoutError(
                    f"Kinolark video task {task_id} timed out after {timeout_sec}s. "
                    f"Check status via GET {poll_url}."
                )

            poll_resp = requests.get(poll_url, headers=poll_headers, timeout=30)
            if not poll_resp.ok:
                raise RuntimeError(
                    f"Kinolark status poll failed for {task_id} ({_format_api_error(poll_resp)})"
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
                        f"Kinolark task {task_id} completed but returned no video_url: {poll_data}"
                    )
                break

            if status in ("failed", "cancelled", "canceled", "error"):
                err_detail = poll_data.get("error") or poll_data.get("message") or poll_data
                raise RuntimeError(f"Kinolark video task {task_id} {status}: {err_detail}")

            wait_seconds = max(3, int(poll_interval_sec))
            suggested = poll_data.get("poll_after_seconds")
            if isinstance(suggested, (int, float)) and suggested > 0:
                wait_seconds = max(wait_seconds, min(int(suggested), 30))

            for _ in range(wait_seconds):
                _check_comfy_interrupt()
                time.sleep(1)

        local_mp4_path = ""
        if download_to_output and video_url:
            out_dir = _get_kinolark_output_dir()
            safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", task_id)[:48]
            filename = f"kinolark_{safe_id}_{int(time.time())}.mp4"
            local_mp4_path = os.path.join(out_dir, filename)

            with requests.get(
                video_url,
                headers={"User-Agent": USER_AGENT},
                stream=True,
                timeout=180,
            ) as dl_resp:
                dl_resp.raise_for_status()
                with open(local_mp4_path, "wb") as f:
                    for chunk in dl_resp.iter_content(chunk_size=1024 * 256):
                        if chunk:
                            f.write(chunk)

            print(f"[ComfyUI-Kinolark] Saved MP4 to {local_mp4_path}")

        return (video_url, local_mp4_path, task_id)


class KinolarkImageNode:
    """
    Generate high-resolution images via Kinolark (/v1/images/generations) using
    Nano Banana Pro / 3.0 / 2.1, GPT Image 2.6 / 2.5, and Seedream 5.5.
    Outputs a native ComfyUI IMAGE tensor [1, H, W, 3] float32 (0..1) + image_url.
    """

    CATEGORY = "Kinolark"
    FUNCTION = "generate_image"
    RETURN_TYPES = ("IMAGE", "STRING")
    RETURN_NAMES = ("image", "image_url")

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": (
                    "STRING",
                    {
                        "multiline": True,
                        "default": (
                            "Minimalist studio product shot of a brushed titanium espresso machine "
                            "on warm limestone, soft directional key light"
                        ),
                    },
                ),
                "model": (IMAGE_MODELS, {"default": "image-nbpro-2K"}),
                "aspect_ratio": (IMAGE_ASPECT_RATIOS, {"default": "1:1"}),
            },
            "optional": {
                "api_key": ("STRING", {"default": "", "multiline": False}),
                "reference_image": ("IMAGE",),
                "model_override": ("STRING", {"default": "", "multiline": False}),
                "poll_interval_sec": ("INT", {"default": 4, "min": 2, "max": 30, "step": 1}),
                "timeout_sec": ("INT", {"default": 300, "min": 30, "max": 1200, "step": 15}),
            },
        }

    @classmethod
    def IS_CHANGED(cls, **kwargs: Any) -> float:
        return float("nan")

    @staticmethod
    def _extract_image_result(data: Dict[str, Any]) -> Tuple[Optional[str], Optional[str]]:
        """Return (image_url, b64_json) if present in a synchronous or polled response."""
        items = data.get("data")
        if isinstance(items, list) and items:
            first = items[0] if isinstance(items[0], dict) else {}
            if first.get("url"):
                return (str(first["url"]).strip(), None)
            if first.get("b64_json"):
                return (None, str(first["b64_json"]).strip())

        if data.get("image_url"):
            return (str(data["image_url"]).strip(), None)
        if data.get("url") and str(data.get("status", "")).lower() in ("", "completed", "succeeded"):
            return (str(data["url"]).strip(), None)

        content = data.get("content")
        if isinstance(content, dict) and content.get("image_url"):
            return (str(content["image_url"]).strip(), None)

        return (None, None)

    def generate_image(
        self,
        prompt: str,
        model: str,
        aspect_ratio: str,
        api_key: str = "",
        reference_image: Optional[torch.Tensor] = None,
        model_override: str = "",
        poll_interval_sec: int = 4,
        timeout_sec: int = 300,
    ) -> Tuple[torch.Tensor, str]:
        if not (prompt or "").strip():
            raise ValueError("Prompt cannot be empty.")

        resolved_key = _resolve_api_key(api_key)
        headers = _build_headers(resolved_key, json_body=True)
        target_model = (model_override or "").strip() or model

        payload: Dict[str, Any] = {
            "model": target_model,
            "prompt": prompt.strip(),
            "aspect_ratio": aspect_ratio,
        }
        if reference_image is not None:
            payload["extra_images"] = _tensor_batch_to_png_data_uris(reference_image)

        gen_url = f"{API_BASE_URL}/v1/images/generations"
        resp = requests.post(gen_url, headers=headers, json=payload, timeout=120)
        if not resp.ok:
            raise RuntimeError(f"Kinolark image generation failed ({_format_api_error(resp)})")

        resp_data = resp.json()
        image_url, b64_payload = self._extract_image_result(resp_data)

        if not image_url and not b64_payload:
            raw_poll_url = str(resp_data.get("poll_url") or "").strip()
            task_id = str(resp_data.get("task_id") or resp_data.get("id") or "").strip()

            if raw_poll_url:
                poll_url = (
                    f"{API_BASE_URL}{raw_poll_url}"
                    if raw_poll_url.startswith("/")
                    else raw_poll_url
                )
            elif task_id:
                poll_url = f"{API_BASE_URL}/v1/images/generations/{task_id}"
            else:
                raise RuntimeError(
                    f"Kinolark /v1/images/generations returned neither image URL nor poll_url: {resp_data}"
                )

            poll_headers = _build_headers(resolved_key, json_body=False)
            deadline = time.monotonic() + max(30, int(timeout_sec))

            while True:
                _check_comfy_interrupt()
                if time.monotonic() > deadline:
                    raise TimeoutError(
                        f"Kinolark image task timed out after {timeout_sec}s while polling {poll_url}."
                    )

                for _ in range(max(2, int(poll_interval_sec))):
                    _check_comfy_interrupt()
                    time.sleep(1)

                poll_resp = requests.get(poll_url, headers=poll_headers, timeout=30)
                if not poll_resp.ok:
                    raise RuntimeError(
                        f"Kinolark image poll failed ({_format_api_error(poll_resp)})"
                    )

                poll_data = poll_resp.json()
                status = str(poll_data.get("status") or "").lower()
                if status in ("failed", "cancelled", "canceled", "error"):
                    err_detail = poll_data.get("error") or poll_data.get("message") or poll_data
                    raise RuntimeError(f"Kinolark image generation {status}: {err_detail}")

                image_url, b64_payload = self._extract_image_result(poll_data)
                if image_url or b64_payload:
                    break

        if b64_payload:
            if "," in b64_payload and b64_payload.startswith("data:"):
                b64_payload = b64_payload.split(",", 1)[1]
            raw_bytes = base64.b64decode(b64_payload)
            return (_bytes_to_comfy_image_tensor(raw_bytes), image_url or "")

        assert image_url is not None
        img_resp = requests.get(image_url, headers={"User-Agent": USER_AGENT}, timeout=120)
        if not img_resp.ok:
            raise RuntimeError(
                f"Failed to download generated image from {image_url} (HTTP {img_resp.status_code})"
            )

        tensor = _bytes_to_comfy_image_tensor(img_resp.content)
        return (tensor, image_url)


NODE_CLASS_MAPPINGS = {
    "KinolarkVideoNode": KinolarkVideoNode,
    "KinolarkImageNode": KinolarkImageNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "KinolarkVideoNode": "Kinolark Video Generator (Seedance 2.6 / Kling 4.5 / HappyWan)",
    "KinolarkImageNode": "Kinolark Image Generator (Nano Banana Pro / GPT Image 2.6 / Seedream 5.5)",
}
