import asyncio
import logging
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from analyzer.models import Chunk, ParseStatus, SourceDocument
from analyzer.retrieval.chunking import chunk_document
from analyzer.retrieval.embeddings import Embedder
from analyzer.retrieval.errors import IngestionError
from analyzer.retrieval.loaders import SUPPORTED_EXTENSIONS, load_file
from analyzer.retrieval.vectorstore import VectorStore

logger = logging.getLogger(__name__)


@dataclass
class IngestResult:
    documents: list[SourceDocument]  # one per file, including failed ones
    chunks: list[Chunk]  # all chunks that were stored (not kept in AnalysisState)


def collect_files(folder: Path) -> list[Path]:
    """All supported files in a folder, sorted by name. Other files are ignored."""
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


async def ingest(
    *,
    run_id: str,
    paths: Sequence[Path],
    embedder: Embedder,
    store: VectorStore,
    chunk_size: int = 800,
    chunk_overlap: int = 150,
) -> IngestResult:
    """Load, chunk, embed, and store the documents of one run."""
    documents: list[SourceDocument] = []
    all_chunks: list[Chunk] = []

    for index, path in enumerate(sorted(paths, key=lambda p: p.name), start=1):
        parsed = await asyncio.to_thread(load_file, path, f"doc{index}")
        chunks = chunk_document(parsed, chunk_size=chunk_size, overlap=chunk_overlap)
        documents.append(parsed.document.model_copy(update={"num_chunks": len(chunks)}))
        all_chunks.extend(chunks)
        if parsed.document.parse_status == ParseStatus.FAILED:
            logger.warning(
                "parse_failed run=%s file=%s reason=%s",
                run_id,
                path.name,
                parsed.document.parse_error,
            )

    if not all_chunks:
        reasons = "; ".join(
            f"{doc.file_name}: {doc.parse_error}"
            for doc in documents
            if doc.parse_status == ParseStatus.FAILED
        )
        raise IngestionError(f"No readable text in any document. {reasons}".strip())

    embeddings = await embedder.embed_documents([chunk.text for chunk in all_chunks])
    await store.add_chunks(run_id, all_chunks, embeddings)
    logger.info(
        "ingest_done run=%s documents=%d chunks=%d", run_id, len(documents), len(all_chunks)
    )
    return IngestResult(documents=documents, chunks=all_chunks)
