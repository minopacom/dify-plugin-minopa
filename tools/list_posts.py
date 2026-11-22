from typing import Any

from tools import base
from tools.minopa_client import MinopaClient


class ListPostsTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        query = {
            "status": params.get("status") or None,
            "connectionId": params.get("account_id") or None,
            "search": params.get("search") or None,
        }
        posts = client.list_all("/v1/posts", query, params.get("limit") or 20)
        return {"posts": posts, "count": len(posts)}
