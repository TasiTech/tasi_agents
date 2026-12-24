from pydantic.v1  import Field, BaseModel
from typing import  Any, Sequence, List, Optional, Union
from abc import ABC, abstractmethod

class Chunk(BaseModel):
    """Class for storing a piece of text and associated metadata."""

    content: str
    metadata: dict = Field(default_factory=dict)
    """Arbitrary metadata about the page content (e.g., source, relationships to other
        documents, etc.).
    """




