# Decisions Log

Short notes on every open decision (report Section 27): what I chose and why.

Choose Python 3.12. Reason: it is stable and supported by all the libraries in this project. 3.13 probably works too, but 3.12 is the safer choice because some libraries (like Chroma) can be slow to support newest versions.

Choose mypy (strict mode with the Pydantic plugin). Reason: the Pydantic plugin gives better checking of your models, and mypy is the most common in the industry. (Pyright is a fine alternative: faster, and also strict. If you prefer it, use it, and log the reason.)

