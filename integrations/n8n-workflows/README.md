# Kinolark n8n Workflow Templates — Batch AI Video & Kling 4.5 Draft-to-1080p Pipelines

Ready-to-import **[n8n](https://n8n.io)** automation templates powered by **[Kinolark](https://kinolark.com)** — access **46 production AI Video & Image endpoints** (**Seedance 2.6 / 2.5 / 2.0, Kling 4.5, HappyWan & HappyWan Prime, Nano Banana Pro, GPT Image 2.6, Seedream 5.5**) from a single unified API key.

- **Free Trial Clip:** Sign in with Google at **[https://kinolark.com](https://kinolark.com)** to receive **1 free 12-second Seedance 2.6 Flash (480p) clip** immediately.
- **Volume Unit Economics:** **46 models starting from $0.025/s** (video) and **$0.015/image** — **30% off official list prices** out of the box, and **up to 53% off effective rates** when combined with Kinolark's **+50% volume top-up bonus**.
- **Zero Lock-In:** Pay-as-you-go USD balance, paid credits never expire, and any failed generation automatically refunds 100% of credits.

---

## Included Workflow Templates

### 1. [`kinolark-batch-vertical-shorts-9x16.json`](./kinolark-batch-vertical-shorts-9x16.json)
**Batch 9:16 Vertical Shorts Generator (`Seedance 2.6 Flash` + Native Audio)**
- **Use Case:** Automated TikTok, Instagram Reels, YouTube Shorts, UGC product ads, and vertical micro-drama episodes from Google Sheets / Airtable / Notion rows.
- **Flow:**
  1. `Manual Trigger` / `Daily Batch Schedule`
  2. `Sample Product & Script Rows` *(swap in your Google Sheets, Airtable, or Postgres source node)*
  3. `POST https://api.kinolark.com/v1/videos` (`model: "video-flash-2.6-720p"`, `aspect_ratio: "9:16"`, `generate_audio: true`)
  4. `Wait 12s` -> `GET https://api.kinolark.com/v1/videos/{{ $json.task_id }}`
  5. `IF Status Completed` loop (with explicit `failed` guard so failed tasks halt cleanly instead of looping) -> `Final Output Table` with downloadable `video_url` MP4 links.

---

### 2. [`kinolark-kling45-draft-to-1080p-upgrade.json`](./kinolark-kling45-draft-to-1080p-upgrade.json)
**Kling 4.5 Two-Stage 480p Draft -> 1080p Master Upgrade (`draft_task_id`)**
- **Use Case:** Creative agencies, film/ad studios, and long-form AI storytelling channels (up to **45s per clip** with native audio) that test 3–5 prompt variations per scene before locking final 1080p masters.
- **Why It Saves 60%–73%:**
  - **Stage 1 (`video-kling-4.5-480p`):** Roll fast 480p drafts at **$0.046/s** (**$0.031/s** with +50% volume bonus) — a 10-second take costs just **$0.31–$0.46**.
  - **Approval Gate:** Preview `draft_480p_video_url` (or wire a Slack / Discord / human-in-the-loop webhook gate).
  - **Stage 2 (`video-kling-4.5-1080p` + `draft_task_id`):** Pass the winning `draft_task_id` directly to `POST /v1/videos` with `model: "video-kling-4.5-1080p"` (**$0.172/s** PAYG, **$0.115/s** with volume bonus) to upgrade that exact take to **1080p Master** without re-rolling camera motion or character performance.

---

## 3-Minute Setup in n8n (Cloud or Self-Hosted)

1. **Create Your Kinolark API Key:**
   - Visit **[https://kinolark.com](https://kinolark.com)**, sign in (Google sign-in unlocks **1 free 12s Seedance 2.6 Flash (480p) clip**), and generate an API key (`kl_...`).
2. **Import the Workflow JSON:**
   - In n8n, open a new workflow -> click the **`...`** menu (top right) -> **Import from File...** -> select either `.json` template from this folder.
3. **Configure Authentication:**
   - **Option A — Environment Variable *(Self-Hosted / Docker)*:**
     ```bash
     export KINOLARK_API_KEY="kl_your_api_key_here"
     # Or in docker-compose.yml:
     # - N8N_BLOCK_ENV_ACCESS_IN_NODE=false
     # - KINOLARK_API_KEY=kl_your_api_key_here
     ```
   - **Option B — n8n Header Auth Credential *(n8n Cloud & Self-Hosted)*:**
     In the HTTP Request nodes, change **Authentication** to **Generic Credential Type -> Header Auth**, set Name = `Authorization` and Value = `Bearer kl_your_api_key_here`, and remove the manual `Authorization` header row.
4. **Run:** Click **Test workflow** and watch completed MP4 URLs populate in the final output node.

---

## Popular Models for n8n Batch Automation

| Model ID | Best For | Max Length | Pay-As-You-Go | With +50% Top-Up Bonus |
|---|---|---|---|---|
| `video-mini-480p` | High-volume storyboard & social B-roll (`Seedance 2.0`) | 15s | **$0.025/s** | **$0.017/s** |
| `video-flash-2.6-480p` | Rapid vertical hooks with native audio (`Seedance 2.6`) | 30s | **$0.034/s** | **$0.023/s** |
| `video-happywan-480p` | Long-form 45s narrative clips (`HappyWan`) | 45s | **$0.034/s** | **$0.023/s** |
| `video-kling-4.5-480p` | 45s draft takes ready for 1080p upgrade (`Kling 4.5`) | 45s | **$0.046/s** | **$0.031/s** |
| `video-kling-4.5-1080p` | 1080p Master upgrade via `draft_task_id` (`Kling 4.5`) | 45s | **$0.172/s** | **$0.115/s** |
| `video-pro-2.6-720p` | Flagship cinema ads & dialogue (`Seedance 2.6 Pro`) | 30s | **$0.176/s** | **$0.117/s** |
| `image-seedream55-2K` | Fast product & thumbnail batches (`Seedream 5.5`) | — | **$0.015/img** | **$0.010/img** |
| `image-nbpro-2K` | Photoreal hero frames & character sheets (`Nano Banana Pro`) | — | **$0.094/img** | **$0.063/img** |

Full live catalog: `GET https://api.kinolark.com/v1/models` · Full pricing table: **[https://kinolark.com/pricing.html](https://kinolark.com/pricing.html)**

---

## Production Tip: Switch from Polling to Webhooks

For large batches (50–5,000 clips), add `"callback_url": "https://your-n8n-host/webhook/kinolark-done"` to the `POST /v1/videos` JSON body and receive instant push delivery in a dedicated n8n **Webhook Trigger** workflow with zero polling waits. See **[https://kinolark.com/docs.html](https://kinolark.com/docs.html)** for webhook payload details, or email **support@kinolark.com** for dedicated enterprise concurrency.
