from typing import Any

from tools import base
from tools.minopa_client import (
    POST_TYPES,
    MinopaClient,
    MinopaError,
    iso_time,
    platform_fields,
    set_caption,
    set_media,
    soon_iso,
    split_list,
)


class CreatePostTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        account_id = (params.get("account_id") or "").strip()
        post_type = (params.get("post_type") or "").strip().upper()
        when = params.get("when") or "draft"
        if not account_id:
            raise MinopaError("account_id is required. Use the List Social Accounts tool to find it.")

        platform = client.account_platform(account_id)
        allowed = POST_TYPES.get(platform, [])
        if post_type not in allowed:
            raise MinopaError(f"post_type for {platform} must be one of: {', '.join(allowed)}.")

        fields: dict[str, Any] = {"postType": post_type}
        set_caption(platform, fields, params.get("caption"))
        set_media(platform, fields, split_list(params.get("media_ids")), params.get("alt_text"))
        fields.update(platform_fields(platform, params))

        if when == "schedule":
            scheduled = iso_time(params.get("scheduled_time"))
            if not scheduled:
                raise MinopaError("scheduled_time is required when 'when' is 'schedule'.")
            fields["scheduledTime"] = scheduled
        elif when == "now":
            fields["scheduledTime"] = soon_iso()

        created = client.request(
            "POST", "/v1/posts", json={"workspaceIntegrationIds": [account_id], platform: fields}
        )
        post = created[0] if isinstance(created, list) and created else created
        if when == "now" and isinstance(post, dict) and post.get("id"):
            post = client.request("POST", f"/v1/posts/{post['id']}/publish")
        return post
