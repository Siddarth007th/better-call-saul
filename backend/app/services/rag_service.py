from __future__ import annotations

# pyright: reportMissingImports=false, reportUnknownVariableType=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownMemberType=false, reportUntypedBaseClass=false, reportMissingParameterType=false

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


def create_rag_chain(llm, retriever: BaseRetriever):
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", "Context:\n{context}\n\nQuestion: {input}"),
        ]
    )
    question_answer_chain = create_stuff_documents_chain(llm, prompt)
    return create_retrieval_chain(retriever, question_answer_chain)
