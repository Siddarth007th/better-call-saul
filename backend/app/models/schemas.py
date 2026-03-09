"""Pydantic schemas for SaulGPT API."""

from typing import Literal
from pydantic import BaseModel


class ChatMessage(BaseModel):
    """A single message in a chat conversation."""

    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    """Request body for chat endpoint."""

    messages: list[ChatMessage]


class SearchRequest(BaseModel):
    """Request body for search endpoint."""

    query: str
    top_k: int = 5
    filter_act: str | None = None  # "BNS", "IPC", "Constitution"


class SearchResult(BaseModel):
    """A single search result."""

    content: str
    metadata: dict
    score: float


class SearchResponse(BaseModel):
    """Response body for search endpoint."""

    results: list[SearchResult]
    query: str


class HealthResponse(BaseModel):
    """Response body for health check endpoint."""

    status: str
    ollama: bool
    pgvector: bool


class LegalDocumentChunk(BaseModel):
    """A chunk of a legal document."""

    content: str
    metadata: dict
