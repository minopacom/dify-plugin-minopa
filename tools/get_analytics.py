from typing import Any

from tools import base
from tools.minopa_client import MinopaClient, MinopaError

ENDPOINTS = {
    "overview": "/v1/analytics/overview",
    "top_posts": "/v1/analytics/top-posts",
    "best_times": "/v1/analytics/best-times",
}


class GetAnalyticsTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        report = params.get("report") or "overview"
        if report == "post_metrics":
            post_id = (params.get("post_id") or "").strip()
            if not post_id:
                raise MinopaError("post_id is required for the post_metrics report.")
            return client.request("GET", f"/v1/posts/{post_id}/metrics")
        if report not in ENDPOINTS:
            raise MinopaError("report must be one of: overview, top_posts, best_times, post_metrics.")
        query = {
            "from": (params.get("from_date") or "")[:10] or None,
            "to": (params.get("to_date") or "")[:10] or None,
            "accountIds": params.get("account_ids") or None,
            "format": params.get("format") or None,
        }
        if report == "top_posts":
            query["sort"] = params.get("sort") or None
            query["limit"] = int(params.get("limit") or 10)
        result = client.request("GET", ENDPOINTS[report], params=query)
        return result if isinstance(result, dict) else {"items": result}
