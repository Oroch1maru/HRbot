from langchain_text_splitters import RecursiveCharacterTextSplitter


def generate_chunk_text(
    text: str,
    chunk_size: int = 400,
    chunk_overlap: int = 120
) -> list[str]:
    if not text or not text.strip():
        return []
    
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        separators=["\n\n", "\n", ". ", " ", ""]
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

    chunks = generate_chunk_text(text)

    for i, chunk in enumerate(chunks):
        print(f"Chunk {i + 1}:\n{chunk}\n{'=' * 40}")
