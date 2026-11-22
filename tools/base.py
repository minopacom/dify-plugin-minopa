from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from tools.minopa_client import MinopaClient, MinopaError


class MinopaTool(Tool):
    """Base class: builds the client and turns API errors into readable messages."""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
        try:
            client = MinopaClient(self.runtime.credentials)
            result = self.run(client, tool_parameters)
        except MinopaError as e:
            yield self.create_text_message(str(e))
            return
        if isinstance(result, str):
            yield self.create_text_message(result)
        else:
            yield self.create_json_message(result if isinstance(result, dict) else {"items": result})

    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        raise NotImplementedError
