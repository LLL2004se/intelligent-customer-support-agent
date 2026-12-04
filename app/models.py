from pydantic import BaseModel, Field
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    customer_id: str = Field(min_length=1, max_length=32)
    conversation_id: str = Field(min_length=1, max_length=128)
    message: str = Field(min_length=1, max_length=3000)

    @field_validator("customer_id", "conversation_id", "message")
    @classmethod
    def reject_blank_values(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("This field cannot be blank.")
        return value

    @field_validator("customer_id", "conversation_id")
    @classmethod
    def strip_identifiers(cls, value: str) -> str:
        return value.strip()


class ChatResponse(BaseModel):
    conversation_id: str
    reply: str
    intent: str
    status: str


class ApprovalDecision(BaseModel):
    decision: Literal["approve", "reject"]
