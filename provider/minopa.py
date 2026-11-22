from typing import Any

from dify_plugin import ToolProvider
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

from tools.minopa_client import MinopaClient, MinopaError


class MinopaProvider(ToolProvider):
    def _validate_credentials(self, credentials: dict[str, Any]) -> None:
        if not credentials.get("api_key"):
            raise ToolProviderCredentialValidationError("Minopa API key is required.")
        try:
            MinopaClient(credentials).request("GET", "/v1/workspace")
        except MinopaError as e:
            raise ToolProviderCredentialValidationError(str(e)) from e
