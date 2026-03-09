from __future__ import annotations

from importlib import import_module
from typing import Protocol, cast

from app.core.config import settings
from app.models.schemas import SearchResult


class EmbeddingVector(Protocol):
    def tolist(self) -> list[float]: ...


class EmbeddingModel(Protocol):
    def encode(
        self,
        sentences: str,
        *,
        normalize_embeddings: bool = False,
    ) -> EmbeddingVector: ...


class EmbeddingModelFactory(Protocol):
    def __call__(self, model_name: str) -> EmbeddingModel: ...


class CursorProtocol(Protocol):
    def __enter__(self) -> CursorProtocol: ...

    def __exit__(
        self, exc_type: object, exc_value: object, traceback: object
    ) -> None: ...

    def execute(
        self, query: str, params: tuple[object, ...] | None = None
    ) -> object: ...

    def fetchall(self) -> list[tuple[str, dict[str, object], float]]: ...


class ConnectionProtocol(Protocol):
    def cursor(self) -> CursorProtocol: ...

    def close(self) -> None: ...


class ConnectionFactory(Protocol):
    def __call__(self, dsn: str) -> ConnectionProtocol: ...


_model: EmbeddingModel | None = None


def _vector_literal(values: list[float]) -> str:
    return "[" + ",".join(f"{value:.8f}" for value in values) + "]"


def get_embedding_model() -> EmbeddingModel:
    global _model
    if _model is None:
        sentence_transformers = import_module("sentence_transformers")
        model_class = cast(
            EmbeddingModelFactory,
            getattr(sentence_transformers, "SentenceTransformer"),
        )
        _model = model_class(settings.EMBEDDING_MODEL)
    return _model


def embed_text(text: str) -> list[float]:
    model = get_embedding_model()
    return model.encode(text, normalize_embeddings=True).tolist()


def search_similar(
    query: str, top_k: int = 5, filter_act: str | None = None
) -> list[SearchResult]:
    embedding = _vector_literal(embed_text(query))
    psycopg2_module = import_module("psycopg2")
    connect = cast(ConnectionFactory, getattr(psycopg2_module, "connect"))
    conn = connect(settings.DATABASE_URL)
    try:
        with conn.cursor() as cur:
            if filter_act:
                cur.execute(
                    "SELECT content, metadata, 1 - (embedding <=> %s::vector) AS score "
                    "FROM legal_document_chunks WHERE metadata->>'act' = %s ORDER BY embedding <=> %s::vector LIMIT %s",
                    (embedding, filter_act, embedding, top_k),
                )
            else:
                cur.execute(
                    "SELECT content, metadata, 1 - (embedding <=> %s::vector) AS score FROM legal_document_chunks ORDER BY embedding <=> %s::vector LIMIT %s",
                    (embedding, embedding, top_k),
                )

            rows = cur.fetchall()

        return [
            SearchResult(content=row[0], metadata=row[1], score=float(row[2]))
            for row in rows
        ]
    finally:
        conn.close()
