---
name: kinolark-video-image-api
description: Generate AI videos with native audio (Seedance 2.6 / 2.5 / 2.0, Kling 4.5 with 480p-to-1080p draft_task_id upgrade, HappyWan & HappyWan Prime up to 45s) and 1K-4K images (GPT Image 2.6 / 2.5, Nano Banana Pro / 3.0 / 2.1, Seedream 5.5) across 46 models via Kinolark's unified REST, BytePlus ModelArk-compatible /api/v3, and Hosted MCP endpoints at 30%-53% off official list prices.
---

# Kinolark AI Video & Image Generation API Skill (46 Models)

Use Kinolark (`https://kinolark.com`) to generate production AI videos (with native dialogue lip-sync, ambient audio, and two-stage 480p-to-1080p `draft_task_id` upgrades) and commercial/storyboard images through one unified API key.

## Capabilities & Pricing

- **28 Video Endpoints (from `$0.025/s` PAYG, `$0.017/s` with `+50%` volume bonus)**:
  - **Seedance 2.6** *(native audio, up to 30s, multimodal `@image1`/`@video1`/`@audio1`)*: `video-flash-2.6-480p` (`$0.034/s`), `video-flash-2.6-720p` (`$0.072/s`), `video-flash-2.6-1080p` (`$0.142/s`), `video-pro-2.6-720p` (`$0.176/s`), `video-pro-2.6-1080p` (`$0.435/s`), `video-pro-2.6-4k` (`$0.707/s`).
  - **Kling 4.5** *(native audio, up to 45s, supports `draft_task_id` 480p -> 1080p upgrade)*: `video-kling-4.5-480p` (`$0.046/s`), `video-kling-4.5-1080p` (`$0.172/s`).
  - **Seedance 2.5** *(native audio, up to 30s)*: `video-flash-2.5-480p` (`$0.049/s`), `video-flash-2.5-720p` (`$0.105/s`), `video-pro-2.5-480p` (`$0.072/s`), `video-pro-2.5-720p` (`$0.162/s`), `video-pro-2.5-1080p` (`$0.398/s`), `video-pro-2.5-4k` (`$0.640/s`).
  - **Seedance 2.0** *(up to 15s)*: `video-mini-480p` (`$0.025/s`), `video-mini-720p` (`$0.054/s`), `video-fast-480p` (`$0.039/s`), `video-fast-720p` (`$0.084/s`), `video-pro-480p` (`$0.049/s`), `video-pro-720p` (`$0.106/s`), `video-pro-1080p` (`$0.262/s`), `video-pro-4k` (`$0.544/s`).
  - **HappyWan & HappyWan Prime** *(up to 45s)*: `video-happywan-480p` (`$0.034/s`), `video-happywan-720p` (`$0.070/s`), `video-happywan-1080p` (`$0.141/s`), `video-happywan-prime-480p` (`$0.048/s`), `video-happywan-prime-720p` (`$0.099/s`), `video-happywan-prime-1080p` (`$0.196/s`).
- **18 Image Endpoints (from `$0.015/image` PAYG)**:
  - **Seedream 5.5**: `image-seedream55-1.5K` (`$0.015`), `image-seedream55-2K` (`$0.024`), `image-seedream55-3K` (`$0.055`).
  - **Nano Banana 2.1 & 3.0**: `1K` (`$0.028`), `2K` (`$0.040`), `4K` (`$0.079`).
  - **Nano Banana Pro**: `image-nbpro-1K` (`$0.094`), `image-nbpro-2K` (`$0.094`), `image-nbpro-4K` (`$0.168`).
  - **GPT Image 2.5 & 2.6**: `image-2.5-1K` (`$0.036`) to `image-2.6-4K` (`$0.202`).
- **Live Telemetry & Billing**:
  - Public live stopwatch & 24h completion SLA: `GET https://api.kinolark.com/v1/models`
  - Google sign-in includes **1 free 12-second Seedance 2.6 Flash (480p)** video render.
  - Pay-as-you-go USD top-ups from **`$10`** via Stripe (Visa, Mastercard, Amex, Apple Pay, Google Pay). Volume bonuses: **`+25%` at `$100`** (`$125` credits), **`+50%` at `$300`** (`$450` credits). **Paid credits never expire**, and any failed or filtered task receives a **100% automatic balance refund**.

## Authentication

1. Create a self-serve API key at `https://kinolark.com/app/#keys` (starts with `kl_...`).
2. Store it in `KINOLARK_API_KEY` (never hardcode keys in commits):

```bash
export KINOLARK_API_KEY="kl_your_api_key_here"
```

## Workflow 1: Native Video API & Two-Stage Kling 4.5 `draft_task_id` Upgrade (`/v1/videos`)

Screen motion in 480p (`$0.046/s`) first, then promote only the winning `task_id` to 1080p Master (`$0.172/s`):

```python
import os
import time
import requests

API_BASE = "https://api.kinolark.com/v1"
HEADERS = {
    "Authorization": f"Bearer {os.environ['KINOLARK_API_KEY']}",
    "Content-Type": "application/json",
}

def wait_video(task_id: str) -> dict:
    while True:
        data = requests.get(f"{API_BASE}/videos/{task_id}", headers=HEADERS, timeout=30).json()
        if data.get("status") == "succeeded":
            return data
        if data.get("status") in ("failed", "canceled", "cancelled"):
            raise RuntimeError(f"Task {task_id} failed (100% auto-refunded): {data}")
        time.sleep(5)

# Stage 1: Fast 480p draft ($0.046/s)
draft = requests.post(
    f"{API_BASE}/videos",
    headers=HEADERS,
    json={
        "model": "video-kling-4.5-480p",
        "prompt": "Handheld 35mm tracking shot through a rainy neon night market, realistic rain and street ambience audio",
        "duration": 10,
        "aspect_ratio": "9:16",
        "generate_audio": True,
    },
    timeout=30,
).json()
wait_video(draft["id"])

# Stage 2: Upgrade winning draft_task_id to 1080p Master
master = requests.post(
    f"{API_BASE}/videos",
    headers=HEADERS,
    json={
        "model": "video-kling-4.5-1080p",
        "draft_task_id": draft["id"],
    },
    timeout=30,
).json()
print("1080p MP4 URL:", wait_video(master["id"])["video_url"])
```

## Workflow 2: 2-Line BytePlus ModelArk Drop-In (`/api/v3/contents/generations/tasks`)

```bash
curl -sS -X POST "https://api.kinolark.com/api/v3/contents/generations/tasks" \
  -H "Authorization: Bearer $KINOLARK_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "video-pro-2.6-720p",
    "content": [
      {
        "type": "text",
        "text": "Cinematic tracking shot of rain over neon-lit city streets at dusk, shallow depth of field, ambient rain audio --rs 720p --dur 5 --rt 16:9"
      }
    ]
  }'
```

## Agent Guardrails

1. Check live 30-minute render speed and per-second rates via `GET https://api.kinolark.com/v1/models` before dispatching large batches.
2. Estimate total batch cost (`duration * rate * count`) and confirm with the user before running batches over `$2.00`.
3. Poll async tasks every 5–10 seconds and download finished `video_url` / `image_url` assets promptly.

## Links

- Documentation: https://kinolark.com/docs.html
- Live Pricing (46 Models): https://kinolark.com/pricing.html
- Live Speed & Cost Benchmarks: https://kinolark.com/benchmarks.html
- Hosted MCP Server: https://kinolark.com/mcp
- Console & API Keys: https://kinolark.com/app/#keys
- Support: support@kinolark.com
