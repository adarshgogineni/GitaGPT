from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional, Dict, Any

# Message Schemas
class MessageBase(BaseModel):
    question: str
    answer: str
    context_chunks: Optional[List[str]] = None

class MessageCreate(MessageBase):
    conversation_id: int

class MessageResponse(MessageBase):
    id: int
    conversation_id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Conversation Schemas
class ConversationBase(BaseModel):
    title: Optional[str] = None
    user_id: Optional[str] = None

class ConversationCreate(ConversationBase):
    pass

class ConversationResponse(ConversationBase):
    id: int
    created_at: datetime
    updated_at: datetime
    messages: List[MessageResponse] = []

    class Config:
        from_attributes = True

# Question Request (updated to optionally include conversation_id)
class QuestionRequest(BaseModel):
    question: str
    conversation_id: Optional[int] = None  # If None, creates new conversation
    max_context: int = 3

class SourceMetadata(BaseModel):
    chapter: Optional[str] = None
    verse: Optional[str] = None

class Source(BaseModel):
    text: str
    metadata: Optional[SourceMetadata] = None

class QuestionResponse(BaseModel):
    question: str
    answer: str
    context_chunks: List[str]  # Keep for backwards compatibility
    sources: List[Source]  # New field for frontend
    conversation_id: int
    message_id: int
