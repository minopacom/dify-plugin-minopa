"""Small client for the Minopa public REST API (https://developers.minopa.com)."""

import json
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlparse

import httpx

DEFAULT_BASE_URL = "https://api.minopa.com"
ALLOWED_HOST_SUFFIXES = ("minopa.com", "minopa.dev")
TIMEOUT = httpx.Timeout(30.0, connect=10.0)

# Platforms whose post fields take media as `media: [{ id }]` instead of `mediaIds`.
MEDIA_OBJECT_PLATFORMS = {"instagram", "threads", "pinterest"}

POST_TYPES = {
    "instagram": ["POST", "REEL", "STORY"],
    "tiktok": ["VIDEO", "PHOTO"],
    "threads": ["TEXT", "IMAGE", "VIDEO"],
    "facebookpage": ["TEXT", "PHOTO", "REEL", "STORY"],
    "x": ["TEXT", "IMAGE", "VIDEO"],
    "linkedin": ["TEXT", "IMAGE", "VIDEO", "ARTICLE"],
    "youtube": ["VIDEO", "SHORT"],
    "pinterest": ["IMAGE", "VIDEO"],
    "telegram": ["TEXT", "MEDIA"],
}


class MinopaError(Exception):
    """An API error with a message that is safe to show to the user and the model."""


def _base_url(credentials: dict[str, Any]) -> str:
    url = (credentials.get("base_url") or DEFAULT_BASE_URL).strip().rstrip("/")
    parsed = urlparse(url)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or not any(
        host == suffix or host.endswith("." + suffix) for suffix in ALLOWED_HOST_SUFFIXES
    ):
        raise MinopaError("API Base URL must be an https://*.minopa.com address.")
    return url


class MinopaClient:
    def __init__(self, credentials: dict[str, Any]):
        api_key = (credentials.get("api_key") or "").strip()
        if not api_key:
            raise MinopaError("Minopa API key is missing. Add it in the plugin credentials.")
        self._base_url = _base_url(credentials)
        self._headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}

    def request(
        self,
        method: str,
        path: str,
        *,
        json: Any = None,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
        files: dict[str, Any] | None = None,
        full: bool = False,
    ) -> Any:
        """Calls the API and returns the `data` part of the response (or the whole body with full=True)."""
        clean_params = {k: v for k, v in (params or {}).items() if v not in (None, "", [])}
        try:
            response = httpx.request(
                method,
                f"{self._base_url}{path}",
                headers=self._headers,
                json=json,
                params=clean_params,
                data=data,
                files=files,
                timeout=TIMEOUT,
            )
        except httpx.HTTPError as e:
            raise MinopaError(f"Could not reach the Minopa API: {type(e).__name__}") from e

        if response.status_code == 204 or not response.content:
            return None

        try:
            body = response.json()
        except ValueError:
            body = None

        if response.status_code >= 400:
            raise MinopaError(_error_message(response.status_code, body))

        if full:
            return body
        if isinstance(body, dict) and "data" in body:
            return body["data"]
        return body

    def list_all(self, path: str, params: dict[str, Any], limit: int) -> list[dict[str, Any]]:
        """Reads a paginated list (page/limit) up to `limit` items."""
        limit = max(1, min(int(limit or 20), 500))
        page_size = min(limit, 100)
        items: list[dict[str, Any]] = []
        page = 1
        while True:
            body = self.request("GET", path, params={**params, "page": page, "limit": page_size}, full=True)
            data = (body or {}).get("data") or []
            total = (body or {}).get("total")
            items.extend(data)
            if len(data) < page_size or len(items) >= limit or (total is not None and len(items) >= total):
                break
            page += 1
        return items[:limit]

    def account_platform(self, account_id: str) -> str:
        accounts = self.request("GET", "/v1/social-accounts") or []
        for account in accounts:
            if account.get("id") == account_id:
                return account.get("platform")
        raise MinopaError(
            f"Social account {account_id} is not connected to this workspace. "
            "Use the List Social Accounts tool to get valid account IDs."
        )

    def wait_for_media(self, media: dict[str, Any], attempts: int = 40, delay: float = 3.0) -> dict[str, Any]:
        for _ in range(attempts):
            if media.get("processingStatus") in ("PROCESSED", "FAILED"):
                break
            time.sleep(delay)
            media = self.request("GET", f"/v1/media/{media['id']}")
        return media


def _error_message(status: int, body: Any) -> str:
    if not isinstance(body, dict):
        return f"Minopa API error {status}"
    # Errors come as {error, code, details} or nested as {error: {message, code, ...}}.
    inner = body.get("error") if isinstance(body.get("error"), dict) else body
    message = inner.get("message") or inner.get("error") or "Request failed"
    if isinstance(message, list):
        message = "; ".join(str(m) for m in message)
    code = inner.get("code") or body.get("code")
    details = inner.get("details") or body.get("details")
    text = f"Minopa API error {status}"
    if code:
        text += f" ({code})"
    text += f": {message}"
    if details:
        text += f". Details: {json.dumps(details, ensure_ascii=False)[:1500]}"
    if code == "INSUFFICIENT_SCOPES":
        text += ". Edit the API key in Minopa (Developers, API Keys) and add the missing scope."
    return text


def split_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(v).strip() for v in value if str(v).strip()]
    return [part.strip() for part in str(value).split(",") if part.strip()]


def soon_iso() -> str:
    """A minute from now: publishing a draft schedules it just ahead, then promotes it."""
    return (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat().replace("+00:00", "Z")


def set_caption(platform: str, fields: dict[str, Any], caption: str | None) -> None:
    if not caption:
        return
    if platform == "youtube":
        fields["description"] = caption
    else:
        fields["caption"] = caption


def set_media(platform: str, fields: dict[str, Any], media_ids: list[str], alt_text: str | None = None) -> None:
    if not media_ids:
        return
    if platform in MEDIA_OBJECT_PLATFORMS:
        fields["media"] = [{"id": mid, **({"altText": alt_text} if alt_text else {})} for mid in media_ids]
    else:
        fields["mediaIds"] = media_ids


def platform_fields(platform: str, params: dict[str, Any]) -> dict[str, Any]:
    """Maps the optional tool parameters onto the platform's field names."""
    fields: dict[str, Any] = {}
    if params.get("title"):
        fields["title"] = params["title"]
    if params.get("link"):
        fields["linkAttachment" if platform == "threads" else "link"] = params["link"]
    if params.get("tags"):
        fields["tags"] = split_list(params["tags"])
    if params.get("board_id"):
        fields["boardId"] = params["board_id"]
    if params.get("privacy"):
        if platform == "tiktok":
            fields["privacyLevel"] = params["privacy"]
        elif platform == "youtube":
            fields["privacyStatus"] = params["privacy"]
    if platform == "youtube" and params.get("made_for_kids") is not None:
        fields["madeForKids"] = bool(params["made_for_kids"])
    extra = params.get("platform_fields")
    if extra:
        try:
            parsed = json.loads(extra) if isinstance(extra, str) else extra
        except ValueError as e:
            raise MinopaError("Extra platform fields must be a JSON object.") from e
        if not isinstance(parsed, dict):
            raise MinopaError("Extra platform fields must be a JSON object.")
        fields.update(parsed)
    return fields


def iso_time(value: str | None) -> str | None:
    """Validates an ISO 8601 date-time and returns it unchanged."""
    if not value:
        return None
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as e:
        raise MinopaError(
            "Scheduled time must be ISO 8601 with a time zone, for example 2026-12-01T09:00:00+01:00."
        ) from e
    return value
