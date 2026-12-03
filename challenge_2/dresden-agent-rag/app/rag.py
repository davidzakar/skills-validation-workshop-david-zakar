# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Local RAG pipeline and retrieval tool for Dresden Files FAQ corpus.

Provides document loading, chunking by FAQ entry, TF-IDF/BM25 style relevance scoring,
and an ADK-compatible search tool for grounding agent responses in canonical lore.
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class FaqChunk:
    """Represents a discrete FAQ section extracted from a canonical document."""
    file_name: str
    topic: str
    category: str
    question: str
    answer: str
    raw_text: str


class DresdenFaqRetriever:
    """In-memory retrieval index over local Dresden Files FAQ documents."""

    def __init__(self, faqs_dir: Optional[str] = None):
        if faqs_dir:
            self.faqs_dir = Path(faqs_dir)
        else:
            # Auto-detect default data/faqs relative to project root
            base_dir = Path(__file__).resolve().parent.parent
            self.faqs_dir = base_dir / "data" / "faqs"

        self.chunks: List[FaqChunk] = []
        self._doc_frequencies: Dict[str, int] = {}
        self._total_docs: int = 0
        self._load_and_index()

    def _tokenize(self, text: str) -> List[str]:
        """Simple alphanumeric tokenizer with basic English stopword suppression."""
        stopwords = {
            "a", "an", "the", "and", "or", "in", "on", "at", "to", "for", "of",
            "with", "is", "was", "are", "were", "be", "been", "that", "this",
            "it", "as", "by", "from", "which", "who", "whom", "what", "how"
        }
        tokens = re.findall(r"[A-Za-z0-9]+", text.lower())
        return [t for t in tokens if len(t) > 1 and t not in stopwords]

    def _load_and_index(self) -> None:
        """Parses all FAQ markdown files in the target directory."""
        if not self.faqs_dir.exists():
            return

        for md_file in sorted(self.faqs_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            self._parse_file(md_file.name, content)

        self._total_docs = len(self.chunks)
        # Compute document frequencies
        for chunk in self.chunks:
            tokens = set(self._tokenize(f"{chunk.topic} {chunk.question} {chunk.answer}"))
            for token in tokens:
                self._doc_frequencies[token] = self._doc_frequencies.get(token, 0) + 1

    def _parse_file(self, file_name: str, content: str) -> None:
        """Extracts header metadata and individual FAQ question/answer pairs."""
        # Extract metadata
        topic_match = re.search(r"\*\*Topic\*\*:\s*(.+)", content)
        topic = topic_match.group(1).strip() if topic_match else file_name

        category_match = re.search(r"\*\*Category\*\*:\s*(.+)", content)
        category = category_match.group(1).strip() if category_match else "FAQ Lore"

        # Split on Question headers
        q_blocks = re.split(r"(?=### FAQ Question \d+:)", content)
        for block in q_blocks:
            if not block.strip() or not block.startswith("### FAQ Question"):
                continue

            q_match = re.search(r"### FAQ Question \d+:\s*(.+)", block)
            question = q_match.group(1).strip() if q_match else "FAQ Question"

            # Extract answer body
            ans_match = re.search(r"\*\*Answer\*\*:\s*([\s\S]+)", block)
            answer = ans_match.group(1).strip() if ans_match else block.strip()

            chunk = FaqChunk(
                file_name=file_name,
                topic=topic,
                category=category,
                question=question,
                answer=answer,
                raw_text=block.strip(),
            )
            self.chunks.append(chunk)

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Scores and ranks chunks against the query using a BM25-inspired heuristic."""
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores: List[tuple[float, FaqChunk]] = []

        for chunk in self.chunks:
            chunk_question_tokens = self._tokenize(chunk.question)
            chunk_topic_tokens = self._tokenize(chunk.topic)
            chunk_answer_tokens = self._tokenize(chunk.answer)

            score = 0.0
            for qt in query_tokens:
                # Term frequency weights with question/topic boost
                tf_q = chunk_question_tokens.count(qt) * 3.5
                tf_topic = chunk_topic_tokens.count(qt) * 2.5
                tf_ans = chunk_answer_tokens.count(qt) * 1.0

                total_tf = tf_q + tf_topic + tf_ans
                if total_tf > 0:
                    df = self._doc_frequencies.get(qt, 1)
                    idf = math.log(1.0 + (self._total_docs - df + 0.5) / (df + 0.5))
                    score += idf * (total_tf / (total_tf + 1.5))

            if score > 0:
                scores.append((score, chunk))

        scores.sort(key=lambda x: x[0], reverse=True)
        top_results = scores[:top_k]

        return [
            {
                "file": chunk.file_name,
                "topic": chunk.topic,
                "category": chunk.category,
                "question": chunk.question,
                "answer": chunk.answer,
                "score": round(score, 3),
            }
            for score, chunk in top_results
        ]


# Singleton retriever instance for efficiency
_RETRIEVER: Optional[DresdenFaqRetriever] = None


def get_retriever() -> DresdenFaqRetriever:
    """Returns or creates the global DresdenFaqRetriever instance."""
    global _RETRIEVER
    if _RETRIEVER is None:
        _RETRIEVER = DresdenFaqRetriever()
    return _RETRIEVER


def search_dresden_faqs(query: str, top_k: int = 3) -> Dict[str, Any]:
    """Searches the local Dresden Files FAQ knowledge base for canonical lore.

    Use this tool to retrieve authoritative facts from the 20 FAQ documents covering:
    Harry Dresden, Bob the Skull, the Seven Laws of Magic, Queen Mab, the Winter and
    Summer Courts, Knights of the Cross, Denarians, Vampire Courts (Red, Black, White),
    Demonreach, the Fomor, Mouse, Ebenezar McCoy/Blackstaff, MacAnally's Pub, and book lore.

    Args:
        query: The search inquiry string (e.g. 'Seven Laws of Magic' or 'Demonreach Warden').
        top_k: Maximum number of relevant FAQ entries to return (default 3).

    Returns:
        A dictionary containing query, result count, and ranked list of matched FAQ excerpts.
    """
    retriever = get_retriever()
    results = retriever.search(query, top_k=top_k)

    # Optional: check if Vertex AI Search Datastore is configured
    datastore_id = os.environ.get("VERTEX_SEARCH_DATASTORE_ID") or os.environ.get("DATASTORE_ID")
    source_type = "vertex_ai_datastore" if datastore_id else "local_faq_rag"

    return {
        "status": "success",
        "source": source_type,
        "query": query,
        "results_count": len(results),
        "results": results,
    }
