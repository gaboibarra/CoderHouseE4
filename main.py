"""CLI para recuperación híbrida y RAG grounded opcional con OpenAI/Anthropic."""
from __future__ import annotations

import argparse
import asyncio
import logging

from rag import get_rag_response
from retriever import RAGSystem


async def main():
    parser = argparse.ArgumentParser(description="RAG híbrido: Pinecone + BM25")
    parser.add_argument("--question", default="¿Qué medidas evitan exponer las claves API?")
    parser.add_argument("--provider", choices=["openai", "anthropic"], default="openai")
    parser.add_argument("--retrieve-only", action="store_true",
                        help="Mostrar top-5 sin llamar al modelo generativo")
    args = parser.parse_args()

    system = RAGSystem()
    if args.retrieve_only:
        docs = await system.retrieve(args.question)
        for i, doc in enumerate(docs, 1):
            print(f"{i}. {doc.metadata['source']} | "
                  f"categoria={doc.metadata['categoria']} | "
                  f"chunk={doc.metadata['chunk_id']}")
            print("   " + doc.page_content[:180].replace("\n", " ") + "...")
        return

    response = await get_rag_response(args.question, system, args.provider)
    print(response.model_dump_json(indent=2))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    asyncio.run(main())
