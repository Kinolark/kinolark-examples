# Privacy Policy — Kinolark Dify Tool Plugin

**Effective Date:** December 28, 2026  
**Provider:** Kinolark LLC (Colorado, USA)  
**Website:** [https://kinolark.com](https://kinolark.com) · **Security & Trust:** [https://kinolark.com/security.html](https://kinolark.com/security.html)

---

## 1. Data Processed by This Plugin

When you invoke a Kinolark tool inside a Dify Workflow, Chatflow, or Agent, this plugin transmits only the parameters required to fulfill your generation request to `https://api.kinolark.com` (or your configured custom `api_base`):

- **Authentication Credentials:** Your Kinolark API Key (`kl_...`), encrypted at rest by Dify's credential vault and sent solely over HTTPS (`TLS 1.3`) via the `Authorization: Bearer` header.
- **Generation Inputs:** Text prompts, selected model IDs, duration, aspect ratio, `draft_task_id`, and optional reference/keyframe image URLs that you explicitly pass to the tool.
- **Generation Outputs:** Task IDs and generated media URLs (`video_url` / `image_url`) returned back to your Dify runtime.

This plugin does **not** collect telemetry, browser cookies, Dify user account profiles, or unrelated workspace conversation history.

## 2. Zero Training on Customer Content

Kinolark LLC operates strictly as an API infrastructure provider:

- Prompts, reference images, keyframes, and generated videos/images submitted through the Kinolark API are **never** used to train, fine-tune, or improve foundation models.
- Failed tasks are automatically refunded to your credit ledger.

## 3. Data Security & Retention

- All traffic between your Dify instance and `https://api.kinolark.com` is encrypted in transit using `TLS 1.3`.
- Temporary task outputs are served from content delivery storage only so your Dify workflow or application can fetch the resulting media.

## 4. Contact

For privacy, security, or enterprise data-processing inquiries, contact **support@kinolark.com**.

---

# 隐私政策 — Kinolark Dify 官方工具插件（简体中文）

**生效日期：** 2026 年 12 月 28 日  
**运营主体：** Kinolark LLC（美国科罗拉多州）

1. **最小化数据处理：** 本插件仅在您触发视频或图像生成节点时，通过 `TLS 1.3` 加密通道向 `https://api.kinolark.com` 发送必要的调用参数（API Key、提示词、模型 ID、时长/画幅参数及您主动传入的参考图 URL），不收集任何额外的 Dify 工作区会话记录或第三方遥测数据。
2. **绝不用于模型训练：** 您通过 Kinolark API 提交的所有提示词、参考图与生成的音视频/图片均**不会**被用于任何大模型训练。
3. **联系方式：** 如有隐私合规或企业级并发合作需求，请发送邮件至 **support@kinolark.com**。
