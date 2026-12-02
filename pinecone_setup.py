"""Crear/verificar Pinecone Serverless sin eliminar datos accidentalmente."""
from __future__ import annotations

import logging

from settings import Settings, require_env

log = logging.getLogger(__name__)


def pinecone_client():
    require_env("PINECONE_API_KEY")
    from pinecone import Pinecone
    return Pinecone()


def ensure_index(settings: Settings, create: bool = True):
    """Usa un índice vectorial *externo* con dimensión y métrica verificadas.

    Se utiliza la API clásica del SDK pinecone 7-9 (fijada en requirements).
    """
    from pinecone import ServerlessSpec

    pc = pinecone_client()
    names = set(pc.list_indexes().names())
    if settings.index_name not in names:
        if not create:
            raise RuntimeError(
                f"El índice {settings.index_name} no existe. Ejecutá python ingest.py"
            )
        log.info("Creando índice Serverless %s (%s/%s, dimensión %s)",
                 settings.index_name, settings.cloud, settings.region, settings.dimension)
        pc.create_index(
            name=settings.index_name,
            dimension=settings.dimension,
            metric="cosine",
            spec=ServerlessSpec(cloud=settings.cloud, region=settings.region),
            deletion_protection="disabled",
        )
    info = pc.describe_index(settings.index_name)
    if int(info.dimension) != settings.dimension:
        raise ValueError(
            f"Dimensión incompatible: índice={info.dimension}, "
            f"embedding={settings.dimension}. No se insertaron vectores."
        )
    if info.metric != "cosine":
        raise ValueError(f"Métrica incompatible: se esperaba cosine, se obtuvo {info.metric}")
    log.info("Índice validado: %s | dimensión=%s | namespace=%s",
             settings.index_name, settings.dimension, settings.namespace)
    return pc.Index(settings.index_name)
