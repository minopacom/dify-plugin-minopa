from typing import Any

from tools import base
from tools.minopa_client import MinopaClient, MinopaError


class GetPostTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        post_id = (params.get("post_id") or "").strip()
        if not post_id:
            raise MinopaError("post_id is required.")
        return client.request("GET", f"/v1/posts/{post_id}")
