"""Configuración única de embeddings, índice, namespace y tamaño de chunks.

Centralizar estos valores evita un error muy habitual: indexar con un modelo y
consultar con otro, o escribir y buscar en distintos namespaces.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    index_name: str = os.getenv("INDEX_NAME", "coderhouse-e4-rag")
    namespace: str = os.getenv("PINECONE_NAMESPACE", "curso-e4")
    cloud: str = os.getenv("PINECONE_CLOUD", "aws")
    region: str = os.getenv("PINECONE_REGION", "us-east-1")
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
    dimension: int = int(os.getenv("EMBEDDING_DIMENSION", "1536"))
    chunk_tokens: int = 650
    overlap_tokens: int = 75
    top_k: int = int(os.getenv("TOP_K", "5"))


def require_env(*names: str) -> None:
    """Falla con un mensaje útil si falta una credencial necesaria."""
    missing = [name for name in names if not os.getenv(name)]
    if missing:
        raise RuntimeError("Faltan variables en .env: " + ", ".join(missing))


def make_embeddings(settings: Settings):
    """Mismo embedding para ingesta y consulta; 1536 dimensiones por defecto."""
    require_env("OPENAI_API_KEY")
    from langchain_openai import OpenAIEmbeddings
    return OpenAIEmbeddings(
        model=settings.embedding_model,
        dimensions=settings.dimension,
    )
