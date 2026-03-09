from __future__ import annotations

# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownMemberType=false, reportUntypedBaseClass=false, reportMissingParameterType=false

import re
from collections.abc import Callable

from langchain_classic.chains import create_retrieval_chain
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.retrievers import BaseRetriever

from app.models.schemas import SearchResult

SYSTEM_PROMPT = (
    "You are SaulGPT, a specialized legal AI assistant for Indian law. Use ONLY "
    "the provided context to answer. Always cite the specific section and act. "
    "If the context doesn't contain relevant information, say so clearly. You are "
    "NOT a lawyer — provide informational guidance only."
)


class LegalSearchRetriever(BaseRetriever):
    search_fn: Callable[[str, int, str | None], list[SearchResult]]
    k: int = 5
    min_score: float = 0.55

    def _get_relevant_documents(
        self, query: str, *, run_manager: object
    ) -> list[Document]:
        _ = run_manager
        results = self.search_fn(query, self.k, None)
        documents: list[Document] = []

        for result in results:
            if result.score < self.min_score:
                continue

            metadata = dict(result.metadata)
            metadata["score"] = result.score
            documents.append(Document(page_content=result.content, metadata=metadata))

        return documents


_LEGAL_REF_RE = re.compile(
    r"Section\s+\d+|Article\s+\d+|BNS|IPC|Constitution",
    re.IGNORECASE,
)

_LEGAL_QUERY_RE = re.compile(
    r"\b(?:law|section|act|court|legal|crime|punishment|bail|fir)\b",
    re.IGNORECASE,
)

_NO_REF_DISCLAIMER = (
    "\n\n*Note: This response could not find relevant statutory references. "
    "Please verify with official legal sources.*"
)


def maybe_append_disclaimer(answer: str, question: str) -> str | None:
    """Return the disclaimer suffix if the answer lacks statutory references
    and the question appears legal in nature.  Returns ``None`` otherwise."""
    if _LEGAL_REF_RE.search(answer):
        return None
    if not _LEGAL_QUERY_RE.search(question):
        return None
    return _NO_REF_DISCLAIMER


def create_rag_chain(llm, retriever: BaseRetriever):
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Context:\n{context}\n\nQuestion: {input}"),
        ]
    )
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, question_answer_chain)
