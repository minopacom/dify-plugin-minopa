# Minopa

**Author:** minopa
**Version:** 0.0.1
**Type:** tool
**Source:** https://github.com/minopacom/dify-plugin-minopa

## Description

[Minopa](https://minopa.com/?utm_source=dify-plugin&utm_medium=readme) is a social media management platform. This plugin lets Dify agents, chatflows and workflows draft, schedule and publish posts to Instagram, TikTok, Threads, Facebook Pages, X, LinkedIn, Pinterest, YouTube and Telegram, upload images and videos to the Minopa media library, and read post analytics.

## Tools

| Tool | What it does |
|---|---|
| List Social Accounts | The accounts connected to your workspace, with the IDs the other tools need |
| Create Post | Save a draft, schedule a post, or publish it now on one account |
| List Posts | Posts filtered by status, account or text |
| Get Post | One post with its status, fields and published link |
| Update Post | Change the caption, media, time or other fields of a draft or scheduled post |
| Publish Post | Publish a draft, scheduled or rejected post right away |
| Delete Post | Delete a post |
| Upload Media | Upload an image or video file to the media library |
| List Media | Files in the media library, or one file by ID |
| Get Analytics | Overview, top posts, best times to post, or the metrics of one post |

Create Post saves a **draft** by default. Agents only publish when you ask them to.

## Setup

1. [Create a free Minopa account](https://minopa.com/en/signup?utm_source=dify-plugin&utm_medium=readme) and connect at least one social account.
2. In Minopa, open **Developers → API Keys** and create a key. Give it the scopes your app needs: posts, media and analytics.
3. In Dify, open **Plugins → Minopa → Authorize** and paste the API key. Leave **API Base URL** as `https://api.minopa.com`.

The plugin checks the key with `GET /v1/workspace` when you save it.

## Usage

**In an agent:** add the Minopa tools and ask, for example:

> Which social accounts are connected? Draft an Instagram post with the newest image in my media library and the caption "Spring sale starts Friday!"

**In a workflow:** a typical chain is *Upload Media* (file from a Start or HTTP node) → *Create Post* with **Media IDs** set to the uploaded file's `id`, **When** set to *Schedule* and a **Scheduled Time** such as `2026-12-01T09:00:00+01:00`.

### Platform rules

Each network has its own required fields. If one is missing, the tool returns Minopa's validation message naming the field.

- **Instagram:** post types POST, REEL, STORY; needs an image or video.
- **TikTok:** VIDEO or PHOTO; needs **Privacy** (for example `PUBLIC_TO_EVERYONE`).
- **YouTube:** VIDEO or SHORT; needs a video, **Title**, **Privacy** (`public`, `unlisted`, `private`) and **Made for Kids**.
- **Pinterest:** IMAGE or VIDEO; needs **Pinterest Board ID**.
- **Telegram:** TEXT (up to 4096 characters, no media) or MEDIA (1 photo/video or a 2–10 item album; caption up to 1024).
- **X, LinkedIn, Threads, Facebook Page:** text posts need no media.

Uploaded media must be processed before it can be posted. Upload Media waits for that by default.
If your workspace requires approval, created posts wait for an approver in Minopa.

## Connection requirements

The plugin calls the Minopa REST API over HTTPS at `https://api.minopa.com` (documented at [developers.minopa.com](https://developers.minopa.com)). The API Base URL setting only accepts `https://` addresses on `minopa.com`. No other network destinations are used.

## Privacy

See [PRIVACY.md](PRIVACY.md) and the [Minopa privacy policy](https://minopa.com/en/privacy).

## Support

- Email: [info@minopa.com](mailto:info@minopa.com)
- Issues: https://github.com/minopacom/dify-plugin-minopa/issues
- Minopa also offers a remote MCP server for AI assistants: [minopa.com/en/mcp](https://minopa.com/en/mcp?utm_source=dify-plugin&utm_medium=readme)
