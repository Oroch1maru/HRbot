from clients.llm_factory import create_llm_client
from database.session import get_session
from services.llm_service import LLMService
from prompts.default_prompt_builder import DefaultPromptBuilder
from database.repositories.chunk_repository import list_chunks_by_doc_id
import os
import logging

logger = logging.getLogger(__name__)


def _get_top_k(default: int = 15) -> int:
    """Read TOP_K from env with a safe fallback."""
    raw = os.getenv("TOP_K")
    if raw is None:
        return default
    try:
        value = int(raw)
        if value > 0:
            return value
        logger.warning(f"TOP_K must be positive, using default {default}")
    except ValueError:
        logger.warning(f"TOP_K is not an integer ('{raw}'), using default {default}")
    return default


TOP_K = _get_top_k()

llm_client = create_llm_client()
prompt_builder = DefaultPromptBuilder()
llm_service = LLMService(llm_client=llm_client, prompt_builder=prompt_builder)


async def handle_query(user: dict, text: str) -> dict:
    """
    Handle user query using RAG pipeline with retry logic:
    1. Normalize query
    2. Generate embedding
    3. Retrieve relevant chunks
    4. Generate answer with LLM (with up to 2 retries on validation errors)
    """
    if not text or not text.strip():
        return {
            "answer": "Please provide a valid question.",
            "sources": [],
            "usage": {}
        }
    
    try:
        with next(get_session()) as session:
            # Get context and generate answer
            result = await llm_service.answer(
                session=session,
                query=text,
                top_k=TOP_K
            )
            
            # Enrich sources with actual chunk text
            enriched_sources = []
            for source in result["sources"]:
                chunk_id = source["chunk_id"]
                doc_id = source["doc_id"]
                
                chunks = list_chunks_by_doc_id(session, doc_id=doc_id)
                chunk_text = next((c.text for c in chunks if c.id == chunk_id), None)
                
                enriched_sources.append({
                    "doc_id": doc_id,
                    "chunk_id": chunk_id,
                    "score": source["score"],
                    "text": chunk_text
                })
        
        # Use LLM response as plain text (no JSON parsing)
        llm_answer = result.get("answer", "").strip()
        
        if not llm_answer:
            logger.warning("LLM returned empty response")
            llm_answer = "Ľutujem, ale momentálne nemôžem spracovať vašu otázku. Prosím skúste ju preformulovať alebo sa opýtajte neskôr."
        
            
        return {
            "answer": llm_answer,
            "notes": f"Response based on {len(enriched_sources)} retrieved chunks",
            "sources": enriched_sources,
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
