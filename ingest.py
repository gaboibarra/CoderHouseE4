"""Ingesta reproducible en Pinecone Serverless con metadatos por fragmento.

Uso:
    python ingest.py            # no recalcula si no cambió nada
    python ingest.py --force    # sustituye SOLO el namespace elegido
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from langchain_pinecone import PineconeVectorStore
from corpus import read_documents, chunk_documents, corpus_hash
from pinecone_setup import ensure_index
from settings import ROOT, Settings, make_embeddings

log = logging.getLogger(__name__)


def ingest(force: bool = False) -> None:
    settings = Settings()
    sources = read_documents()
    chunks = chunk_documents(sources, settings)
    digest = corpus_hash(chunks, settings)
    log.info("Documentos=%s | chunks=%s | tokens=%s / solapamiento=%s",
             len(sources), len(chunks), settings.chunk_tokens, settings.overlap_tokens)

    index = ensure_index(settings)
    state_file = ROOT / ".rag_state" / f"{settings.index_name}_{settings.namespace}.json"
    if state_file.exists() and not force:
        saved = json.loads(state_file.read_text(encoding="utf-8"))
        if saved.get("digest") == digest:
            # No basta con confiar en archivo local: comprobamos que Pinecone
            # todavía tenga al menos un ID del corpus indexado.
            probe = index.fetch(ids=[chunks[0].metadata["chunk_id"]],
                                namespace=settings.namespace)
            if probe.vectors:
                log.info("Sin cambios: índice remoto presente. No se recalculan embeddings.")
                return
        raise RuntimeError(
            "Los documentos/configuración cambiaron o el índice no tiene los datos. "
            "Ejecutá python ingest.py --force para reconstruir este namespace."
        )

    # Si NO hay manifest, comprobamos si el namespace contiene vectores. No
    # arrasamos información remota preexistente por accidente.
    namespace_count = 0
    stats = index.describe_index_stats()
    namespaces = stats.namespaces or {}
    if settings.namespace in namespaces:
        namespace_count = int(namespaces[settings.namespace].vector_count)
    if namespace_count and not force:
        raise RuntimeError(
            f"Ya hay {namespace_count} vectores en el namespace {settings.namespace} "
            "y no hay un estado local válido. Usá --force SOLO si ese namespace es tuyo."
        )
    if force:
        log.warning("--force elimina todos los vectores del namespace '%s'.", settings.namespace)
        if namespace_count:
            index.delete(delete_all=True, namespace=settings.namespace)

    # PineconeVectorStore agrega el contenido original en metadata['text'].
    # No se necesita una segunda base para recuperar los textos.
    store = PineconeVectorStore(
        index=index,
        embedding=make_embeddings(settings),
        namespace=settings.namespace,
        text_key="text",
    )
    store.add_documents(chunks, ids=[d.metadata["chunk_id"] for d in chunks])

    state_file.parent.mkdir(exist_ok=True)
    state_file.write_text(json.dumps({
        "digest": digest, "chunks": len(chunks),
        "modelo": settings.embedding_model, "dimension": settings.dimension,
        "index": settings.index_name, "namespace": settings.namespace,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    log.info("Ingesta terminada: %s fragmentos en Pinecone (%s/%s)",
             len(chunks), settings.index_name, settings.namespace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Recrear SOLO este namespace")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    ingest(force=args.force)
