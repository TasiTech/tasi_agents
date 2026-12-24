from enum import Enum
from typing import Any, Optional, Dict, List
from pydantic import BaseModel



class AsrOutputMessage(BaseModel):
    result_type: str  # e.g., "partial", "final"
    text: str
    confidence: Optional[float] = None
    emotion: Optional[str] = None  # e.g., "happy", "sad", "neutral"
    language: Optional[str] = None  # e.g., "zh", "en"

class TtsInputMessage(BaseModel):
    text: str
    voice: Optional[str] = None
    speed: Optional[float] = None
    volume: Optional[float] = None
    pitch: Optional[float] = None
    format: Optional[str] = "pcm"  # e.g., "mp3
    emotion: Optional[str] = None  # e.g., "happy", "sad", "neutral"
    language: Optional[str] = None  # e.g.,


class TtsOutputMessage(BaseModel):
    audio_data: bytes
    format: str  # e.g., "mp3", "wav"
    sample_rate: int  # e.g., 16000
    duration: Optional[float] = None  # in seconds