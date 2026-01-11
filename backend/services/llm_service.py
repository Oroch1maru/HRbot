from clients.llm_client import LLMClient
from prompts.prompt_builder import PromptBuilder
from services.database.chunk_service import vector_search
from utils.normalize_input import normalize_user_query
from services.embeddings import generate_embedding_as_list

class LLMService:
    def __init__(self, *, llm_client: LLMClient, prompt_builder: PromptBuilder):
        self.llm = llm_client
        self.prompts = prompt_builder

    async def answer(self, session, *, query: str, top_k: int) -> dict:
        """
        Answer a user query using Retrieval-Augmented Generation (RAG).

        Parameters:
            session: Database session for retrieval.
            query (str): User question used for retrieval and generation.
            doc_id (int | None): Optional document filter.
            top_k (int): Number of chunks to retrieve.

        Returns:
            dict: Generated answer, source metadata, and token usage.
        """

        print(f"Text: {query}")
        query_normilize = normalize_user_query(query)
        print(f"Text after normilize: {query}")

        query_embedding = generate_embedding_as_list(query_normilize)


        results = vector_search(
            query_embedding=query_embedding,
            top_k=top_k,
        )
        print(f"Results after vector search: {results}")
        context_text, sources = self.prompts.format_context(results)


        messages = self.prompts.build_messages(
            query=query,
            context=context_text,
        )

        out = await self.llm.generate(
            messages=messages,
            temperature=0.2,
            max_tokens=512,
        )

        return {"answer": out["text"], "sources": sources, "usage": out["usage"]}