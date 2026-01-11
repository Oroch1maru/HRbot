from database.session import get_session
from services.llm_service import LLMService
from clients.openai_llm_client import OpenAILLMClient
from prompts.default_prompt_builder import DefaultPromptBuilder
import os

# Initialize LLM service
llm_client = OpenAILLMClient()
prompt_builder = DefaultPromptBuilder()
llm_service = LLMService(llm_client=llm_client, prompt_builder=prompt_builder)


async def handle_query(user: dict, text: str) -> dict:
    """
    Handle user query using RAG pipeline:
    1. Normalize query
    2. Generate embedding
    3. Retrieve relevant chunks
    4. Generate answer with LLM
    """
    if not text or not text.strip():
        return {
            "answer": "Please provide a valid question.",
            "sources": [],
            "usage": {}
        }
    
    # Check if OpenAI API key is configured
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your-openai-key-here":
        return {
            "answer": "LLM service is not configured. Please set OPENAI_API_KEY in .env file.",
            "sources": [],
            "usage": {}
        }
    
    try:
        # Use database session from dependency
        with next(get_session()) as session:
            result = llm_service.answer(
                session=session,
                query=text,
                top_k=5  # Retrieve top 5 most relevant chunks
            )
            
        return {
            "answer": result["answer"],
            "sources": result["sources"],
            "usage": result.get("usage", {}),
            "user": user.get("name", "Unknown")
        }
    
    except Exception as e:
        return {
            "answer": f"Error processing query: {str(e)}",
            "sources": [],
            "usage": {},
            "error": str(e)
        }
