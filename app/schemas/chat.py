from pydantic import BaseModel, ConfigDict, Field


class ChatRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    message: str = Field(min_length=1)

class ChatResponse(BaseModel):
    reply: str
    ticket_id: int | None = None