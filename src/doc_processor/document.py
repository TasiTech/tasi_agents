from pydantic.v1  import Field, BaseModel
from typing import  List, Literal

class Document(BaseModel):
    """
    Class for storing a piece of text and associated metadata.
    """

    content: str
    type: Literal["Document"] = "Document"

    metadata: dict = Field(default_factory=dict)


    @classmethod
    def is_lc_serializable(cls) -> bool:
        """Return whether this class is serializable."""
        return True

    def __str__(self) -> str:
        if self.metadata:
            return f"content='{self.content}' metadata={self.metadata}"
        else:
            return f"content='{self.content}'"