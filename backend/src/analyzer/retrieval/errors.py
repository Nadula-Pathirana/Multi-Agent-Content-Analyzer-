class IngestionError(Exception):
    """Ingestion could not produce any usable chunks."""


class EmbeddingError(Exception):
    """An embedding call failed."""


class RetrievalConfigError(Exception):
    """Something is missing in the configuration (for example, an API key)."""
