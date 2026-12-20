import asyncio
import hashlib
import math
import re
from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any

from google import genai
from google.genai import errors, types

from analyzer.config import Settings, get_settings
from analyzer.retrieval.errors import EmbeddingError, RetrievalConfigError


class Embedder(ABC):
    """Turns text into vectors. Documents and queries are embedded differently."""

    @abstractmethod
    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]: ...

    @abstractmethod
    async def embed_query(self, text: str) -> list[float]: ...


_WORD_RE = re.compile(r"[a-z0-9]+")
_STOPWORDS = frozenset(
    {"the", "a", "an", "of", "and", "to", "in", "is", "are", "for", "on", "with"}
)


class FakeEmbedder(Embedder):
    """Deterministic bag-of-words embedder for tests. Same words -> similar vectors."""

    def __init__(self, dimensions: int = 128) -> None:
        self.dimensions = dimensions
        self.document_calls = 0  # how many times embed_documents was called
        self.query_calls = 0

    def _vector(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        for word in _WORD_RE.findall(text.lower()):
            if word in _STOPWORDS:
                continue
            index = int(hashlib.sha256(word.encode()).hexdigest(), 16) % self.dimensions
            vector[index] += 1.0
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0:
            vector[0] = 1.0  # avoid an all-zero vector
            return vector
        return [value / norm for value in vector]

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        self.document_calls += 1
        return [self._vector(text) for text in texts]

    async def embed_query(self, text: str) -> list[float]:
        self.query_calls += 1
        return self._vector(text)


_RETRY_CODES = {429, 500, 502, 503, 504}
_MAX_TRIES = 4


class GoogleEmbedder(Embedder):
    """Real embeddings from the Google Gemini API (google-genai SDK)."""

    def __init__(self, settings: Settings | None = None) -> None:
        settings = settings or get_settings()
        api_key = settings.google_api_key.get_secret_value()
        if not api_key:
            raise RetrievalConfigError("GOOGLE_API_KEY is empty. Add it to your .env file.")
        self._client = genai.Client(api_key=api_key)
        self._model = settings.embedding_model
        self._batch_size = settings.embedding_batch_size

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        vectors: list[list[float]] = []
        for start in range(0, len(texts), self._batch_size):
            batch = list(texts[start : start + self._batch_size])
            vectors.extend(await self._embed(batch, "RETRIEVAL_DOCUMENT"))
        return vectors

    async def embed_query(self, text: str) -> list[float]:
        return (await self._embed([text], "RETRIEVAL_QUERY"))[0]

    async def _embed(self, texts: list[str], task_type: str) -> list[list[float]]:
        contents: Any = texts  # the SDK type is a wide union; a list of str is valid
        config = types.EmbedContentConfig(task_type=task_type)
        for attempt in range(_MAX_TRIES):
            try:
                result = await self._client.aio.models.embed_content(
                    model=self._model, contents=contents, config=config
                )
            except errors.APIError as exc:
                if exc.code in _RETRY_CODES and attempt < _MAX_TRIES - 1:
                    await asyncio.sleep(2 ** (attempt + 1))  # 2s, 4s, 8s
                    continue
                raise EmbeddingError(f"Google embedding call failed: {exc}") from exc

            embeddings = result.embeddings or []
            if len(embeddings) != len(texts):
                raise EmbeddingError(f"Expected {len(texts)} embeddings but got {len(embeddings)}.")
            return [list(item.values or []) for item in embeddings]
        raise EmbeddingError("Embedding failed after all retries.")  # not reached in practice
