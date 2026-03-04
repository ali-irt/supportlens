from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime

CategoryEnum = Literal["Billing", "Refund", "Account Access", "Cancellation", "General Inquiry"]


class TraceCreate(BaseModel):
    user_message: str
    bot_response: str
    response_time_ms: int
    timestamp: Optional[str] = None


class Trace(BaseModel):
    id: str
    user_message: str
    bot_response: str
    category: CategoryEnum
    timestamp: str
    response_time_ms: int


class CategoryStat(BaseModel):
    category: str
    count: int
    percentage: float


class Analytics(BaseModel):
    total_traces: int
    category_breakdown: list[CategoryStat]
    avg_response_time_ms: float


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str
    response_time_ms: int
