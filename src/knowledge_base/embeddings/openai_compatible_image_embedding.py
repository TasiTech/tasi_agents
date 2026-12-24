import base64
import mimetypes
from typing import Any, Dict, List

from .openai_compatible_client import OpenAICompatibleClient


class OpenAICompatibleImageEmbedding:
    def __init__(self, model_name: str, params: Dict[str, Any]):
        self.model_name = model_name
        self.params = dict(params or {})
        if not self.model_name:
            raise ValueError("image.model_name is required.")
        self._client = OpenAICompatibleClient(self.params, default_endpoint_path="embeddings")
        self._api_format = str(self.params.get("api_format") or self.params.get("input_format") or "").strip()

    @classmethod
    def from_config(cls, config: Dict[str, Any]) -> "OpenAICompatibleImageEmbedding":
        image_config = config.get("image", {}) or {}
        return cls(
            model_name=image_config.get("model_name", ""),
            params=image_config.get("params", {}) or {},
        )

    @classmethod
    def is_configured(cls, config: Dict[str, Any]) -> bool:
        image_config = config.get("image", {}) or {}
        params = image_config.get("params", {}) or {}
        return bool(image_config.get("model_name") and (params.get("base_url") or params.get("endpoint")))

    def embed_images(self, images: List[str | bytes]) -> List[List[float]]:
        if not images:
            return []

        if self._uses_dashscope_multimodal():
            body = self._client.request_body(
                self.model_name,
                {
                    "input": {
                        "contents": [self._dashscope_image_input(image) for image in images],
                    },
                    "parameters": self._dashscope_parameters(),
                },
            )
            return self._parse_dashscope_response(self._client.request(body), expected_count=len(images))

        if self._uses_vllm_v2_embed():
            body = self._client.request_body(
                self.model_name,
                {
                    "inputs": [self._vllm_image_input(image) for image in images],
                    "embedding_types": ["float"],
                },
            )
            return self._parse_vllm_v2_response(self._client.request(body), expected_count=len(images))

        body = self._client.request_body(
            self.model_name,
            {"input": [self._image_input(image) for image in images]},
        )
        return self._parse_response(self._client.request(body), expected_count=len(images))

    def embedding_dim(self, fallback: int = 2048) -> int:
        value = self.params.get("embedding_dim", fallback)
        return int(value)

    def _image_input(self, image: str | bytes) -> Dict[str, Any]:
        if isinstance(image, str) and (image.startswith("http://") or image.startswith("https://")):
            return {
                "type": "image_url",
                "image_url": {"url": image},
            }

        if isinstance(image, str):
            with open(image, "rb") as file_obj:
                image = file_obj.read()

        if isinstance(image, bytes):
            return {
                "type": "image_base64",
                "image_base64": base64.b64encode(image).decode("utf-8"),
            }

        raise ValueError(f"Unsupported image format: {type(image).__name__}")

    def _uses_vllm_v2_embed(self) -> bool:
        return self._api_format == "vllm_v2_embed" or self._client.endpoint.rstrip("/").endswith("/v2/embed")

    def _uses_dashscope_multimodal(self) -> bool:
        return self._api_format == "dashscope_multimodal" or self._client.endpoint.rstrip("/").endswith(
            "/multimodal-embedding"
        )

    def _dashscope_image_input(self, image: str | bytes) -> Dict[str, str]:
        if isinstance(image, str) and (
            image.startswith("http://") or image.startswith("https://") or image.startswith("data:image/")
        ):
            image_url = image
        else:
            if isinstance(image, str):
                mime_type = mimetypes.guess_type(image)[0] or "image/png"
                with open(image, "rb") as file_obj:
                    image = file_obj.read()
            else:
                mime_type = "image/png"
            image_url = f"data:{mime_type};base64,{base64.b64encode(image).decode('utf-8')}"
        return {"image": image_url}

    def _dashscope_parameters(self) -> Dict[str, Any]:
        parameters: Dict[str, Any] = {}
        dimension = self.params.get("dimension") or self.params.get("embedding_dim")
        if dimension:
            parameters["dimension"] = int(dimension)
        for key in ("output_type", "instruct", "enable_fusion", "res_level", "max_video_frames"):
            if key in self.params and self.params[key] is not None:
                parameters[key] = self.params[key]
        return parameters

    def _vllm_image_input(self, image: str | bytes) -> Dict[str, Any]:
        if isinstance(image, str) and (
            image.startswith("http://") or image.startswith("https://") or image.startswith("data:image/")
        ):
            image_url = image
        else:
            if isinstance(image, str):
                mime_type = mimetypes.guess_type(image)[0] or "image/png"
                with open(image, "rb") as file_obj:
                    image = file_obj.read()
            else:
                mime_type = "image/png"
            image_url = f"data:{mime_type};base64,{base64.b64encode(image).decode('utf-8')}"

        return {
            "content": [
                {
                    "type": "image_url",
                    "image_url": {"url": image_url},
                }
            ]
        }

    def _parse_response(self, payload: Any, expected_count: int) -> List[List[float]]:
        if not isinstance(payload, dict) or not isinstance(payload.get("data"), list):
            raise ValueError("OpenAI-compatible image embeddings response must contain a data list.")

        data = sorted(payload["data"], key=lambda item: item.get("index", 0))
        embeddings = [item.get("embedding") for item in data]
        if len(embeddings) != expected_count or any(not isinstance(item, list) for item in embeddings):
            raise ValueError("OpenAI-compatible image embeddings response size does not match request input.")
        return embeddings

    def _parse_vllm_v2_response(self, payload: Any, expected_count: int) -> List[List[float]]:
        embeddings = payload.get("embeddings") if isinstance(payload, dict) else None
        if isinstance(embeddings, dict):
            embeddings = embeddings.get("float")
        if len(embeddings or []) != expected_count or any(not isinstance(item, list) for item in embeddings or []):
            raise ValueError("vLLM /v2/embed image response size does not match request input.")
        return embeddings

    def _parse_dashscope_response(self, payload: Any, expected_count: int) -> List[List[float]]:
        output = payload.get("output") if isinstance(payload, dict) else None
        embeddings = output.get("embeddings") if isinstance(output, dict) else None
        if not isinstance(embeddings, list):
            raise ValueError("DashScope multimodal embedding response must contain output.embeddings.")

        data = sorted(embeddings, key=lambda item: item.get("index", 0))
        vectors = [item.get("embedding") for item in data]
        if len(vectors) != expected_count or any(not isinstance(item, list) for item in vectors):
            raise ValueError("DashScope multimodal embedding response size does not match request input.")
        return vectors
