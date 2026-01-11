from __future__ import annotations

from typing import Dict, List, Sequence

from prompts.prompt_builder import PromptBuilder, SimilarityResult, Source

from dataclasses import dataclass


class DefaultPromptBuilder(PromptBuilder):
    SYSTEM_PROMPT = (
        "You are a QA assistant for legal documents. Use ONLY the provided CONTEXT.\n"
        "CRITICAL: If CONTEXT contains partial or tangential information that doesn't directly answer the question, return empty answer.\n"
        "Do NOT answer if:\n"
        "- CONTEXT mentions related topics but not the specific question\n"
        "- CONTEXT shows exceptions/edge cases but not the main rule\n"
        "- CONTEXT is incomplete for a full answer\n\n"
        "Output MUST be valid JSON only (no extra text).\n\n"
        "Return JSON with this schema:\n"
        "{\n"
        '  "answer": string,\n'
        '  "citations": [{"doc_id": int, "chunk_id": int}],\n'
        '  "notes": string\n'
        "}\n"
        "Rules:\n"
        "- answer: complete and directly addresses the question. Be specific with numbers/dates/timeframes.\n"
        "- citations: include only chunks that directly support the answer.\n"
        "- If context is missing/incomplete/irrelevant: answer=\"\" and notes=\"Not enough relevant information in provided context.\""
    )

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

            block = (
                f"[doc_id={doc_id} chunk_id={chunk_id} score={float(score):.4f}]\n"
                f"{text}\n"
            )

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
            "CONTEXT:\n"
            f"{context if context else '(empty)'}\n\n"
            "QUERY:\n"
            f"{query}\n"
        )

        return [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ]