"""Real embeddings + Chroma. Run by hand: uv run python scripts/smoke_rag.py [folder]"""

import asyncio
import sys
from pathlib import Path

from analyzer.config import get_settings
from analyzer.retrieval import ChromaVectorStore, GoogleEmbedder, Retriever, collect_files, ingest

DEFAULT_FOLDER = Path("../data/eval_cases/case_01_ai_education")
QUERIES = [
    "personalised learning and student results",
    "worries about student data and privacy",
    "unequal access to technology in rural areas",
]


async def main() -> None:
    settings = get_settings()
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_FOLDER
    embedder = GoogleEmbedder(settings)
    store = ChromaVectorStore(settings.chroma_dir)
    run_id = "smoke"

    await store.delete_run(run_id)
    result = await ingest(
        run_id=run_id,
        paths=collect_files(folder),
        embedder=embedder,
        store=store,
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )
    for doc in result.documents:
        print(f"{doc.document_id}  {doc.file_name}  {doc.parse_status}  chunks={doc.num_chunks}")

    retriever = Retriever(embedder, store, settings.retrieval_top_k)
    for query in QUERIES:
        print(f"\nQUERY: {query}")
        for hit in await retriever.retrieve(run_id, query, top_k=3):
            preview = hit.chunk.text[:90].replace("\n", " ")
            print(f"  {hit.score:.3f}  {hit.chunk.chunk_id}  {preview}...")


if __name__ == "__main__":
    asyncio.run(main())
