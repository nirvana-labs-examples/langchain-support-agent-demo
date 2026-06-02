from typing import ClassVar, Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config: ClassVar[SettingsConfigDict] = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Qdrant (self-hosted via docker-compose.yml)
    qdrant_host: str = Field(default="localhost")
    qdrant_port: int = Field(default=6333)
    qdrant_collection_name: str = Field(default="support_docs")
    # When true, create collections with vectors + HNSW graph stored on disk
    # (mmap'd) instead of fully in RAM. Forces searches to hit the storage layer
    # so the retrieval benchmark actually measures disk I/O at any dataset size.
    qdrant_on_disk: bool = Field(default=True)
    # INT8 scalar quantization shrinks each vector 4× (float32 → int8). Required
    # for `inline_storage` and reduces page-cache pressure dramatically.
    qdrant_quantization_int8: bool = Field(default=True)
    # Co-locate quantized vectors inside the HNSW index file so a single mmap
    # read serves both the graph edge and the vector for rescoring — kills the
    # extra random seek that on-disk searches otherwise pay. Requires
    # `qdrant_quantization_int8=True`.
    qdrant_inline_storage: bool = Field(default=True)

    # Embedding model (HuggingFace, runs locally)
    embedding_model: str = Field(default="BAAI/bge-small-en-v1.5")
    embedding_dimensions: int = Field(default=384)

    # Chunking
    chunk_size: int = Field(default=512)
    chunk_overlap: int = Field(default=64)

    # Retrieval
    retriever_top_k: int = Field(default=5)

    # Dataset (determines data dir and Qdrant collection)
    dataset: Literal["small", "medium", "large"] = Field(default="medium")

    # LLM (used by app.ask / POST /ask)
    llm_provider: Literal["ollama", "openai"] = Field(default="ollama")
    ollama_model: str = Field(default="llama3.2:3b")
    ollama_base_url: str = Field(default="http://localhost:11434")
    openai_model: str = Field(default="gpt-4o-mini")
    openai_api_key: str | None = Field(default=None)


# Module-level singleton — all modules import from here
settings = Settings()
