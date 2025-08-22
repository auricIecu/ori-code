from typing import Any, Dict, List, Optional, Union
from pathlib import Path
from fastapi import UploadFile
import aiofiles
import httpx


class HTTPXClient:
    """
    Cliente HTTP usando HTTPX (recomendado para FastAPI)
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: float = 30.0,
        headers: Optional[Dict[str, str]] = None,
    ):
        self.base_url = base_url
        self.timeout = timeout
        self.default_headers = headers or {}
        self.client: Optional[httpx.AsyncClient] = None
        self._initialized = False

    async def initialize(self):
        """Inicializa el cliente HTTP"""
        if self._initialized:
            return

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=httpx.Timeout(self.timeout),
            headers=self.default_headers,
            limits=httpx.Limits(max_keepalive_connections=20, max_connections=100),
        )
        self._initialized = True
        

    async def close(self):
        """Cierra el cliente HTTP"""
        if self.client:
            await self.client.aclose()
            self._initialized = False
            print("HTTPX Client closed")

    async def get_json(
        self,
        url: str,
        params: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Realiza una petición GET y retorna JSON
        """
        if not self._initialized:
            await self.initialize()

        try:
            merged_headers = {**self.default_headers, **(headers or {})}

            response = await self.client.get(
                url=url, params=params, headers=merged_headers
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            print(f"Request error: {str(e)}")
            raise

    async def post_json(
        self,
        url: str,
        data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Realiza una petición POST con JSON y retorna JSON
        """
        if not self._initialized:
            await self.initialize()

        try:
            merged_headers = {
                "Content-Type": "application/json",
                **self.default_headers,
                **(headers or {}),
            }

            response = await self.client.post(
                url=url, json=data, headers=merged_headers
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            print(f"Request error: {str(e)}")
            raise

    async def post_file(
        self,
        url: str,
        file_path: Union[str, Path, UploadFile],
        field_name: str = "file",
        additional_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Realiza una petición POST con archivo
        """
        if not self._initialized:
            await self.initialize()

        try:
            merged_headers = {**self.default_headers, **(headers or {})}
            # No incluir Content-Type para multipart, httpx lo maneja automáticamente
            merged_headers.pop("Content-Type", None)

            files = {}
            data = additional_data or {}

            if isinstance(file_path, UploadFile):
                # FastAPI UploadFile
                content = await file_path.read()
                files[field_name] = (
                    file_path.filename,
                    content,
                    file_path.content_type,
                )
            else:
                # Archivo desde disco
                file_path = Path(file_path)
                async with aiofiles.open(file_path, "rb") as f:
                    content = await f.read()
                files[field_name] = (file_path.name, content)

            response = await self.client.post(
                url=url, files=files, data=data, headers=merged_headers
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            print(f"Request error: {str(e)}")
            raise

    async def post_multiple_files(
        self,
        url: str,
        files: List[Union[str, Path, UploadFile]],
        field_name: str = "files",
        additional_data: Optional[Dict[str, Any]] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Dict[str, Any]:
        """
        Realiza una petición POST con múltiples archivos
        """
        if not self._initialized:
            await self.initialize()

        try:
            merged_headers = {**self.default_headers, **(headers or {})}
            merged_headers.pop("Content-Type", None)

            files_data = []

            for file_item in files:
                if isinstance(file_item, UploadFile):
                    content = await file_item.read()
                    files_data.append(
                        (
                            field_name,
                            (file_item.filename, content, file_item.content_type),
                        )
                    )
                else:
                    file_path = Path(file_item)
                    async with aiofiles.open(file_path, "rb") as f:
                        content = await f.read()
                    files_data.append((field_name, (file_path.name, content)))

            response = await self.client.post(
                url=url,
                files=files_data,
                data=additional_data or {},
                headers=merged_headers,
            )
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            print(f"HTTP error {e.response.status_code}: {e.response.text}")
            raise
        except Exception as e:
            print(f"Request error: {str(e)}")
            raise
