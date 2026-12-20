from collections.abc import Sequence

from analyzer.retrieval.embeddings import Embedder
from analyzer.retrieval.vectorstore import ScoredChunk, VectorStore


class Retriever:
    def __init__(self, embedder: Embedder, store: VectorStore, top_k: int = 5) -> None:
        self._embedder = embedder
        self._store = store
        self._top_k = top_k

    async def retrieve(
        self, run_id: str, query: str, top_k: int | None = None
    ) -> list[ScoredChunk]:
        embedding = await self._embedder.embed_query(query)
        return await self._store.query(run_id, embedding, top_k or self._top_k)

    async def retrieve_many(
        self, run_id: str, queries: Sequence[str], top_k: int | None = None
    ) -> list[ScoredChunk]:
        """Run several queries. Each chunk appears once, with its best score."""
        best: dict[str, ScoredChunk] = {}
        for query in queries:
            for hit in await self.retrieve(run_id, query, top_k):
                known = best.get(hit.chunk.chunk_id)
                if known is None or hit.score > known.score:
                    best[hit.chunk.chunk_id] = hit
        return sorted(best.values(), key=lambda hit: hit.score, reverse=True)
