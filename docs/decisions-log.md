# Decisions Log

Short notes on every open decision (report Section 27): what I chose and why.

Choose Python 3.12. Reason: it is stable and supported by all the libraries in this project. 3.13 probably works too, but 3.12 is the safer choice because some libraries (like Chroma) can be slow to support newest versions.

Choose mypy (strict mode with the Pydantic plugin). Reason: the Pydantic plugin gives better checking of your models, and mypy is the most common in the industry. (Pyright is a fine alternative: faster, and also strict. If you prefer it, use it, and log the reason.)

## Day 2: Ingestion and RAG

| Date | Decision | Choice | Reason |
|---|---|---|---|
| 2026-12-20 | Embedding model | `gemini-embedding-001` with task types | Simple and stable; the interface lets us swap it |
| 2026-12-20 | Document and chunk IDs | `doc1`, `doc1-0000` | Short IDs are easy for an LLM to copy exactly into citations |
| 2026-12-20 | Chunking | 800 characters, 150 overlap, split by paragraph then sentence, no chunk across pages | A starting value, tuned on Day 6; page numbers stay exact |
| 2026-12-20 | Vector store | Chroma in-process, one collection per run, cosine | No extra server; runs cannot mix |
| 2026-12-20 | Blocking libraries | `asyncio.to_thread` for Chroma and pypdf | Keeps the app async without async versions of these libraries |
| 2026-12-20 | Failed files | Reported in `SourceDocument`, not fatal | Graceful degradation; shown in Limitations later |
| 2026-12-20 | FakeEmbedder | Hashed bag of words | Tests can check real retrieval without network |
