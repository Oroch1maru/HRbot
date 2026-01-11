from langchain_text_splitters import RecursiveCharacterTextSplitter
import tiktoken
import os

TOKENIZER = os.getenv("TOKENIZER", "cl100k_base")
_encoding = tiktoken.get_encoding(TOKENIZER)


def generate_chunk_text(
    text: str,
    chunk_tokens: int = 500,
    overlap_tokens: int = 100
) -> list[str]:
    if not text or not text.strip():
        return []
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_tokens,
        chunk_overlap=overlap_tokens,
        length_function=lambda text: len(_encoding.encode(text)),
        separators=["\n\n", "\n", ". ", "! ", "? ", " ", ""],
        is_separator_regex=False
    )
    
    chunks = splitter.split_text(text)

    return [chunk.strip() for chunk in chunks if chunk.strip()]


if __name__ == "__main__":
    text = """
    HR Policy Document
    
    Section 1: Leave Policy
    Employees are entitled to 20 days of annual leave per year. Leave must be requested at least 2 weeks in advance through the HR portal. Unused leave can be carried over to the next year, up to a maximum of 5 days.
    
    Section 2: Remote Work
    Employees may work remotely up to 3 days per week with manager approval. Remote work arrangements must be documented and reviewed quarterly.
    
    Section 3: Benefits
    All full-time employees are eligible for health insurance, dental coverage, and a 401k matching program up to 6% of salary.
    """

    chunks = generate_chunk_text(text, chunk_tokens=200, overlap_tokens=50)

    for i, chunk in enumerate(chunks):
        token_count = len(_encoding.encode(chunk))
        print(f"Chunk {i + 1} ({token_count} tokens):\n{chunk}\n{'=' * 40}")
