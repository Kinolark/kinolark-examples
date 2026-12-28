# ComfyUI-Kinolark — Official ComfyUI Custom Nodes for Seedance 2.6, Kling 4.5, HappyWan & Nano Banana Pro

Official ComfyUI custom node pack for **[Kinolark](https://kinolark.com)** — access **46 production AI Video & Image models** (**28 video endpoints + 18 image endpoints**) inside ComfyUI through **one unified API key**, with zero local VRAM overhead and pay-as-you-go pricing.

- **Try Free:** Sign in with Google at **[https://kinolark.com](https://kinolark.com)** and get **1 free 12-second Seedance 2.6 Flash (480p) clip** automatically.
- **Volume Pricing:** **30% off official list prices** across all 46 models (from **$0.025/s** video and **$0.015/image**), plus up to **53% effective savings** with **+50% volume top-up bonus credits**. Paid credits never expire, and failed tasks refund automatically.
- **API Documentation & Live Pricing:** [https://kinolark.com/docs.html](https://kinolark.com/docs.html) · [https://kinolark.com/pricing.html](https://kinolark.com/pricing.html)

---

## Included Nodes

### 1. `Kinolark Video Generator (Seedance 2.6 / Kling 4.5 / HappyWan)` (`KinolarkVideoNode`)
Generates up to **45-second** AI videos with synchronized native audio via `POST https://api.kinolark.com/v1/videos` and automatically saves the finished MP4 to `ComfyUI/output/kinolark/`.

- **All 28 Video Models Built In:**
  - **Seedance 2.6** *(native audio, up to 30s)*: `video-flash-2.6-480p` ($0.034/s), `video-flash-2.6-720p`, `video-flash-2.6-1080p`, `video-pro-2.6-720p` ($0.176/s), `video-pro-2.6-1080p`, `video-pro-2.6-4k`
  - **Kling 4.5** *(native audio + draft upgrade, up to 45s)*: `video-kling-4.5-480p` ($0.046/s), `video-kling-4.5-1080p` ($0.172/s)
  - **Seedance 2.5** *(native audio, up to 30s)*: `video-flash-2.5-480p`, `video-flash-2.5-720p`, `video-pro-2.5-480p`, `video-pro-2.5-720p`, `video-pro-2.5-1080p`, `video-pro-2.5-4k`
  - **Seedance 2.0** *(up to 15s)*: `video-mini-480p` ($0.025/s), `video-mini-720p`, `video-fast-480p`, `video-fast-720p`, `video-pro-480p`, `video-pro-720p`, `video-pro-1080p`, `video-pro-4k`
  - **HappyWan & HappyWan Prime** *(up to 45s)*: `video-happywan-480p` ($0.034/s), `video-happywan-720p`, `video-happywan-1080p`, `video-happywan-prime-480p`, `video-happywan-prime-720p`, `video-happywan-prime-1080p`
  - Plus `model_override` (`STRING`) for forward compatibility with new `/v1/models` releases.
- **Native ComfyUI `IMAGE` Tensor Inputs:**
  - `first_frame` *(optional `IMAGE`)*: Wire any ComfyUI image node (Flux, SDXL, `LoadImage`, or `Kinolark Image Generator`) straight into `first_frame` for image-to-video generation.
  - `last_frame` *(optional `IMAGE`)*: Wire an end-keyframe tensor for smooth start-to-end transitions.
- **Kling 4.5 Two-Stage 480p -> 1080p Master Upgrade (`draft_task_id`):**
  - Generate fast, low-cost 480p takes with `video-kling-4.5-480p` (**$0.046/s**, or **$0.031/s** with volume bonus), then wire its `task_id` output directly into a second `Kinolark Video Generator` node (`model = video-kling-4.5-1080p`, `draft_task_id` input) to upgrade approved takes to crisp **1080p Master** without re-rolling motion!
- **Outputs:** `(video_url, local_mp4_path, task_id)`

---

### 2. `Kinolark Image Generator (Nano Banana Pro / GPT Image 2.6 / Seedream 5.5)` (`KinolarkImageNode`)
Generates commercial-grade 1K–4K images via `POST https://api.kinolark.com/v1/images/generations` (handling both immediate responses and async `poll_url` tasks) and outputs a native ComfyUI `IMAGE` tensor (`[1, H, W, 3]`, `float32`, `0..1`).

- **All 18 Image Models Built In:**
  - **Seedream 5.5** *(from $0.015/img)*: `image-seedream55-1.5K`, `image-seedream55-2K`, `image-seedream55-3K`
  - **Nano Banana Pro** *(from $0.094/img)*: `image-nbpro-1K`, `image-nbpro-2K`, `image-nbpro-4K`
  - **Nano Banana 3.0 & 2.1** *(from $0.028/img)*: `image-nb3-1K`, `image-nb3-2K`, `image-nb3-4K`, `image-nb21-1K`, `image-nb21-2K`, `image-nb21-4K`
  - **GPT Image 2.6** *(from $0.081/img)*: `image-2.6-1K`, `image-2.6-2K`, `image-2.6-4K`
  - **GPT Image 2.5** *(from $0.036/img)*: `image-2.5-1K`, `image-2.5-2K`, `image-2.5-4K`
- **Multi-Reference Consistency (`reference_image`):**
  - Connect a single ComfyUI `IMAGE` or a batched `IMAGE` (`ImageBatch` up to 10–16 reference frames) into `reference_image` — every frame in the batch is automatically encoded into `extra_images` for character, product, and style consistency.
- **Outputs:** `(image, image_url)` — wire `image` straight into `PreviewImage`, `SaveImage`, upscalers, or `Kinolark Video Generator`'s `first_frame`!

---

## Installation

### Option A: ComfyUI-Manager / Comfy Registry (`comfy-cli`)

Search **`ComfyUI-Kinolark`** inside **ComfyUI-Manager** and click **Install**, or install via `comfy-cli`:

```bash
comfy node install comfyui-kinolark
```

### Option B: Git Clone into `ComfyUI/custom_nodes/`

```bash
cd /path/to/ComfyUI/custom_nodes
git clone https://github.com/Kinolark/ComfyUI-Kinolark.git
pip install -r ComfyUI-Kinolark/requirements.txt
```

Restart ComfyUI — both nodes appear under the **`Kinolark`** category in the Add Node menu (or double-click canvas and search **`Kinolark`**).

---

## Authentication Setup

1. Sign in at **[https://kinolark.com](https://kinolark.com)** (Google sign-in includes **1 free 12s Seedance 2.6 Flash (480p) clip**) and create an API key (`kl_...`).
2. Either set the environment variable before launching ComfyUI *(recommended so keys are never saved inside exported workflow `.json` / `.png` metadata)*:

   ```bash
   # Linux / macOS
   export KINOLARK_API_KEY="kl_your_api_key_here"

   # Windows PowerShell
   $env:KINOLARK_API_KEY="kl_your_api_key_here"
   ```

   Or paste your key directly into the node's optional `api_key` input field.

---

## Example Workflows (`example_workflows/`)

Drag and drop **[`example_workflows/kinolark_seedance26_and_kling45_draft_to_1080p.json`](./example_workflows/kinolark_seedance26_and_kling45_draft_to_1080p.json)** onto your ComfyUI canvas to load two turnkey pipelines:

1. **Keyframe -> Native Audio Cinema Video Pipeline:**
   `Kinolark Image Generator (image-nbpro-2K)` -> `PreviewImage` + `first_frame` of `Kinolark Video Generator (video-flash-2.6-720p, generate_audio=True)` -> saved MP4 in `ComfyUI/output/kinolark/`.
2. **Kling 4.5 73% Cost-Saver Draft -> 1080p Master Pipeline:**
   `Kinolark Video Generator (model=video-kling-4.5-480p)` -> `task_id` output wired directly into `draft_task_id` of a second `Kinolark Video Generator (model=video-kling-4.5-1080p)`.

---

## Support & Enterprise Concurrency

Need higher concurrency limits or volume credit bonuses for a studio pipeline? Email **support@kinolark.com** or visit **[https://kinolark.com](https://kinolark.com)**.
