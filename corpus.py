"""Lectura de Markdown y fragmentación determinista (igual para BM25 e ingesta)."""
from __future__ import annotations

import hashlib
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from settings import ROOT, Settings


def read_documents(folder: Path | None = None) -> list[Document]:
    """Cada archivo MD es un documento lógico con ID estable.

    `pagina=0` significa 'sin página física' porque Markdown no tiene páginas;
    si en el futuro se agregan PDFs, se asignará el número real.
    """
    folder = folder or ROOT / "data"
    paths = sorted(folder.glob("*.md"))
    if not paths:
        raise ValueError(f"No se encontraron archivos .md en {folder}")
    documents = []
    for path in paths:
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            raise ValueError(f"El archivo {path.name} está vacío")
        first_line = text.splitlines()[0]
        category = path.stem.split("_", 1)[-1]
        documents.append(Document(
            page_content=text,
            metadata={
                "source": path.name,
                "documento_id": path.stem,
                "categoria": category,
                "pagina": 0,
                "titulo": first_line.lstrip("# ").strip(),
            },
        ))
    return documents


def chunk_documents(documents: list[Document], settings: Settings) -> list[Document]:
    """Particiones de hasta 650 tokens con 75 de solapamiento.

    El último chunk puede ser más corto, y no debe rellenarse artificialmente.
    """
    import tiktoken

    encoding = tiktoken.get_encoding("cl100k_base")
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=settings.chunk_tokens,
        chunk_overlap=settings.overlap_tokens,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator=True,
    )
    chunks = splitter.split_documents(documents)
    for index, doc in enumerate(chunks):
        # El ID es estable para el mismo texto y origen; permite reindexar sin
        # crear duplicados y unir BM25/Pinecone por chunk_id en el ensemble.
        seed = f"{doc.metadata['documento_id']}:{doc.page_content}".encode("utf-8")
        doc.metadata["chunk_id"] = hashlib.sha256(seed).hexdigest()[:24]
        doc.metadata["tokens"] = len(encoding.encode(doc.page_content))
        if doc.metadata["tokens"] > settings.chunk_tokens:
            raise ValueError("El fragmentador superó el máximo de tokens")
    return chunks


def corpus_hash(chunks: list[Document], settings: Settings) -> str:
    """Huella de datos+config; cambios requieren reindexación explícita."""
    blob = "|".join(
        f"{d.metadata['chunk_id']}:{d.metadata['source']}" for d in chunks
    )
    blob += (f"|{settings.embedding_model}|{settings.dimension}|{settings.namespace}"
             f"|{settings.chunk_tokens}|{settings.overlap_tokens}")
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()
