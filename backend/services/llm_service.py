from backend.clients.llm_client import LLMClient
from backend.prompts.prompt_builder import PromptBuilder
from backend.services.vector_search import VectorSearchService
from backend.utils.normalize_input import normalize_user_query
from backend.services.embeddings import generate_embedding_as_list

class LLMService:
    def __init__(self, *, llm_client: LLMClient, vector_search: VectorSearchService, prompt_builder: PromptBuilder):
        self.llm = llm_client
        self.vector_search = vector_search
        self.prompts = prompt_builder

    def answer(self, session, *, query: str, top_k: int) -> dict:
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
        # normilize text
        query_normilize = normalize_user_query(query)

        # embed
        query_embedding = generate_embedding_as_list(query_normilize)

        # retrieve
        results = self.vector_search.search(
            session,
            query_embedding=query_embedding,
            top_k=top_k,
        )

        # build prompt
        context_text, sources = self.prompts.format_context(results)

        # 
        messages = self.prompts.build_messages(
            query=query,
            context=context_text,
        )

        out = self.llm.generate(
            messages=messages,
            temperature=0.2,
            max_tokens=512,
        )

        return {"answer": out["text"], "sources": sources, "usage": out["usage"]}