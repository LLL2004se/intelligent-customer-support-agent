from pydantic import BaseModel, Field
from typing import Literal

class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1)
    conversation_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=3000)

class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    intent: str
    status: str

class ApprovalDecision(BaseModel):
    decision: Literal["approve", "reject"]
