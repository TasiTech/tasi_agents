
import base64
import os
from typing import Any, Dict, Optional

import requests

from src.common import logger
from src.audio.base_asr_client import BaseASRClient
from src.audio.audio_message import AsrOutputMessage


class AliQwenAsrClient(BaseASRClient):
    """
    阿里百炼 Qwen ASR 客户端（HTTP POST 同步接口）。
    调用 DashScope Paraformer 同步识别接口，将音频字节 Base64 编码后 POST 提交，
    识别结果通过 asr_callback 回调返回。
    """

    def __init__(self, asr_config: Dict[str, Any], asr_callback=None):
        super().__init__(asr_config=asr_config, asr_callback=asr_callback)
        self.config = asr_config or {}
        self.result_callback = asr_callback

        self.api_key = self.config.get("api_key") or os.getenv("DASHSCOPE_API_KEY")
        self.model = self.config.get("model", "qwen3-asr-flash")
        self.base_url = self.config.get(
            "base_url",
            "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/",
        )
        self.audio_format = self.config.get("format") or self.config.get("audio_format") or self.config.get("aformat", "pcm")
        self.sample_rate = int(self.config.get("sample_rate", 16000))
        self.language = self.config.get("language", "auto")
        self.timeout = int(self.config.get("timeout", 30))

        if not self.api_key:
            logger.warning("DashScope API 密钥缺失，AliQwenAsrClient 无法正常运行。")

        super().open()

    # ------------------------------------------------------------------
    # BaseASRClient 抽象方法实现
    # ------------------------------------------------------------------

    def _process_audio(self, audio_data: bytes):
        """将音频数据 Base64 编码后 POST 到 DashScope ASR 接口，并回调识别结果。"""
        if not self.api_key:
            logger.error("AliQwenAsrClient: API 密钥未配置，跳过识别。")
            return

        audio_b64 = base64.b64encode(audio_data).decode("utf-8")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload: Dict[str, Any] = {
            "model": self.model,
            "input": {
                "audio": audio_b64,
            },
            "parameters": {
                "format": self.audio_format,
                "sample_rate": self.sample_rate,
            },
        }

        language = self._normalize_language(self.language)
        if language != "auto":
            payload["parameters"]["language_hints"] = [language]

        try:
            logger.info(
                f"AliQwenAsrClient POST 识别请求，音频大小: {len(audio_data)} 字节，模型: {self.model}"
            )
            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
            response.raise_for_status()
            result = response.json()
            logger.info(f"AliQwenAsrClient 识别响应: {result}")

            asr_msg = self._extract_asr_message(result)
            if asr_msg and self.result_callback:
                self.result_callback(asr_msg)
        except requests.exceptions.Timeout:
            logger.error("AliQwenAsrClient: 请求超时。")
        except requests.exceptions.HTTPError as e:
            logger.error(f"AliQwenAsrClient: HTTP 错误 {e.response.status_code}: {e.response.text}")
        except Exception as e:
            logger.error(f"AliQwenAsrClient: 识别请求异常: {e}")

    # ------------------------------------------------------------------
    # 内部辅助方法
    # ------------------------------------------------------------------

    def _extract_asr_message(self, data: Dict[str, Any]) -> Optional[AsrOutputMessage]:
        """从 DashScope ASR 响应中提取识别文本，构造 AsrOutputMessage。"""
        if not isinstance(data, dict):
            return None

        output = data.get("output") or {}

        # 兼容多种响应结构
        # 结构1: output.results[0].sentence.text
        results = output.get("results") or []
        if results and isinstance(results, list):
            sentences = []
            for item in results:
                sentence = item.get("sentence") or item
                text = sentence.get("text", "") if isinstance(sentence, dict) else ""
                if text:
                    sentences.append(text)
            full_text = "".join(sentences)
            if full_text:
                return AsrOutputMessage(
                    text=full_text,
                    language=data.get("language", "unknown"),
                    result_type="final",
                )

        # 结构2: output.sentence.text
        sentence = output.get("sentence") or {}
        text = sentence.get("text", "") if isinstance(sentence, dict) else output.get("text", "")
        if text:
            return AsrOutputMessage(
                text=text,
                language=data.get("language", "unknown"),
                result_type="final",
            )

        # 结构3: output.text（部分模型直接返回）
        text = output.get("text", "")
        if text:
            return AsrOutputMessage(text=text, language="unknown", result_type="final")

        logger.warning(f"AliQwenAsrClient: 无法从响应中提取识别文本: {data}")
        return None

    def _normalize_language(self, language: Optional[str]) -> str:
        if not language:
            return "auto"
        lang = language.lower().strip()
        mapping = {
            "zh": "zh",
            "中文": "zh",
            "chinese": "zh",
            "mandarin": "zh",
            "普通话": "zh",
            "en": "en",
            "english": "en",
            "ja": "ja",
            "japanese": "ja",
            "ko": "ko",
            "korean": "ko",
        }
        return mapping.get(lang, "auto")
