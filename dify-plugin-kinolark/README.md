# Kinolark — Official Dify Tool Plugin (46 AI Video & Image Models)

Official **Dify v1 Tool Plugin** for **[Kinolark](https://kinolark.com)** — access **46 production AI Video & Image endpoints** (**28 video models + 18 image models**) inside Dify Workflows, Chatflows, and Agents with **one unified API key**, **30% off official list prices** (up to **53% effective savings** with volume top-up bonus credits), and **zero monthly minimums**.

- **Try Free:** Sign in with Google at **[https://kinolark.com](https://kinolark.com)** and receive **1 free 12-second Seedance 2.6 Flash (480p) clip** automatically.
- **Live Pricing & Docs:** [https://kinolark.com/pricing.html](https://kinolark.com/pricing.html) · [https://kinolark.com/docs.html](https://kinolark.com/docs.html)
- **GitHub Organization:** [https://github.com/Kinolark](https://github.com/Kinolark)

---

## Included Dify Tools (3 Actions)

### 1. `kinolark_video_generate` — AI Video Generator (28 Endpoints)
Generate up to **45-second** videos with synchronized native audio via `POST https://api.kinolark.com/v1/videos`:
- **Seedance 2.6** *(native audio, up to 30s)*: `video-flash-2.6-480p` ($0.034/s), `video-flash-2.6-720p`, `video-flash-2.6-1080p`, `video-pro-2.6-720p`, `video-pro-2.6-1080p`, `video-pro-2.6-4k`
- **Kling 4.5** *(native audio + draft upgrade, up to 45s)*: `video-kling-4.5-480p` ($0.046/s), `video-kling-4.5-1080p` ($0.172/s)
- **Seedance 2.5** *(native audio, up to 30s)*: `video-flash-2.5-480p`, `video-flash-2.5-720p`, `video-pro-2.5-480p`, `video-pro-2.5-720p`, `video-pro-2.5-1080p`, `video-pro-2.5-4k`
- **Seedance 2.0** *(up to 15s)*: `video-mini-480p` ($0.025/s), `video-mini-720p`, `video-fast-480p`, `video-fast-720p`, `video-pro-480p`, `video-pro-720p`, `video-pro-1080p`, `video-pro-4k`
- **HappyWan & HappyWan Prime** *(up to 45s)*: `video-happywan-480p` ($0.034/s), `video-happywan-720p`, `video-happywan-1080p`, `video-happywan-prime-480p`, `video-happywan-prime-720p`, `video-happywan-prime-1080p`
- Supports `first_frame_url` and `last_frame_url` for keyframe-guided Image-to-Video, plus built-in status polling (`wait_for_completion=true`) returning `video_url` and structured JSON (`json[0].video_url`, `json[0].task_id`).

### 2. `kinolark_kling_draft_upgrade` — Kling 4.5 480p Draft -> 1080p Master Upgrade
Pass the `task_id` of any completed `video-kling-4.5-480p` draft into `draft_task_id` to upgrade approved takes directly to **`video-kling-4.5-1080p` Master** — preserving exact motion while cutting multi-take exploration costs by up to **73%**.

### 3. `kinolark_image_generate` — 1K–4K Commercial Image Generator (18 Endpoints)
Generate high-resolution images via `POST https://api.kinolark.com/v1/images/generations` and output both inline Dify image messages and structured JSON (`image_url`):
- **Nano Banana Pro / 3.0 / 2.1** (`1K`, `2K`, `4K` — up to 10 reference images)
- **GPT Image 2.6 & 2.5** (`1K`, `2K`, `4K` — up to 16 reference images)
- **Seedream 5.5** (`1.5K`, `2K`, `3K` — from **$0.015/image**, up to 10 reference images)

---

## Installation & Configuration

1. **Install Plugin:**
   - **From Dify Marketplace:** Search **`Kinolark`** in **Dify -> Plugins -> Marketplace** and click **Install**.
   - **From GitHub / Package:** Install from `https://github.com/Kinolark/dify-plugin-kinolark` or upload the packaged `.difypkg` / `.zip` bundle.
2. **Configure API Key:**
   - Sign in at **[https://kinolark.com](https://kinolark.com)** and copy your API key (`kl_...`).
   - Open **Dify -> Tools -> Kinolark AI Video & Image -> Authorize** and paste your `kl_...` key. The plugin automatically verifies connectivity against `GET https://api.kinolark.com/v1/account`.

---

## Recommended Dify Workflow Patterns

1. **Storyboard Image -> Native-Audio Video Pipeline:**
   `LLM (Script & Shot Planner)` -> `kinolark_image_generate (image-nbpro-2K, aspect_ratio=9:16)` -> map `json[0].image_url` into `first_frame_url` of `kinolark_video_generate (video-flash-2.6-720p, generate_audio=true)`.
2. **Human-in-the-Loop Kling 4.5 Cost-Saver Pipeline:**
   `kinolark_video_generate (model=video-kling-4.5-480p)` -> preview 480p draft -> `kinolark_kling_draft_upgrade (draft_task_id=json[0].task_id)` -> final 1080p master MP4.

---

# 简体中文说明（Kinolark Dify 官方插件）

通过 **一个统一 API Key** 在 Dify 工作流（Workflow）、对话流（Chatflow）与智能体（Agent）中直接调用 **46 款主流 AI 视频与图像生成模型**（28 款视频端点 + 18 款图像端点），全系享 **官方列表价 7 折**，叠加充值赠送额度最高可省 **53%**，无月费门槛，失败任务自动退回额度。

### 快速上手
1. 访问 **[https://kinolark.com](https://kinolark.com)**（Google 登录即送 **1 条 12 秒 Seedance 2.6 Flash 免费视频**），在控制台创建 `kl_...` API 密钥。
2. 在 Dify **插件市场** 搜索 **`Kinolark`**（或通过 GitHub 仓库 `Kinolark/dify-plugin-kinolark` 安装），填入 `kl_...` 密钥完成授权校验。
3. 在工作流中组合使用：
   - **`kinolark_image_generate`**：使用 `Nano Banana Pro 2K`、`GPT Image 2.6` 或 `Seedream 5.5` 生成分镜首帧图；
   - **`kinolark_video_generate`**：将首帧 `image_url` 传入 `first_frame_url`，调用 `Seedance 2.6` 或 `Kling 4.5` 生成原生音画同步视频；
   - **`kinolark_kling_draft_upgrade`**：先用 `video-kling-4.5-480p`（$0.046/秒）低成本抽卡试错，选中满意镜头后传入 `draft_task_id` 一键直升 `video-kling-4.5-1080p` 高清母片。

### 技术支持与大客户并发定制
如需更高并发配额或企业批量充值赠送方案，请联系 **support@kinolark.com**。
