import sys
from pathlib import Path

from app.services.chat.nodes.rag_service import rag_service

# ingest.py is in app/services/chat/utils/, the PDFs are in app/services/chat/static/pdfs/
PDF_DIR = Path(__file__).resolve().parents[1] / "static" / "pdfs"

pdfs = [str(p) for p in PDF_DIR.glob("*.pdf")]
if not pdfs:
    sys.exit(f"No PDFs found in {PDF_DIR}")

print(f"Ingesting {len(pdfs)} PDF(s) from {PDF_DIR}")
print(rag_service.ingest_pdfs(pdfs))