# Kinolark — Reliable High-Volume Upstream API for 46 AI Video & Image Models

**Built as a rock-solid, volume-ready upstream infrastructure partner for AI startups, SaaS apps, and production studios.**

Access **28 Video models & 18 Image models** — **Seedance 2.6 / 2.5 / 2.0, Kling 4.5 (with 480p-to-1080p `draft_task_id` upgrade), HappyWan & HappyWan Prime, GPT Image 2.6 / 2.5, Nano Banana Pro / 3.0 / 2.1, and Seedream 5.5** — through one dependable endpoint with **high concurrency, pooled volume pricing, real-time `/v1/models` 24h success-rate telemetry, and zero monthly lock-in**.

- **Website & Web Studio:** https://kinolark.com
- **Live Price & Render Speed Benchmark Calculator:** https://kinolark.com/benchmarks.html ([`ai-video-api-benchmark`](./ai-video-api-benchmark))
- **Full Pricing Table:** https://kinolark.com/pricing.html
- **API Docs:** https://kinolark.com/docs.html
- **ComfyUI Custom Nodes (`ComfyUI-Kinolark`):** [`integrations/ComfyUI-Kinolark`](./integrations/ComfyUI-Kinolark)
- **Dify Official Tool Plugin (`dify-plugin-kinolark`):** [`dify-plugin-kinolark`](./dify-plugin-kinolark)
- **n8n Batch Video Workflow Templates:** [`integrations/n8n-workflows`](./integrations/n8n-workflows)
- **Agent Skill (Claude Code / Cursor / OpenClaw):** https://kinolark.com/skill.md
- **Live System Status:** https://kinolark.com/status.html
- **Security & Trust:** https://kinolark.com/security.html
- **Enterprise & High-Volume Support:** support@kinolark.com

---

## Why Startups & Production Teams Choose Kinolark as Their Upstream Provider

Running a commercial AI video/image product requires **two things**: rock-solid uptime under load and unit economics that actually scale.

- **Built for High-Volume Production:** Multi-node pooled upstream capacity engineered for sustained throughput, high concurrency, and consistent completion rates — no fragile single-account bottlenecks.
- **Volume & Team-Tier Unit Economics:** We operate on pooled enterprise/team-tier volume capacity and pass wholesale pricing directly to builders — **30% off official list prices**, plus **+25% bonus credits at $100** and **+50% bonus credits at $300** (paid credits never expire; Google sign-in includes **1 free 12s Seedance 2.6 Flash 480p** test render).
- **Scale Concurrency On Demand:** Start pay-as-you-go with zero monthly minimums, and expand dedicated concurrency slots instantly as your user traffic grows (contact `support@kinolark.com` for custom enterprise throughput).
- **One Unified API Key, 46 Models:** Route across Seedance 2.6/2.5/2.0, Kling 4.5, HappyWan & HappyWan Prime, GPT Image 2.6/2.5, Nano Banana Pro/3.0, and Seedream 5.5 from one ledger — paid credits **never expire**.
- **Production Safety Guarantees:** Automatic credit refunds on any failed task, webhook callbacks (`callback_url`), browser-ready CORS (`Access-Control-Allow-Origin: *`), TLS 1.3 transport security, and strict **zero training on customer data**.

---

## All 46 Live Models & Pricing

### Video Generation Models (28 Endpoints)

| Model Family | Tiers & Resolutions | Max Length | Pay-As-You-Go Rate | With +50% Volume Bonus |
|---|---|---|---|---|
| **Seedance 2.6** *(native audio)* | Flash (480p, 720p, 1080p) · Pro (720p, 1080p, 4K) | up to 30s | from **$0.034/s** *(Pro 720p $0.176/s)* | from **$0.023/s** *(Pro 720p $0.117/s)* |
| **Kling 4.5** *(native audio + draft upgrade)* | 480p Draft · 1080p Master (`draft_task_id`) | up to **45s** | from **$0.046/s** *(1080p $0.172/s)* | from **$0.031/s** *(1080p $0.115/s)* |
| **Seedance 2.5** *(native audio)* | Flash (480p, 720p) · Pro (480p, 720p, 1080p, 4K) | up to 30s | from **$0.049/s** *(Pro 720p $0.162/s)* | from **$0.033/s** *(Pro 720p $0.108/s)* |
| **Seedance 2.0** | Mini (480p, 720p) · Fast (480p, 720p) · Pro (480p, 720p, 1080p, 4K) | up to 15s | from **$0.025/s** *(Fast 720p $0.084/s)* | from **$0.017/s** *(Fast 720p $0.056/s)* |
| **HappyWan & HappyWan Prime** | Standard & Prime (480p, 720p, 1080p) | up to **45s** | from **$0.034/s** *(Prime 720p $0.099/s)* | from **$0.023/s** *(Prime 720p $0.066/s)* |

### Image Generation Models (18 Endpoints)

| Model Family | Resolutions | Max Reference Images | Pay-As-You-Go Rate |
|---|---|---|---|
| **Seedream 5.5** | 1.5K · 2K · 3K | up to 10 refs | from **$0.015 / image** |
| **Nano Banana 2.1 & 3.0** | 1K · 2K · 4K | up to 10 refs | from **$0.028 / image** |
| **GPT Image 2.5** | 1K · 2K · 4K | up to 16 refs | from **$0.036 / image** |
| **GPT Image 2.6** | 1K · 2K · 4K | up to 16 refs | from **$0.081 / image** |
| **Nano Banana Pro** | 1K · 2K · 4K | up to 10 refs | from **$0.094 / image** |

*(Live machine-readable catalog: `GET https://api.kinolark.com/v1/models` · Full pricing: https://kinolark.com/pricing.html)*

---

## Official Visual & Automation Integrations (ComfyUI, Dify & n8n)

Plug Kinolark's 46 video and image models directly into your visual node graph, LLM agent workflow, or batch automation pipeline — zero local GPU required:

- **[`integrations/ComfyUI-Kinolark`](./integrations/ComfyUI-Kinolark) — Official ComfyUI Custom Node Pack (`v1.1.0`):**
  - **`Kinolark Video Generator`** (`Seedance 2.6 / Kling 4.5 / HappyWan`): All 28 video endpoints, native ComfyUI `IMAGE` tensor wiring for `first_frame` & `last_frame`, direct **Kling 4.5 480p -> 1080p `draft_task_id` node chaining**, automatic MP4 saving to `ComfyUI/output/kinolark/`, and ready-to-import workflow [`example_workflows/kinolark_seedance26_and_kling45_draft_to_1080p.json`](./integrations/ComfyUI-Kinolark/example_workflows/kinolark_seedance26_and_kling45_draft_to_1080p.json).
  - **`Kinolark Image Generator`** (`Nano Banana Pro / GPT Image 2.6 / Seedream 5.5`): All 18 image endpoints, multi-image reference batching (`extra_images`), and native ComfyUI `[1, H, W, 3]` `float32` `IMAGE` tensor output.
- **[`dify-plugin-kinolark`](./dify-plugin-kinolark) — Official Dify v1 Tool Plugin (`v0.1.0`):**
  - Includes 3 ready-to-wire Dify Workflow & Agent tools: **`kinolark_video_generate`** (28 video endpoints + native audio + optional sync polling), **`kinolark_kling_draft_upgrade`** (480p draft -> 1080p master upgrade via `draft_task_id`), and **`kinolark_image_generate`** (18 1K–4K image endpoints + multi-reference consistency).
- **[`integrations/n8n-workflows`](./integrations/n8n-workflows) — Importable n8n Batch Video Templates:**
  - **[`kinolark-batch-vertical-shorts-9x16.json`](./integrations/n8n-workflows/kinolark-batch-vertical-shorts-9x16.json):** Automated 9:16 TikTok / Reels / Shorts batch generator using `Seedance 2.6 Flash` (`video-flash-2.6-720p`) with native audio and polling loop.
  - **[`kinolark-kling45-draft-to-1080p-upgrade.json`](./integrations/n8n-workflows/kinolark-kling45-draft-to-1080p-upgrade.json):** Two-stage cost-saving pipeline that rolls cheap `video-kling-4.5-480p` drafts ($0.046/s) and upgrades approved takes to `video-kling-4.5-1080p` Master via `draft_task_id`.

---

## Quickstart 1: Video Generation (2-Line BytePlus ModelArk `/api/v3` Drop-in)

Already integrated with BytePlus ModelArk? Keep your existing pipeline — swap **2 lines** (base URL + API key):

```python
import os, time, requests

API_BASE = "https://api.kinolark.com/api/v3"
API_KEY = os.environ["KINOLARK_API_KEY"]
HEADERS = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}

resp = requests.post(
    f"{API_BASE}/contents/generations/tasks",
    headers=HEADERS,
    json={
        "model": "video-pro-2.6-720p",  # or any standard ModelArk Seedance 2.6 / 2.5 / 2.0 model ID
        "content": [
            {
                "type": "text",
                "text": "Cinematic tracking shot of rain over neon-lit city streets at dusk, shallow depth of field, ambient rain audio --rs 720p --dur 5 --rt 16:9",
            }
        ],
    },
    timeout=30,
)
resp.raise_for_status()
task_id = resp.json()["id"]

while True:
    data = requests.get(f"{API_BASE}/contents/generations/tasks/{task_id}", headers=HEADERS, timeout=30).json()
    if data.get("status") == "succeeded":
        print("Video URL:", data["content"]["video_url"])
        break
    if data.get("status") in ("failed", "cancelled"):
        raise RuntimeError(data)
    time.sleep(5)
```

---

## Quickstart 2: Image Generation (`GPT Image 2.6`, `Nano Banana Pro`, `Seedream 5.5`)

```bash
curl -sS -X POST "https://api.kinolark.com/v1/images/generations" \
  -H "Authorization: Bearer $KINOLARK_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "image-nbpro-2K",
    "prompt": "Minimalist studio product shot of a brushed titanium espresso machine on warm limestone, soft directional key light"
  }'
```

---

## Quickstart 3: Production Native Video API (`/v1/videos`, Webhook Ready)

```javascript
const API_KEY = process.env.KINOLARK_API_KEY;

const res = await fetch("https://api.kinolark.com/v1/videos", {
  method: "POST",
  headers: {
    Authorization: `Bearer ${API_KEY}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    model: "video-pro-2.6-720p", // or video-happywan-prime-720p, video-flash-2.5-720p, etc.
    prompt: "Golden hour aerial shot gliding over misty coastal cliffs, cinematic film look",
    duration: 5,
    aspect_ratio: "16:9",
    callback_url: "https://your-app.com/webhooks/kinolark",
  }),
});
const task = await res.json();
console.log("Submitted task:", task);
```

---

## Need Dedicated Enterprise Volume or Custom Concurrency?

Building a high-traffic video app, agency pipeline, or commercial platform? Reach out to **support@kinolark.com** — our team responds within 24 hours with dedicated concurrency tiers and volume credit bonuses.

*Note: This repository contains public client integration examples only (zero server code or user data). Operated by Kinolark LLC (Colorado, USA). Kinolark is an independent API infrastructure provider and is not affiliated with or endorsed by ByteDance, BytePlus, OpenAI, or Google.*
