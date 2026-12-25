import re
import json
import time
import argparse
from pathlib import Path
from pypdf import PdfReader
from dataclasses import asdict
from collections import defaultdict
from datetime import datetime, timezone
from dataclasses import dataclass, field

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

from app.core.config import settings
from app.agent.rag.vectorstore import create_vector_store

# MARKDOWN PROCESSING
def _heading_to_sentence(match: re.Match) -> str:
    """Convert Markdown headings into ordinary sentences."""
    """Turn '## Title' into 'Title.' without doubling an existing period."""

    title = match.group(1).strip()

    return (
        title
        if title.endswith((".", "!", "?"))
        else f"{title}."
    )

# DOCUMENT LOADER
class DocumentLoader:
    """Recursively loads TXT, Markdown, and PDF documents."""

    def __init__(self):
        self.skipped: list[str] = []

    def _load_file(self, path: Path) -> list[Document]:
        """Load an individual document."""

        extension = path.suffix.lower()

        # PDF
        if extension == ".pdf":

            reader = PdfReader(str(path))
            documents = []

            for page_number, page in enumerate(
                reader.pages,
                start=1,
            ):

                text = page.extract_text() or ""

                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": str(path),
                            "page": page_number,
                        },
                    )
                )

            return documents

        # TXT / Markdown
        text = path.read_text(encoding="utf-8-sig")

        if extension == ".md":

            text = re.sub(
                r"^#{1,6}\s+(.+?)\s*#*\s*$",
                _heading_to_sentence,
                text,
                flags=re.MULTILINE,
            )

        return [
            Document(
                page_content=text,
                metadata={"source": str(path)},
            )
        ]

    def load_dir(
        self,
        data_dir: str | Path,
    ) -> list[Document]:
        """Recursively load documents from a directory."""

        root = Path(data_dir)

        if not root.exists():
            raise FileNotFoundError(
                f"Data directory '{root}' does not exist."
            )

        if not root.is_dir():
            raise NotADirectoryError(
                f"'{root}' is not a directory."
            )

        self.skipped.clear()

        documents: list[Document] = []

        for path in sorted(root.rglob("*")):

            if not path.is_file():
                continue

            relative_path = str(path.relative_to(root))

            if path.suffix.lower() not in settings.SUPPORTED:
                self.skipped.append(relative_path)
                continue

            try:
                loaded_docs = self._load_file(path)
                has_content = False

                for doc in loaded_docs:

                    if not doc.page_content.strip():
                        continue

                    doc.metadata.update({
                        "source": relative_path,
                        "file_name": path.name,
                        "file_type": path.suffix.lower(),
                    })

                    documents.append(doc)
                    has_content = True

                if not has_content:
                    self.skipped.append(relative_path)

            except Exception as exc:

                print(f"! Could not read {relative_path}: {exc}")

                self.skipped.append(relative_path)

        return documents

# DOCUMENT CHUNKER
class Chunker:
    """Recursive character splitter (paragraph > line > sentence > word) with overlap."""

    def __init__(
        self,
        chunk_size: int = 800,
        chunk_overlap: int = 100,
    ):

        if chunk_size <= 0:
            raise ValueError(
                "chunk_size must be greater than zero."
            )

        if chunk_overlap < 0:
            raise ValueError(
                "chunk_overlap cannot be negative."
            )

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size."
            )

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=[
                "\n\n",
                "\n",
                ". ",
                "! ",
                "? ",
                " ",
                "",
            ],
            length_function=len,
            add_start_index=True,
        )

    def split(
        self,
        documents: list[Document],
    ) -> list[Document]:
        """Split documents into smaller chunks."""

        return self.splitter.split_documents(documents)

# INGESTION REPORT

@dataclass
class IngestionReport:

    documents_loaded: int = 0
    chunks_created: int = 0
    total_vectors: int = 0

    sources: list[str] = field(default_factory=list)
    skipped: list[str] = field(default_factory=list)

    elapsed_seconds: float = 0.0

# INGESTION PIPELINE
class IngestionPipeline:
    """Orchestrates document ingestion into the vector database."""

    def __init__(self):

        self.data_dir = settings.DATA_DIR

        self.loader = DocumentLoader()

        self.chunker = Chunker(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )

        self.embedding_model = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL_NAME
        )

        self.vector_store = create_vector_store(
            settings,
            self.embedding_model,
        )

    def _save_report(
        self,
        report: IngestionReport,
    ) -> Path:
        """Save ingestion report as JSON."""

        report_dir = settings.INGESTION_REPORT
        report_dir.mkdir(parents=True, exist_ok=True)

        report_path = report_dir / "ingestion_report.json"

        report_data = asdict(report)

        report_data["generated_at"] = (
            datetime.now(timezone.utc).isoformat()
        )

        with report_path.open("w", encoding="utf-8") as file:
            json.dump(
                report_data,
                file,
                indent=4,
                ensure_ascii=False,
            )

        print(f"\nReport saved: {report_path}")

        return report_path

    # Create deterministic chunk IDs
    def _create_chunks(
        self,
        documents: list[Document],
    ) -> list[Document]:

        split_docs = self.chunker.split(documents)

        chunks = []

        source_indices: dict[str, int] = defaultdict(int)

        for doc in split_docs:

            source = doc.metadata["source"]

            index = source_indices[source]

            chunk_id = f"{source}::{index}"

            chunk = Document(
                id=chunk_id,
                page_content=doc.page_content,
                metadata={
                    **doc.metadata,
                    "source": source,
                    "chunk_index": index,
                },
            )

            chunks.append(chunk)

            source_indices[source] += 1

        return chunks

    # Display document information
    def _display_documents(
        self,
        documents: list[Document],
    ) -> dict:

        source_summary = defaultdict(
            lambda: {
                "count": 0,
                "is_pdf": False,
            }
        )

        for doc in documents:

            source = doc.metadata["source"]

            source_summary[source]["count"] += 1

            source_summary[source]["is_pdf"] = (
                doc.metadata.get("file_type") == ".pdf"
            )

        print("\n" + "=" * 60)
        print(" DOCUMENT LOADING COMPLETED")
        print("=" * 60)

        print(f" Documents loaded: {len(documents)}")

        print("\nLoaded document sources:")
        print("-" * 60)

        for index, (source, info) in enumerate(
            source_summary.items(),
            start=1,
        ):

            if info["is_pdf"]:

                print(
                    f"{index:02d}. {source} "
                    f"(Total Pages: {info['count']})"
                )

            else:
                print(f"{index:02d}. {source}")

        if self.loader.skipped:

            print("\nSkipped files:")

            for name in self.loader.skipped:
                print(f"  - {name}")

        return source_summary

    # Main ingestion process
    def run(self) -> IngestionReport:

        start = time.time()

        # STEP 1: Load documents

        print("\nLoading documents...")

        documents = self.loader.load_dir(
            self.data_dir
        )

        if not documents:

            raise RuntimeError(
                f"No supported documents found in '{self.data_dir}'."
            )

        source_summary = self._display_documents(
            documents
        )

        # STEP 2: Split documents into chunks

        print("\nSplitting documents into chunks...")

        chunks = self._create_chunks(
            documents
        )

        if not chunks:

            raise RuntimeError(
                "No chunks were generated from the documents."
            )

        print("\n" + "=" * 60)
        print(" CHUNKING COMPLETED")
        print("=" * 60)

        print(f" Total chunks generated: {len(chunks)}")

        # STEP 3: Reset vector store

        print("\nResetting existing vector store...")

        if not hasattr(self.vector_store, "reset"):
            raise NotImplementedError(
                "Your vector store must implement reset()."
            )

        self.vector_store.reset()

        print(" Vector store reset completed.")

        # STEP 4: Insert new chunks

        print("\nAdding documents to vector store...")

        self.vector_store.add_documents(
            documents=chunks,
            ids=[
                chunk.id
                for chunk in chunks
            ],
        )

        # STEP 5: Count vectors

        total_vectors = self.vector_store.count()

        print("\n" + "=" * 60)
        print(" VECTOR STORAGE COMPLETED")
        print("=" * 60)

        print(
            f" Total vectors in database: {total_vectors}"
        )

        # STEP 6: Generate report

        elapsed = time.time() - start

        print("\n" + "=" * 60)
        print(" INGESTION COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print(f" Documents loaded : {len(documents)}")
        print(f" Chunks created   : {len(chunks)}")
        print(f" Total vectors    : {total_vectors}")
        print(f" Execution time   : {elapsed:.2f} seconds")

        report = IngestionReport(
            documents_loaded=len(documents),
            chunks_created=len(chunks),
            total_vectors=total_vectors,
            sources=list(source_summary.keys()),
            skipped=list(self.loader.skipped),
            elapsed_seconds=elapsed,
        )

        self._save_report(report)

        return report

def main() -> None:
    """Run the ingestion pipeline using application settings."""

    pipeline = IngestionPipeline()

    report = pipeline.run()

    print("\n" + "=" * 50)
    print(" INGESTION REPORT")
    print("=" * 50)

    print(f"Documents loaded : {report.documents_loaded}")
    print(f"Chunks created   : {report.chunks_created}")
    print(f"Total vectors    : {report.total_vectors}")
    print(f"Skipped files    : {len(report.skipped)}")
    print(f"Execution time   : {report.elapsed_seconds:.2f}s")

    print("=" * 50)


if __name__ == "__main__":
    main()