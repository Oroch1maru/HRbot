from __future__ import annotations

import os
from pathlib import Path
from typing import Dict, List, Sequence

from prompts.prompt_builder import PromptBuilder, SimilarityResult, Source


def _load_system_prompt() -> str:
    if prompt_file_path := os.getenv("SYSTEM_PROMPT_FILE"):
        prompt_file = Path(prompt_file_path)
        if prompt_file.exists():
            return prompt_file.read_text(encoding="utf-8").strip()
        else:
            print(f"Warning: SYSTEM_PROMPT_FILE path not found: {prompt_file_path}")
    
    prompt_file = Path(__file__).parent / "system_prompt.txt"
    if prompt_file.exists():
        return prompt_file.read_text(encoding="utf-8").strip()
    
    return (
        "You are a helpful HR assistant. Answer questions using ONLY the provided reference information.\n\n"
        "RULES:\n"
        "1. Use ONLY information from the reference — never invent facts\n"
        "2. If you find the answer in the reference — provide it clearly\n"
        "3. If the reference has partial info — share what you know and what's missing\n"
        "4. If there is no relevant info — say you don't have it and suggest contacting HR/manager\n"
        "5. Match the user's language (Slovak, English, Ukrainian, etc.)\n\n"
        "IMPORTANT:\n"
        "- Write ONLY your answer as natural text\n"
        "- Do NOT include technical info like doc_id, chunk_id, score\n"
        "- Do NOT include labels like 'Answer:', 'Output:', 'Response:'\n"
        "- Just write a helpful, clear answer directly"
    )


class DefaultPromptBuilder(PromptBuilder):
    SYSTEM_PROMPT = _load_system_prompt()

    def format_context(
        self,
        results: Sequence[SimilarityResult],
        *,
        max_chars: int = 8000,
    ) -> tuple[str, List[Source]]:
        parts: List[str] = []
        sources: List[Source] = []
        used = 0

        for chunk_obj, score in results:
            chunk_id = int(getattr(chunk_obj, "id"))
            doc_id = int(getattr(chunk_obj, "doc_id"))
            text = str(getattr(chunk_obj, "text") or "").strip()
            if not text:
                continue


            block = f"{text}\n"

            if used + len(block) > max_chars:
                remaining = max_chars - used
                if remaining <= 0:
                    break
                parts.append(block[:remaining])
                sources.append({"doc_id": doc_id, "chunk_id": chunk_id, "score": float(score)})
                used += remaining
                break

            parts.append(block)
            sources.append({"doc_id": doc_id, "chunk_id": chunk_id, "score": float(score)})
            used += len(block)

        context = "\n---\n".join(parts).strip()
        return context, sources

    def build_messages(
        self,
        *,
        query: str,
        context: str,
    ) -> List[Dict[str, str]]:
        user_content = (
            f"Reference information:\n{context if context else 'No reference information available.'}\n\n"
            f"Question: {query}"
        )

        return [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]