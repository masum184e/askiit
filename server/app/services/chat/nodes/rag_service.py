import asyncio
import os
import threading
from pathlib import Path
from textwrap import dedent

from langchain_community.document_loaders import PyPDFLoader
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.logger import get_logger
from app.services.chat.embedding_model import get_embedding_model
from app.services.chat.llm_model import model

log = get_logger(__name__)

# ---- Settings (edit here) ----
VECTOR_STORE_DIR = r"T:\project\askiit\server\app\services\chat\static\faiss_index"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4
RAG_MAX_DISTANCE = 1.0  # FAISS L2 distance: lower = more similar. Tune for your embedding model.
SNIPPET_LEN = 300
NOT_FOUND_MESSAGE = "I couldn't find that information in the available documents."

SYSTEM_PROMPT = dedent("""\
    You are a helpful assistant for Software Engineering students at the Institute of
    Information Technology (IIT), Noakhali Science and Technology University (NSTU).

    Answer the question using ONLY the provided context.
    If the answer cannot be found in the context, say the information is not available
    in the documents. Do not invent facts.
    Reply in the language the user writes in.
    Mention the source filename and page number when relevant.
""")

HUMAN_PROMPT = dedent("""\
    Context:
    {context}

    Question:
    {question}

    Answer:
""")


class RAGService:
    def __init__(self):
        self.embeddings = get_embedding_model()
        self.llm = model
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
        )
        self.vector_store = None
        self._lock = threading.Lock()
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", HUMAN_PROMPT),
        ])

    # ---------------- Ingestion (sync, run via to_thread) ----------------

    def load_pdf(self, pdf_path: str):
        return PyPDFLoader(pdf_path).load()

    def load_multiple_pdfs(self, pdf_paths: list[str]):
        documents = []
        for path in pdf_paths:
            documents.extend(self.load_pdf(path))
        return documents

    def split_documents(self, documents):
        return self.text_splitter.split_documents(documents)

    def _remove_sources(self, source_names: set[str]):
        """Delete existing chunks from the same files so re-uploads don't duplicate."""
        if self.vector_store is None:
            return
        docstore = self.vector_store.docstore._dict
        ids = [
            doc_id
            for doc_id, doc in docstore.items()
            if Path(doc.metadata.get("source", "")).name in source_names
        ]
        if ids:
            self.vector_store.delete(ids)

    def add_documents(self, chunks):
        if not chunks:
            raise ValueError("No document chunks provided.")

        with self._lock:
            self._remove_sources(
                {Path(c.metadata.get("source", "")).name for c in chunks}
            )
            if self.vector_store is None:
                self.vector_store = FAISS.from_documents(chunks, self.embeddings)
            else:
                self.vector_store.add_documents(chunks)
            self._save()
        return len(chunks)

    def ingest_pdfs(self, pdf_paths: list[str]):
        documents = self.load_multiple_pdfs(pdf_paths)
        chunks = self.split_documents(documents)
        if not chunks:
            raise ValueError("No text could be extracted from the PDFs.")
        self.add_documents(chunks)
        return {
            "documents_loaded": len(pdf_paths),
            "pages_loaded": len(documents),
            "chunks_created": len(chunks),
        }

    async def ingest_pdfs_async(self, pdf_paths: list[str]):
        return await asyncio.to_thread(self.ingest_pdfs, pdf_paths)

    # ---------------- Persistence ----------------

    def _save(self):
        os.makedirs(VECTOR_STORE_DIR, exist_ok=True)
        self.vector_store.save_local(VECTOR_STORE_DIR)

    def load_vector_store(self) -> bool:
        if not os.path.exists(os.path.join(VECTOR_STORE_DIR, "index.faiss")):
            log.warning("rag | no saved index at %s", VECTOR_STORE_DIR)
            return False
        self.vector_store = FAISS.load_local(
            VECTOR_STORE_DIR,
            self.embeddings,
            allow_dangerous_deserialization=True,  # safe: you created this file
        )
        log.info("rag | index loaded")
        return True

    # ---------------- Query (async) ----------------

    async def retrieve_documents(self, question: str, k: int = TOP_K):
        if self.vector_store is None:
            raise ValueError("Vector store is not initialized.")
        results = await self.vector_store.asimilarity_search_with_score(question, k=k)
        return [doc for doc, score in results if score <= RAG_MAX_DISTANCE]

    async def ask_question(self, question: str, k: int = TOP_K):
        documents = await self.retrieve_documents(question, k)

        if not documents:
            return {"answer": NOT_FOUND_MESSAGE, "sources": []}

        context = "\n\n".join(
            f"Source: {Path(d.metadata.get('source', 'Unknown')).name}\n"
            f"Page: {(d.metadata.get('page') or 0) + 1}\n"
            f"Content:\n{d.page_content}"
            for d in documents
        )

        response = await (self.prompt | self.llm).ainvoke(
            {"context": context, "question": question}
        )

        sources = [
            {
                "source": Path(d.metadata.get("source", "Unknown")).name,
                "page": (d.metadata.get("page") or 0) + 1,  # 1-indexed for display
                "snippet": d.page_content[:SNIPPET_LEN],
            }
            for d in documents
        ]

        return {"answer": response.content, "sources": sources}


rag_service = RAGService()