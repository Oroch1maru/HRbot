from database.session import get_session
from services.llm_service import LLMService
from clients.openai_llm_client import OpenAILLMClient
from prompts.default_prompt_builder import DefaultPromptBuilder
from database.repositories.chunk_repository import list_chunks_by_doc_id
import os
import json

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
    
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your-openai-key-here":
        return {
            "answer": "LLM service is not configured. Please set OPENAI_API_KEY in .env file.",
            "sources": [],
            "usage": {}
        }
    
    try:
        with next(get_session()) as session:
            result = llm_service.answer(
                session=session,
                query=text,
                top_k=15 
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
        

        llm_answer = result["answer"]
        try:
            parsed = json.loads(llm_answer)
            answer_text = parsed.get("answer", "")
            citations = parsed.get("citations", [])
            notes = parsed.get("notes", "")
            
            if not answer_text or not answer_text.strip():
                answer_text = "Ľutujem, ale v dostupných dokumentoch som nenašiel relevantné informácie na vašu otázku. Skúste prosím preformulovať otázku alebo sa opýtajte na niečo iné."
        except (json.JSONDecodeError, TypeError):
            answer_text = llm_answer
            citations = []
            notes = ""
            
        return {
            "answer": answer_text,
            "citations": citations,
            "notes": notes,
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
