from typing import Any

from tools import base
from tools.minopa_client import MinopaClient


class ListSocialAccountsTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        accounts = client.request("GET", "/v1/social-accounts") or []
        return {"accounts": accounts, "count": len(accounts)}
