from database.session import get_session
from services.llm_service import LLMService
from clients.openai_llm_client import OpenAILLMClient
from prompts.default_prompt_builder import DefaultPromptBuilder
from database.repositories.chunk_repository import list_chunks_by_doc_id
import os
import json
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

llm_client = OpenAILLMClient()
prompt_builder = DefaultPromptBuilder()
llm_service = LLMService(llm_client=llm_client, prompt_builder=prompt_builder)


def parse_and_validate_llm_response(response_text: str) -> dict:
    """
    Parse and validate LLM response.
    
    Returns:
        dict with keys: answer, citations, notes
        
    Raises:
        ValueError if validation fails
    """
    # Try to parse as JSON if it's a string
    parsed_data = None
    
    if isinstance(response_text, str):
        # Check if response is wrapped in markdown code blocks
        text = response_text.strip()
        if text.startswith("```json"):
            text = text[7:]  # Remove ```json
        if text.startswith("```"):
            text = text[3:]  # Remove ```
        if text.endswith("```"):
            text = text[:-3]  # Remove trailing ```
        text = text.strip()
        
        try:
            parsed_data = json.loads(text)
        except json.JSONDecodeError as e:
            logger.warning(f"Failed to parse LLM response as JSON: {e}")
            raise ValueError(f"Invalid JSON format: {e}")
    elif isinstance(response_text, dict):
        parsed_data = response_text
    else:
        raise ValueError(f"Unexpected response type: {type(response_text)}")
    
    # Validate required fields
    if not isinstance(parsed_data, dict):
        raise ValueError("Response is not a JSON object")
    
    answer = parsed_data.get("answer", "").strip()
    if not answer:
        raise ValueError("Missing or empty 'answer' field")
    
    # Optional fields with defaults
    citations = parsed_data.get("citations", [])
    if not isinstance(citations, list):
        citations = []
    
    notes = parsed_data.get("notes", "")
    if not isinstance(notes, str):
        notes = ""
    
    return {
        "answer": answer,
        "citations": citations,
        "notes": notes
    }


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
    
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your-openai-key-here":
        return {
            "answer": "LLM service is not configured. Please set OPENAI_API_KEY in .env file.",
            "sources": [],
            "usage": {}
        }
    
    try:
        with next(get_session()) as session:
            # Get context and sources once
            result = await llm_service.answer(
                session=session,
                query=text,
                top_k=TOP_K
            )
            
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
        
        # Try to parse and validate LLM response with retries
        max_retries = 2
        parsed_response = None
        last_error = None
        
        for attempt in range(max_retries):
            try:
                llm_answer = result["answer"]
                parsed_response = parse_and_validate_llm_response(llm_answer)
                logger.info(f"Successfully parsed LLM response on attempt {attempt + 1}")
                break
            except ValueError as e:
                last_error = str(e)
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {e}")
                
                if attempt < max_retries - 1:
                    # Retry with same context but new LLM call
                    logger.info(f"Retrying LLM request (attempt {attempt + 2}/{max_retries})")
                    with next(get_session()) as session:
                        result = await llm_service.answer(
                            session=session,
                            query=text,
                            top_k=TOP_K
                        )
        
        # If all retries failed, return fallback response
        if parsed_response is None:
            logger.error(f"All {max_retries} attempts failed. Last error: {last_error}")
            return {
                "answer": "Ľutujem, ale momentálne nemôžem spracovať vašu otázku. Prosím skúste ju preformulovať alebo sa opýtajte neskôr.",
                "citations": [],
                "notes": f"Technická chyba: {last_error}",
                "sources": enriched_sources,
                "usage": result.get("usage", {}),
                "user": user.get("name", "Unknown")
            }
            
        return {
            "answer": parsed_response["answer"],
            "citations": parsed_response["citations"],
            "notes": parsed_response["notes"],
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
