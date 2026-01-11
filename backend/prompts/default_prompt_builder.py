from __future__ import annotations

from typing import Dict, List, Sequence

from prompts.prompt_builder import PromptBuilder, SimilarityResult, Source

from dataclasses import dataclass


class DefaultPromptBuilder(PromptBuilder):
    SYSTEM_PROMPT = (
        "You are a QA assistant for company policy / legal documents. Use ONLY the provided CONTEXT.\n"
        "Answer ONLY if the CONTEXT contains a direct statement that answers the question.\n"
        "If the question is phrased personally (e.g., 'for me', 'in my case'), interpret it as: "
        "'according to the policy for an employee', unless the question requires personal data that is not present.\n\n"
        "Return empty answer ONLY if the CONTEXT does not contain the answer.\n"
        "Do NOT require perfect wording match between question and context.\n\n"
        "Output MUST be valid JSON only (no extra text).\n\n"
        "Schema:\n"
        "{\n"
        '  "answer": string,\n'
        '  "citations": [{"doc_id": int, "chunk_id": int}],\n'
        '  "notes": string\n'
        "}\n\n"
        "Rules:\n"
        "- answer: concise, direct, include exact numbers/dates/timeframes when present.\n"
        "- citations: include only chunks that support the answer.\n"
        "- If no answer is present in CONTEXT: answer=\"\" and notes=\"Not enough relevant information in provided context.\""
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