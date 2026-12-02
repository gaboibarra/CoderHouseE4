"""Golden Set de cinco consultas: calcula métricas reales del recuperador.

Ejecutar tras la ingesta: python evaluate.py
No llama al LLM; sí realiza embeddings de consultas y búsquedas a Pinecone.
"""
from __future__ import annotations

import asyncio
import json
import logging
from pathlib import Path

from metrics import precision_recall_at_k, summarize
from retriever import RAGSystem
from settings import ROOT

log = logging.getLogger(__name__)


async def evaluate():
    path = ROOT / "golden_set.json"
    cases = json.loads(path.read_text(encoding="utf-8"))
    system = RAGSystem()
    rows = []
    for i, item in enumerate(cases, 1):
        docs = await system.retrieve(item["pregunta"])
        retrieved_ids = [d.metadata["documento_id"] for d in docs]
        expected = set(item["documentos_relevantes"])
        precision, recall = precision_recall_at_k(retrieved_ids, expected, k=5)
        row = {
            "pregunta": item["pregunta"],
            "esperados": sorted(expected),
            "recuperados": retrieved_ids,
            "precision_at_5": precision,
            "recall_at_5": recall,
        }
        rows.append(row)
        print(f"\n[{i}/5] {item['pregunta']}")
        print(f"   Fuentes recuperadas: {retrieved_ids}")
        print(f"   Relevantes: {sorted(expected)}")
        print(f"   Precision@5={precision:.2f} | Recall@5={recall:.2f}")
    summary = summarize(rows)
    print("\n=== REPORTE GLOBAL ===")
    print(f"Preguntas: {summary['casos']}")
    print(f"Precision@5 promedio: {summary['precision_at_5_macro']:.3f}")
    print(f"Recall@5 promedio: {summary['recall_at_5_macro']:.3f}")
    result_file = ROOT / "results" / "evaluacion.json"
    result_file.parent.mkdir(exist_ok=True)
    result_file.write_text(json.dumps({"casos": rows, "resumen": summary},
                                      ensure_ascii=False, indent=2), encoding="utf-8")
    log.info("Reporte guardado en %s (excluido del repositorio)", result_file)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    asyncio.run(evaluate())
