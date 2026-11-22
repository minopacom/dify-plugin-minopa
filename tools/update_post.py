from typing import Any

from tools import base
from tools.minopa_client import (
    MinopaClient,
    MinopaError,
    iso_time,
    platform_fields,
    set_caption,
    set_media,
    split_list,
)


class UpdatePostTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        post_id = (params.get("post_id") or "").strip()
        if not post_id:
            raise MinopaError("post_id is required.")
        post = client.request("GET", f"/v1/posts/{post_id}")
        account_id = ((post or {}).get("integration") or {}).get("id")
        if not account_id:
            raise MinopaError(
                "The social account of this post is no longer connected. Reconnect it in Minopa first."
            )
        platform = client.account_platform(account_id)

        fields = platform_fields(platform, params)
        set_caption(platform, fields, params.get("caption"))
        set_media(platform, fields, split_list(params.get("media_ids")), params.get("alt_text"))
        scheduled = iso_time(params.get("scheduled_time"))
        if scheduled:
            fields["scheduledTime"] = scheduled
        if not fields:
            raise MinopaError("Nothing to update: give at least one field to change.")
        return client.request("PUT", f"/v1/posts/{post_id}", json={platform: fields})
