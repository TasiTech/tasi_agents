
import os
from typing import Any, Dict, Optional

import requests

from src.common import logger
from src.common.constants import EOS
from src.audio.audio_message import TtsInputMessage
from src.common.utils import emotion_to_chinese
from src.audio.base_tts_client import BaseTTSClient


class AliQwenTtsClient(BaseTTSClient):
    """
    阿里百炼 Qwen TTS 客户端（HTTP POST 同步接口）。
    调用 DashScope CosyVoice TTS 同步接口，将文本 POST 提交，
    获取二进制音频数据后通过 tts_callback 回调返回，并发送 EOS 信号。
    """

    def __init__(self, tts_config: Dict[str, Any], tts_callback=None):
        super().__init__(tts_config, tts_callback)
        self.config = tts_config or {}
        self.result_callback = tts_callback

        self.api_key = self.config.get("api_key") or os.getenv("DASHSCOPE_API_KEY")
        self.model = self.config.get("model", "qwen3-tts-flash")
        self.base_url = self.config.get(
            "base_url",
            "https://dashscope.aliyuncs.com/api/v1/services/audio/tts/",
        )
        self.voice = self.config.get("voice", "longxiaochun")
        self.audio_format = self.config.get("format") or self.config.get("aformat", "pcm")
        self.sample_rate = int(self.config.get("sample_rate", 16000))
        self.speed = float(self.config.get("speed", self.config.get("speech_rate", 1.0)))
        self.volume = float(self.config.get("volume", 50))
        self.pitch = float(self.config.get("pitch_rate", 1.0))
        self.timeout = int(self.config.get("timeout", 60))

        if not self.api_key:
            logger.warning("DashScope API 密钥缺失，AliQwenTtsClient 无法正常运行。")

        super().open()

    # ------------------------------------------------------------------
    # BaseTTSClient 抽象方法实现
    # ------------------------------------------------------------------

    def _process_tts_msg(self, tts_msg: TtsInputMessage):
        """将文本 POST 到 DashScope TTS 接口，获取音频字节并通过回调返回。"""
        text = (tts_msg.text or "").strip()
        if not text:
            return

        if not self.api_key:
            logger.error("AliQwenTtsClient: API 密钥未配置，跳过合成。")
            return
        logger.debug(f"AliQwenTtsClient 开始合成文本: {text[:50]}...")
        voice = tts_msg.voice or self.voice
        speed = tts_msg.speed if tts_msg.speed is not None else self.speed
        volume = tts_msg.volume if tts_msg.volume is not None else self.volume
        pitch = tts_msg.pitch if tts_msg.pitch is not None else self.pitch
        audio_format = tts_msg.format or self.audio_format

        # 根据语言自动切换音色
        if tts_msg.language and tts_msg.language.lower() == "cantonese":
            voice = "Kiki"  # 粤语音色

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-DashScope-DataInspection": "enable",
        }

        parameters: Dict[str, Any] = {
            "voice": voice,
            "volume": volume,
            "speech_rate": speed,
            "stream": False,
        }

        if "instruct" in self.model:
            instruction = "使用更自然的语音合成，适合对话场景。"
            if tts_msg.emotion:
                emotion_chinese = emotion_to_chinese(tts_msg.emotion)
                instruction = f"使用{emotion_chinese}的语气进行语音合成，适合对话场景。"
               
            parameters["optimize_instructions"] = True
            parameters["instruction"] = instruction
        
        payload: Dict[str, Any] = {
            "model": self.model,
            "input": {
                "text": text,
                **parameters,
            },
        }

        try:
            logger.info(
                f"AliQwenTtsClient POST 合成请求，payload {payload}"
            )
            response = requests.post(
                self.base_url,
                json=payload,
                headers=headers,
                timeout=self.timeout,
            )
            response.raise_for_status()

            content_type = response.headers.get("Content-Type", "")
            if "audio" in content_type or "octet-stream" in content_type:
                # 直接返回二进制音频
                audio_bytes = response.content
            else:
                # JSON 响应，尝试解析 base64 音频
                result = response.json()
                logger.info(f"AliQwenTtsClient 合成响应(JSON): {str(result)}")
                audio_bytes = self._extract_audio_bytes(result)

            if audio_bytes:
                logger.info(f"AliQwenTtsClient 合成成功，音频大小: {len(audio_bytes)} 字节")
                self._fire_callback(audio_bytes)
            elif not audio_bytes:
                logger.warning("AliQwenTtsClient: 未能从响应中提取音频数据。")

        except requests.exceptions.Timeout:
            logger.error("AliQwenTtsClient: 请求超时。")
        except requests.exceptions.HTTPError as e:
            logger.error(f"AliQwenTtsClient: HTTP 错误 {e.response.status_code}: {e.response.text}")
        except Exception as e:
            logger.error(f"AliQwenTtsClient: 合成请求异常: {e}")

    def _on_eos(self):
        """句子结束时通知回调层。"""
        self._fire_callback(EOS)

    # ------------------------------------------------------------------
    # 内部辅助方法
    # ------------------------------------------------------------------

    def _extract_audio_bytes(self, data: Dict[str, Any]) -> Optional[bytes]:
        """从 DashScope TTS JSON 响应中提取音频字节数据。
        
        支持以下响应结构：
        1. output.audio 为 base64 字符串
        2. output.audio 为对象，含 data（base64）字段
        3. output.audio 为对象，含 url 字段（从 URL 下载音频）
        """
        import base64

        if not isinstance(data, dict):
            return None

        output = data.get("output") or {}
        audio_field = output.get("audio")

        # 结构1: output.audio 为 base64 字符串
        if isinstance(audio_field, str) and audio_field:
            try:
                return base64.b64decode(audio_field)
            except Exception as e:
                logger.error(f"AliQwenTtsClient: Base64 解码失败: {e}")

        # 结构2/3: output.audio 为对象
        if isinstance(audio_field, dict):
            # 优先尝试 data 字段（base64）
            audio_b64 = audio_field.get("data")
            if audio_b64:
                try:
                    return base64.b64decode(audio_b64)
                except Exception as e:
                    logger.error(f"AliQwenTtsClient: Base64 解码失败: {e}")

            # 从 url 字段下载音频（WAV），解析为原始 PCM 数据后返回
            audio_url = audio_field.get("url")
            if audio_url:
                logger.info(f"AliQwenTtsClient: 从 URL 下载 WAV 音频: {audio_url}")
                try:
                    resp = requests.get(audio_url, timeout=self.timeout)
                    resp.raise_for_status()
                    return self._wav_bytes_to_pcm(resp.content)
                except requests.exceptions.Timeout:
                    logger.error("AliQwenTtsClient: 下载音频 URL 超时。")
                except requests.exceptions.HTTPError as e:
                    logger.error(f"AliQwenTtsClient: 下载音频 URL HTTP 错误 {e.response.status_code}: {e.response.text}")
                except Exception as e:
                    logger.error(f"AliQwenTtsClient: 下载音频 URL 失败: {e}")

        logger.warning(f"AliQwenTtsClient: 无法从响应中提取音频数据: {data}")
        return None

    def _wav_bytes_to_pcm(self, wav_bytes: bytes) -> Optional[bytes]:
        """将 WAV 格式字节解析为原始 PCM（16-bit little-endian）字节，并重采样到 self.sample_rate。"""
        import io
        import wave
        import numpy as np

        try:
            with wave.open(io.BytesIO(wav_bytes), "rb") as wf:
                n_channels = wf.getnchannels()
                sampwidth = wf.getsampwidth()
                framerate = wf.getframerate()
                n_frames = wf.getnframes()
                pcm_data = wf.readframes(n_frames)

            logger.info(
                f"AliQwenTtsClient: WAV 解析成功 - 声道: {n_channels}, "
                f"采样宽度: {sampwidth} 字节, 原始采样率: {framerate} Hz, "
                f"目标采样率: {self.sample_rate} Hz, 帧数: {n_frames}"
            )

            # 统一转为 int16
            dtype = np.int16 if sampwidth == 2 else (np.int32 if sampwidth == 4 else np.uint8)
            samples = np.frombuffer(pcm_data, dtype=dtype).astype(np.float32)

            # 重采样（仅在采样率不一致时执行）
            if framerate != self.sample_rate:
                samples = samples.reshape(-1, n_channels)
                target_len = int(round(len(samples) * self.sample_rate / framerate))
                resampled = np.zeros((target_len, n_channels), dtype=np.float32)
                x_old = np.linspace(0, 1, len(samples))
                x_new = np.linspace(0, 1, target_len)
                for ch in range(n_channels):
                    resampled[:, ch] = np.interp(x_new, x_old, samples[:, ch])
                samples = resampled.reshape(-1)
                logger.info(
                    f"AliQwenTtsClient: 重采样完成 {framerate} Hz -> {self.sample_rate} Hz, "
                    f"帧数: {len(samples) // n_channels}"
                )

            pcm_out = np.clip(samples, -32768, 32767).astype(np.int16).tobytes()
            logger.info(f"AliQwenTtsClient: PCM 输出大小: {len(pcm_out)} 字节")
            return pcm_out

        except wave.Error as e:
            logger.error(f"AliQwenTtsClient: WAV 解析失败: {e}，将返回原始字节。")
            return wav_bytes
        except Exception as e:
            logger.error(f"AliQwenTtsClient: WAV 转 PCM 异常: {e}，将返回原始字节。")
            return wav_bytes
