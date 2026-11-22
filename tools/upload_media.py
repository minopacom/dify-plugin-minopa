from typing import Any

from tools import base
from tools.minopa_client import MinopaClient, MinopaError

MAX_BYTES = 1024 * 1024 * 1024  # 1 GB


class UploadMediaTool(base.MinopaTool):
    def run(self, client: MinopaClient, params: dict[str, Any]) -> Any:
        file = params.get("file")
        if file is None:
            raise MinopaError("A file is required.")
        content: bytes = file.blob
        if not content:
            raise MinopaError("The file is empty.")
        if len(content) > MAX_BYTES:
            raise MinopaError("The file is larger than 1 GB.")
        file_name = params.get("file_name") or file.filename or "upload"
        mime_type = file.mime_type or "application/octet-stream"

        session = client.request(
            "POST",
            "/v1/media/uploads",
            json={
                "fileName": file_name,
                "mimeType": mime_type,
                "fileSize": len(content),
                **({"folderId": params["folder_id"]} if params.get("folder_id") else {}),
            },
        )
        upload_id = session["uploadId"]
        chunk_size = int(session["chunkSize"])
        for index in range(int(session["totalChunks"])):
            chunk = content[index * chunk_size : (index + 1) * chunk_size]
            client.request(
                "POST",
                f"/v1/media/uploads/{upload_id}/chunks",
                data={"chunkIndex": str(index)},
                files={"chunk": (file_name, chunk, mime_type)},
            )
        media = client.request("POST", f"/v1/media/uploads/{upload_id}/complete")
        if params.get("wait_until_processed", True) is not False:
            media = client.wait_for_media(media)
        return media
