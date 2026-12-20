import asyncio
import contextlib
import re
from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb
from chromadb.config import Settings as ChromaSettings

from analyzer.models import Chunk


@dataclass(frozen=True)
class ScoredChunk:
    chunk: Chunk
    score: float  # similarity: higher is better (1.0 = identical direction)


class VectorStore(ABC):
    @abstractmethod
    async def add_chunks(
        self, run_id: str, chunks: Sequence[Chunk], embeddings: Sequence[Sequence[float]]
    ) -> None: ...

    @abstractmethod
    async def query(
        self, run_id: str, embedding: Sequence[float], top_k: int
    ) -> list[ScoredChunk]: ...

    @abstractmethod
    async def get_chunk(self, run_id: str, chunk_id: str) -> Chunk | None: ...

    @abstractmethod
    async def delete_run(self, run_id: str) -> None: ...


def _metadata(chunk: Chunk) -> dict[str, str | int]:
    meta: dict[str, str | int] = {"document_id": chunk.document_id, "position": chunk.position}
    if chunk.page is not None:  # Chroma does not accept None values
        meta["page"] = chunk.page
    return meta


def _to_chunk(chunk_id: str, text: str, meta: dict[str, Any]) -> Chunk:
    return Chunk(
        chunk_id=chunk_id,
        document_id=str(meta["document_id"]),
        text=text,
        position=int(meta["position"]),
        page=int(meta["page"]) if "page" in meta else None,
    )


class ChromaVectorStore(VectorStore):
    """One Chroma collection per run, so runs never mix."""

    def __init__(self, path: Path) -> None:
        path.mkdir(parents=True, exist_ok=True)
        self._client = chromadb.PersistentClient(
            path=str(path), settings=ChromaSettings(anonymized_telemetry=False)
        )

    @staticmethod
    def collection_name(run_id: str) -> str:
        safe = re.sub(r"[^A-Za-z0-9_-]", "_", run_id).strip("_-")
        if not safe:
            raise ValueError("run_id has no usable characters")
        return f"run-{safe}"

    def _collection(self, run_id: str) -> Any:
        # Chroma's own type hints are very strict unions, so we use Any at this boundary.
        return self._client.get_or_create_collection(
            name=self.collection_name(run_id), metadata={"hnsw:space": "cosine"}
        )

    async def add_chunks(
        self, run_id: str, chunks: Sequence[Chunk], embeddings: Sequence[Sequence[float]]
    ) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have the same length")

        def _add() -> None:
            metadatas: list[Any] = [_metadata(chunk) for chunk in chunks]
            vectors: Any = [list(vector) for vector in embeddings]
            self._collection(run_id).add(
                ids=[chunk.chunk_id for chunk in chunks],
                embeddings=vectors,
                documents=[chunk.text for chunk in chunks],
                metadatas=metadatas,
            )

        await asyncio.to_thread(_add)

    async def query(self, run_id: str, embedding: Sequence[float], top_k: int) -> list[ScoredChunk]:
        def _query() -> list[ScoredChunk]:
            collection = self._collection(run_id)
            count = collection.count()
            if count == 0:
                return []
            result: Any = collection.query(
                query_embeddings=[list(embedding)], n_results=min(top_k, count)
            )
            return [
                ScoredChunk(chunk=_to_chunk(chunk_id, text, meta), score=1.0 - float(distance))
                for chunk_id, text, meta, distance in zip(
                    result["ids"][0],
                    result["documents"][0],
                    result["metadatas"][0],
                    result["distances"][0],
                    strict=True,
                )
            ]

        return await asyncio.to_thread(_query)

    async def get_chunk(self, run_id: str, chunk_id: str) -> Chunk | None:
        def _get() -> Chunk | None:
            result: Any = self._collection(run_id).get(ids=[chunk_id])
            if not result["ids"]:
                return None
            return _to_chunk(result["ids"][0], result["documents"][0], result["metadatas"][0])

        return await asyncio.to_thread(_get)

    async def delete_run(self, run_id: str) -> None:
        def _delete() -> None:
            # Deleting a collection that does not exist is fine for us.
            with contextlib.suppress(Exception):
                self._client.delete_collection(self.collection_name(run_id))

        await asyncio.to_thread(_delete)
