import base64
from typing import Annotated, Any, AsyncIterator, Optional, Dict, List, Union
from pydantic import BaseModel, Field, field_validator

AttachmentId = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_-]{1,128}$")]

class Message(BaseModel):
    text: Optional[str] = None
    audio: Optional[Union[str, None]] = None
    image: Optional[Any] = None
    images: Optional[List[Any]] = None
    event: Optional[str] = None
    
class AppRequestMessage(BaseModel):
    """Represents a message in the app, which can be either text or audio."""
    user_id: str = ""
    session_id: str = ""
    response_type: str = "text"
    agent_name: str = "auto"
    queue_live_task: bool = False
    reasoning_enabled: Optional[bool] = None
    enable_reasoning: Optional[bool] = None
    thinking_enabled: Optional[bool] = None
    enable_thinking: Optional[bool] = None
    agent_args: Optional[Dict[str, Any]] = None
    message: Optional[Message] = None
    history: Optional[List[Dict[str, Any]]] = None  # For future use if needed
    attachment_ids: List[AttachmentId] = Field(default_factory=list, max_length=64)

    def merged_agent_args(self) -> Dict[str, Any]:
        args = dict(self.agent_args or {})
        for key in ("reasoning_enabled", "enable_reasoning", "thinking_enabled", "enable_thinking"):
            value = getattr(self, key, None)
            if value is not None and key not in args:
                args[key] = value
        return args

class ChunkMessage(BaseModel):
    chunk_type: str  # e.g., "intermediate_chunk" or "final_chunk"
    # Intermediate types: reasoning_content, tool_call, tool_result,
    # workflow_status, workflow_output, realtime_function_call.
    data_type: str  # Final chunks also use text, audio, event, etc.
    content: Any  # The actual content, can be text or base64-encoded audio
    time: str  # Timestamp of the message
    agent_name: Optional[str] = None  # Name of the agent that generated this chunk
    emotion: Optional[str] = None  # Emotion value if applicable


class AppResponseMessage(BaseModel):
    """Represents a response message from the app, which can be either text or audio."""
    user_id: str
    session_id: str
    agent_name: str
    chunk_message: ChunkMessage
