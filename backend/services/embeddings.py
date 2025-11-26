from typing import Dict

from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv
from functools import lru_cache
import numpy as np
import os


load_dotenv()


@lru_cache(maxsize=1)
def get_embeddings_model() -> HuggingFaceEmbeddings:
    model_name = os.getenv("MODEL_NAME")
    if not model_name:
        raise ValueError("MODEL_NAME is missing in .env")

    print(f"[embeddings] Loading model: {model_name}")

    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={'device': 'cpu'},
        encode_kwargs={'normalize_embeddings': False}
    )


def generate_embedding(text: str) -> list[float]:
    model = get_embeddings_model()
    return model.embed_query(text)


def process_chunks_and_generate_embeddings(chunks:list, document_id: int)->list[Dict[str, float]]:
    model = get_embeddings_model()

    results = []
    for chunk in chunks:
        vector = model.embed_query(chunk["content"])
        results.append({
            "chunk_id": chunk["id"],
            "embedding": vector,
            "document_id": document_id
        })

    return results


if __name__ == "__main__":
    def cos_sim(a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    v1 = generate_embedding("Aby mal zamestnanec nárok na dovolenku...")
    v2 = generate_embedding("Koľko musim odpracovat aby dostat dovolenku?")
    v3 = generate_embedding("Японские макаки живут в холодном климате.")

    print("similar:", cos_sim(v1, v2))
    print("different:", cos_sim(v2, v3))
