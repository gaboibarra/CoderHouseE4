"""Precision@k y Recall@k a nivel de fragmento, con relevancia binaria.

El golden set juzga documentos (source_id). Cada chunk hereda relevancia del
archivo de origen; así los 5 resultados se evalúan de manera consistente.
"""
from __future__ import annotations


def precision_recall_at_k(retrieved_ids: list[str], relevant_ids: set[str], k: int = 5):
    """IDs de documentos recuperados; denominator de Precision es k fijo.

    Para medir fragmentos del top-5, se permite repetir el ID de fuente en
    distintos chunks porque son resultados diferentes. No se repite un mismo
    chunk (eso lo evita el ensemble).
    """
    if k < 1:
        raise ValueError("k debe ser positivo")
    if not relevant_ids:
        raise ValueError("El golden set debe tener al menos una fuente relevante")
    top = retrieved_ids[:k]
    hit_count = sum(doc_id in relevant_ids for doc_id in top)
    # Recall de documento: fuentes relevantes únicas cubiertas al menos una vez.
    recall = len(set(top) & relevant_ids) / len(relevant_ids)
    precision = hit_count / k
    return round(precision, 4), round(recall, 4)


def summarize(rows: list[dict]) -> dict:
    if not rows:
        raise ValueError("La evaluación necesita casos")
    return {
        "casos": len(rows),
        "precision_at_5_macro": round(sum(r["precision_at_5"] for r in rows) / len(rows), 4),
        "recall_at_5_macro": round(sum(r["recall_at_5"] for r in rows) / len(rows), 4),
    }
