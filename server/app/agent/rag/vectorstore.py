
from pathlib import Path
from typing import Any, Literal

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings


SearchType = Literal[
    "similarity",
    "relevance",
    "distance",
    "mmr",
]


class ChromaVectorStore:

    def __init__(
        self,
        persist_directory: str | Path,
        embedding_model: Embeddings,
        collection_name: str = "rag_documents",
        distance_metric: Literal["cosine", "l2", "ip"] = "cosine",
    ):

        if embedding_model is None:
            raise ValueError("Embedding model is required.")

        self.persist_directory = Path(persist_directory)
        self.persist_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.db = Chroma(
            collection_name=collection_name,
            embedding_function=embedding_model,
            persist_directory=str(self.persist_directory),
            collection_metadata={
                "hnsw:space": distance_metric,
            },
        )

    def get(self) -> Chroma:
        return self.db

    # Document Management
    def add_document(self, document: Document) -> None:

        if document.id is None:
            raise ValueError("Document ID is required.")

        self.db.add_documents(
            documents=[document],
            ids=[str(document.id)],
        )

    def add_documents(
        self,
        documents: list[Document],
    ) -> None:

        if not documents:
            return

        ids = [str(doc.id) if doc.id is not None else "" for doc in documents]

        if any(not doc_id for doc_id in ids):
            raise ValueError("All documents must have IDs.")

        if len(ids) != len(set(ids)):
            raise ValueError("Document IDs must be unique.")

        self.db.add_documents(
            documents=documents,
            ids=ids,
        )

    # Similarity Search
    def similarity_search(
        self,
        query: str,
        k: int = 5,
        filter: dict[str, Any] | None = None,
    ) -> list[Document]:

        return self.db.similarity_search(
            query=query,
            k=k,
            filter=filter,
        )

    def similarity_search_with_score(
        self,
        query: str,
        k: int = 5,
        filter: dict[str, Any] | None = None,
    ) -> list[tuple[Document, float]]:

        return self.db.similarity_search_with_score(
            query=query,
            k=k,
            filter=filter,
        )

    def similarity_search_with_relevance_scores(
        self,
        query: str,
        k: int = 5,
        filter: dict[str, Any] | None = None,
        score_threshold: float | None = None,
    ) -> list[tuple[Document, float]]:

        return self.db.similarity_search_with_relevance_scores(
            query=query,
            k=k,
            filter=filter,
            score_threshold=score_threshold,
        )

    # MMR Search
    def max_marginal_relevance_search(
        self,
        query: str,
        k: int = 5,
        fetch_k: int = 20,
        lambda_mult: float = 0.5,
        filter: dict[str, Any] | None = None,
    ) -> list[Document]:

        if not 0 <= lambda_mult <= 1:
            raise ValueError("lambda_mult must be between 0 and 1.")

        return self.db.max_marginal_relevance_search(
            query=query,
            k=k,
            fetch_k=fetch_k,
            lambda_mult=lambda_mult,
            filter=filter,
        )

    # Retriever
    def as_retriever(
        self,
        search_type: Literal[
            "similarity",
            "similarity_score_threshold",
            "mmr",
        ] = "similarity",
        search_kwargs: dict[str, Any] | None = None,
    ):

        return self.db.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs or {"k": 5},
        )

    # Unified Search
    def search(
        self,
        query: str,
        search_type: SearchType = "relevance",
        k: int = 5,
        filter: dict[str, Any] | None = None,
        score_threshold: float | None = None,
        fetch_k: int = 20,
        lambda_mult: float = 0.5,
    ) -> Any:

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if k <= 0:
            raise ValueError("k must be greater than zero.")

        if search_type == "similarity":
            return self.similarity_search(
                query, k, filter
            )

        if search_type == "relevance":
            return self.similarity_search_with_relevance_scores(
                query, k, filter, score_threshold
            )

        if search_type == "distance":
            return self.similarity_search_with_score(
                query, k, filter
            )

        if search_type == "mmr":
            if fetch_k < k:
                raise ValueError("fetch_k must be >= k.")

            return self.max_marginal_relevance_search(
                query=query,
                k=k,
                fetch_k=fetch_k,
                lambda_mult=lambda_mult,
                filter=filter,
            )

        raise ValueError(
            f"Unsupported search type: {search_type}"
        )
