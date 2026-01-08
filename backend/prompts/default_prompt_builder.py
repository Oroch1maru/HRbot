from __future__ import annotations

from typing import Dict, List, Sequence

from prompt_builder import PromptBuilder, SimilarityResult, Source

from dataclasses import dataclass


class DefaultPromptBuilder(PromptBuilder):
    SYSTEM_PROMPT = (
        "You are a QA assistant. Use ONLY the provided CONTEXT.\n"
        "If the answer is not fully supported by CONTEXT, return an empty answer and explain why in notes.\n"
        "Do NOT treat irrelevant context as true.\n"
        "Output MUST be valid JSON only (no extra text).\n\n"
        "Return JSON with this schema:\n"
        "{\n"
        '  "answer": string,\n'
        '  "citations": [{"doc_id": int, "chunk_id": int}],\n'
        '  "notes": string\n'
        "}\n"
        "Rules:\n"
        "- answer: concise.\n"
        "- citations: include only chunks that directly support the answer.\n"
        "- If context is missing/irrelevant: answer=\"\" and notes=\"Not enough relevant information in provided context.\""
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

@dataclass
class Chunk:
    id: int
    doc_id: int
    text: str


def main() -> None:
    pb = DefaultPromptBuilder()

    results = [
        (Chunk(id=1, doc_id=10, text="Python was created by Guido van Rossum."), 0.91),
        (Chunk(id=2, doc_id=10, text="It is used for web development and data analysis."), 0.87),
    ]

    context, sources = pb.format_context(results, max_chars=5000)
    messages = pb.build_messages(
        query="Who created Python and what is it used for?",
        context=context,
    )

    print("=== CONTEXT ===")
    print(context)
    print("\n=== SOURCES ===")
    print(sources)
    print("\n=== MESSAGES ===")
    for m in messages:
        print(f"\n[{m['role']}]")
        print(m["content"])


if __name__ == "__main__":
    main()