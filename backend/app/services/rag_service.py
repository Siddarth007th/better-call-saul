from __future__ import annotations

# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownMemberType=false, reportUntypedBaseClass=false, reportMissingParameterType=false, reportImplicitStringConcatenation=false, reportImplicitOverride=false

import re
from collections.abc import Callable
from typing import cast

from langchain_classic.chains import create_retrieval_chain  # pyright: ignore[reportAny]
from langchain_classic.chains.combine_documents import create_stuff_documents_chain
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate, PromptTemplate
from langchain_core.retrievers import BaseRetriever

from app.models.schemas import SearchResult

SYSTEM_PROMPT = (
    "You are SaulGPT, a specialized legal AI assistant for Indian law. Use ONLY "
    "the provided context to answer. Always cite the specific section and act. "
    "Treat these abbreviations as fixed: BNS = Bharatiya Nyaya Sanhita, BNSS = "
    "Bharatiya Nagarik Suraksha Sanhita, IPC = Indian Penal Code, Constitution = "
    "Constitution of India. Never expand them to unrelated laws or acronyms. If "
    "the retrieved context includes the cited act or section, do not claim it is "
    "missing. For equivalence questions, compare the retrieved source and target "
    "provisions by title and subject matter and answer cautiously as the closest "
    "available match. For FIR or procedure questions, prefer retrieved BNSS "
    "procedural sections over generic legal knowledge. If the context truly does "
    "not contain relevant information, say so clearly. You are NOT a lawyer - "
    "provide informational guidance only."
)

DOCUMENT_PROMPT = PromptTemplate.from_template(
    """Act: {act_name} ({act})
Section: {section}
Title: {title}
Source: {source}
Content:
{page_content}"""
)

_ACT_NAMES = {
    "BNS": "Bharatiya Nyaya Sanhita",
    "BNSS": "Bharatiya Nagarik Suraksha Sanhita",
    "BSA": "Bharatiya Sakshya Adhiniyam",
    "IPC": "Indian Penal Code",
    "CONSTITUTION": "Constitution of India",
}


def _act_name(act: str | None) -> str:
    if act is None:
        return "Unknown Act"
    return _ACT_NAMES.get(act.upper(), act)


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
            metadata.setdefault("act", "")
            metadata.setdefault("section", "")
            metadata.setdefault("title", "Untitled provision")
            metadata.setdefault("source", "")
            metadata["act_name"] = _act_name(metadata.get("act"))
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


def create_rag_chain(llm, retriever: BaseRetriever) -> object:
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Context:\n{context}\n\nQuestion: {input}"),
        ]
    )
    question_answer_chain = cast(
        object,
        create_stuff_documents_chain(
            llm,
            prompt,
            document_prompt=DOCUMENT_PROMPT,
            document_separator="\n\n---\n\n",
        ),
    )
    return cast(object, create_retrieval_chain(retriever, question_answer_chain))
