from typing import Any

from tools import base
from tools.minopa_client import MinopaClient, MinopaError


class DeletePostTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        post_id = (params.get("post_id") or "").strip()
        if not post_id:
            raise MinopaError("post_id is required.")
        client.request("DELETE", f"/v1/posts/{post_id}")
        return {"deleted": True, "id": post_id}
