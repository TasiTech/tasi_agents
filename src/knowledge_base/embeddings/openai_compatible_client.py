import time
from typing import Any, Dict
from urllib.parse import urlparse

import requests

from src.common import logger
from src.common.model_logging import summarize_model_request


class OpenAICompatibleClient:
    CONNECTION_PARAM_KEYS = {
        "base_url",
        "endpoint",
        "url",
        "provider",
        "vendor",
        "api_key",
        "headers",
        "timeout",
        "max_retries",
        "retry_delay",
        "batch_size",
        "extra_body",
        "embedding_dim",
        "api_format",
        "input_format",
        "prompt",
        "dimension",
        "output_type",
        "instruct",
        "enable_fusion",
        "res_level",
        "max_video_frames",
    }

    def __init__(self, params: Dict[str, Any], *, default_endpoint_path: str):
        self.params = dict(params or {})
        self.default_endpoint_path = default_endpoint_path.strip("/")
        self.endpoint = self._resolve_endpoint()

    def request(self, body: Dict[str, Any]) -> Any:
        timeout = float(self.params.get("timeout", 60))
        max_retries = max(1, int(self.params.get("max_retries", 3)))
        retry_delay = float(self.params.get("retry_delay", 2))
        last_error = ""
        request_body = dict(body)
        retried_without_dimensions = False

        for attempt in range(1, max_retries + 1):
            try:
                request_started_at = time.monotonic()
                logger.info(
                    "Starting OpenAI-compatible request endpoint=%s model=%s attempt=%s/%s timeout=%s request_params=%s",
                    self.endpoint,
                    request_body.get("model", ""),
                    attempt,
                    max_retries,
                    timeout,
                    summarize_model_request(request_body),
                )
                response = requests.post(
                    self.endpoint,
                    json=request_body,
                    headers=self._headers(),
                    timeout=timeout,
                )
                logger.info(
                    "OpenAI-compatible response received endpoint=%s model=%s status=%s elapsed=%.2fs",
                    self.endpoint,
                    request_body.get("model", ""),
                    response.status_code,
                    time.monotonic() - request_started_at,
                )
                if response.status_code == 200:
                    return response.json()
            except Exception as exc:
                last_error = str(exc)
                logger.error(
                    "OpenAI-compatible request error attempt=%s/%s endpoint=%s error=%s",
                    attempt,
                    max_retries,
                    self.endpoint,
                    exc,
                )
            else:
                last_error = f"status={response.status_code}, response={response.text}"
                if (
                    not retried_without_dimensions
                    and response.status_code == 400
                    and "dimensions" in request_body
                    and self._should_retry_without_dimensions(response.text)
                ):
                    request_body = dict(request_body)
                    request_body.pop("dimensions", None)
                    retried_without_dimensions = True
                    logger.warning(
                        "OpenAI-compatible request rejected dimensions; retrying without dimensions endpoint=%s",
                        self.endpoint,
                    )
                    continue
                logger.error(
                    "OpenAI-compatible request failed attempt=%s/%s endpoint=%s %s",
                    attempt,
                    max_retries,
                    self.endpoint,
                    last_error,
                )
                # An unchanged request cannot recover from a validation or auth error.
                if 400 <= response.status_code < 500 and response.status_code not in {408, 409, 425, 429}:
                    break

            if attempt < max_retries:
                time.sleep(retry_delay)

        hint = self._context_length_hint(last_error)
        raise ValueError(
            f"OpenAI-compatible request failed after {attempt} attempts: "
            f"endpoint={self.endpoint}, model={request_body.get('model', '')}, {last_error}{hint}"
        )

    @staticmethod
    def _context_length_hint(error: str) -> str:
        text = error.lower()
        if not any(marker in text for marker in (
            "maximum model length",
            "maximum context length",
            "context_length_exceeded",
        )):
            return ""
        return (
            " Input exceeds the model server's context limit. For vLLM, increase "
            "--max-model-len in the failing service's startup configuration within "
            "the model and device limits, then restart that service; or shorten/split "
            "the input. For images, reduce image resolution or image count to lower "
            "visual token usage. Changing embedding dimensions or increasing retries "
            "does not increase the context limit."
        )

    def request_body(self, model_name: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        body = {"model": model_name, **payload}
        extra_body = self.params.get("extra_body")
        if isinstance(extra_body, dict):
            body.update(extra_body)

        for key, value in self.params.items():
            if key not in self.CONNECTION_PARAM_KEYS and self._include_request_param(key, value):
                body[key] = value
        return body

    @staticmethod
    def _include_request_param(key: str, value: Any) -> bool:
        if value is None or value == "":
            return False
        if key == "dimensions":
            try:
                return int(value) > 0
            except (TypeError, ValueError):
                return False
        return True

    @staticmethod
    def _should_retry_without_dimensions(response_text: str) -> bool:
        text = str(response_text or "").lower()
        return "dimensions" in text or "matryoshka" in text

    def _resolve_endpoint(self) -> str:
        endpoint = str(self.params.get("endpoint") or "").strip()
        if endpoint:
            return endpoint.rstrip("/")

        configured_url = str(self.params.get("base_url") or self.params.get("url") or "").strip()
        if not configured_url:
            raise ValueError(f"params.base_url is required for OpenAI-compatible {self.default_endpoint_path}.")

        base_url = configured_url.rstrip("/")
        if self._looks_like_endpoint(base_url):
            return base_url

        endpoint_suffix = f"/{self.default_endpoint_path}"
        if base_url.endswith(endpoint_suffix):
            return base_url
        if base_url.endswith("/v1"):
            return f"{base_url}{endpoint_suffix}"
        return f"{base_url}/v1/{self.default_endpoint_path}"

    def _looks_like_endpoint(self, url: str) -> bool:
        path = urlparse(url).path.rstrip("/")
        last_path_segment = path.rsplit("/", 1)[-1]
        endpoint_names = {self.default_endpoint_path}
        if self.default_endpoint_path == "rerank":
            endpoint_names.add("reranks")
        if last_path_segment in endpoint_names:
            return True
        if self.default_endpoint_path == "embeddings":
            return path.endswith("/v2/embed") or path.endswith("/multimodal-embedding")
        if self.default_endpoint_path == "chat/completions":
            return path.endswith("/chat/completions")
        return False

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json"}
        configured_headers = self.params.get("headers")
        if isinstance(configured_headers, dict):
            headers.update({str(key): str(value) for key, value in configured_headers.items()})

        api_key = str(self.params.get("api_key") or "").strip()
        if api_key and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {api_key}"
        return headers
