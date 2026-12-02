"""Recuperación híbrida: BM25 local + vectores Pinecone en Serverless.

La fusión se realiza con EnsembleRetriever (reciprocal rank fusion).
BM25 usa el MISMO corpus y chunks que se insertaron en Pinecone.
"""
from __future__ import annotations

import logging
from langchain_classic.retrievers import EnsembleRetriever
from langchain_community.retrievers import BM25Retriever
from langchain_pinecone import PineconeVectorStore
from langchain_core.documents import Document

from corpus import read_documents, chunk_documents
from pinecone_setup import ensure_index
from settings import Settings, make_embeddings

log = logging.getLogger(__name__)


def make_bm25(chunks: list[Document], k: int) -> BM25Retriever:
    """BM25 es léxico: ayuda con HTTP 429, JWT, nombres y códigos exactos."""
    bm25 = BM25Retriever.from_documents(
        chunks,
        preprocess_func=lambda text: text.lower().split(),
    )
    bm25.k = k
    return bm25


class RAGSystem:
    """Servicio que entrega 5 fragmentos, combinando léxico y semántico."""

    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings()
        if not 1 <= self.settings.top_k <= 5:
            raise ValueError("TOP_K debe estar entre 1 y 5 para esta entrega")
        self.chunks = chunk_documents(read_documents(), self.settings)
        index = ensure_index(self.settings, create=False)
        store = PineconeVectorStore(
            index=index,
            embedding=make_embeddings(self.settings),
            namespace=self.settings.namespace,
            text_key="text",
        )
        # Recuperar más candidatos por modalidad antes de fusionar y cortar.
        candidates = max(self.settings.top_k * 2, 10)
        semantic = store.as_retriever(search_kwargs={"k": candidates})
        lexical = make_bm25(self.chunks, k=candidates)
        self.retriever = EnsembleRetriever(
            retrievers=[semantic, lexical],
            weights=[0.6, 0.4],
            id_key="chunk_id",  # no duplicar el mismo chunk desde ambos métodos
        )

    async def retrieve(self, query: str) -> list[Document]:
        """Entrega hasta TOP_K fragmentos fusionados de forma asíncrona."""
        if not query.strip():
            raise ValueError("La consulta no puede estar vacía")
        docs = await self.retriever.ainvoke(query)
        unique = []
        seen = set()
        for doc in docs:
            cid = doc.metadata.get("chunk_id")
            if not cid:
                raise ValueError("Falta chunk_id en documentos recuperados")
            if cid not in seen:
                unique.append(doc)
                seen.add(cid)
            if len(unique) == self.settings.top_k:
                break
        log.info("Recuperados %s fragmentos (top_k=%s)", len(unique), self.settings.top_k)
        return unique
