from typing import Any

from tools import base
from tools.minopa_client import MinopaClient, MinopaError, soon_iso


class PublishPostTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        post_id = (params.get("post_id") or "").strip()
        if not post_id:
            raise MinopaError("post_id is required.")
        post = client.request("GET", f"/v1/posts/{post_id}")
        if post.get("status") in ("published", "publishing"):
            return post
        if post.get("status") == "draft":
            # A draft has no scheduled job yet: schedule it just ahead, then publish now.
            account_id = (post.get("integration") or {}).get("id")
            if not account_id:
                raise MinopaError(
                    "The social account of this post is no longer connected. Reconnect it in Minopa first."
                )
            platform = client.account_platform(account_id)
            client.request("PUT", f"/v1/posts/{post_id}", json={platform: {"scheduledTime": soon_iso()}})
        return client.request("POST", f"/v1/posts/{post_id}/publish")
