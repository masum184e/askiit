from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from app.core.config import settings
from app.agent.rag.vectorstore import create_vector_store


class OnnxMiniLMEmbeddings(Embeddings):
    """all-MiniLM-L6-v2 running locally on ONNX Runtime."""

    def __init__(self):
        self._model = ONNXMiniLM_L6_V2(
            preferred_providers=["CPUExecutionProvider"]
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [vector.tolist() for vector in self._model(texts)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([text])[0]


class Retriever:

    def __init__(self):
        self.embedding_model = OnnxMiniLMEmbeddings()
        self.vectorstore = create_vector_store(settings, self.embedding_model)

    def retrieve_k(self, query: str, retriever_k: int) -> list[tuple[Document, float]]:
        if retriever_k <= 0:
            return []

        return self.vectorstore.similarity_search_with_relevance_scores(
            query,
            k=retriever_k,
        )

    def retrieve(self, query: str) -> list[tuple[Document, float]]:
        return self.retrieve_k(query, settings.RETRIEVER_K)