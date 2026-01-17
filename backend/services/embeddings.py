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
        model_kwargs={'device': 'cpu', 'trust_remote_code': True},
        encode_kwargs={'normalize_embeddings': False}
    )


def test_generate_embedding(text: str) -> list[float]:
    model = get_embeddings_model()
    return model.embed_query(text)


def generate_embeddings(chunks:list)->list[float]:
    model = get_embeddings_model()

    results = []
    for chunk in chunks:
        vector = model.embed_query(chunk["content"])
        results.append(vector)

    return results


# Wrapper functions for database/vector operations that need Python lists
def generate_embedding_as_list(text: str) -> list[float]:
    """Wrapper that converts numpy array to Python list for pgvector compatibility"""
    embedding = test_generate_embedding(text)
    if hasattr(embedding, 'tolist'):
        embedding = embedding.tolist()
    return embedding


def generate_embeddings_as_list(chunks: list) -> list[list[float]]:
    """Wrapper that converts numpy arrays to Python lists for pgvector compatibility"""
    embeddings = generate_embeddings(chunks)
    results = []
    for vector in embeddings:
        if hasattr(vector, 'tolist'):
            vector = vector.tolist()
        results.append(vector)
    return results


if __name__ == "__main__":
    def cos_sim(a, b):
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    v1 = test_generate_embedding("Aby mal zamestnanec nárok na dovolenku...")
    v2 = test_generate_embedding("Koľko musim odpracovat aby dostat dovolenku?")
    v3 = test_generate_embedding("Японские макаки живут в холодном климате.")

    print("similar:", cos_sim(v1, v2))
    print("different:", cos_sim(v2, v3))
