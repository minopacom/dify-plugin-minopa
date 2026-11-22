from typing import Any

from tools import base
from tools.minopa_client import MinopaClient


class ListMediaTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        media_id = (params.get("media_id") or "").strip()
        if media_id:
            return client.request("GET", f"/v1/media/{media_id}")
        query = {"mimeType": params.get("mime_type") or None, "folderId": params.get("folder_id") or None}
        items = client.list_all("/v1/media", query, params.get("limit") or 20)
        return {"media": items, "count": len(items)}
