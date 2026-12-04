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

"""RAG pipeline for Alaska Department of Snow (ADS) and DOT&PF Policies.

Grounds agents on Alaska DOT P&P 07.05.070 (State Highway System Closure Reporting),
P&P 07.05.110 (511 Information Reporting), and ADS Winter Maintenance Standards.
"""

from __future__ import annotations

import math
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class PolicyChunk:
    """Represents a chunk extracted from an ADS policy document."""
    file_name: str
    policy_code: str
    section_title: str
    content: str
    raw_text: str


class AdsPolicyRetriever:
    """In-memory indexing and retrieval engine for ADS policy documents."""

    def __init__(self, policies_dir: Optional[str] = None):
        if policies_dir:
            self.policies_dir = Path(policies_dir)
        else:
            base_dir = Path(__file__).resolve().parent.parent
            self.policies_dir = base_dir / "data" / "policies"

        self.chunks: List[PolicyChunk] = []
        self._doc_frequencies: Dict[str, int] = {}
        self._total_docs: int = 0
        self._load_and_index()

    def _tokenize(self, text: str) -> List[str]:
        """Tokenizes text with English stopword suppression."""
        stopwords = {
            "a", "an", "the", "and", "or", "in", "on", "at", "to", "for", "of",
            "with", "is", "was", "are", "were", "be", "been", "that", "this",
            "it", "as", "by", "from", "which", "who", "whom", "what", "how", "all"
        }
        tokens = re.findall(r"[A-Za-z0-9\.\-\_]+", text.lower())
        return [t for t in tokens if len(t) > 1 and t not in stopwords]

    def _load_and_index(self) -> None:
        """Parses all policy markdown files into structured chunks."""
        if not self.policies_dir.exists():
            return

        for md_file in sorted(self.policies_dir.glob("*.md")):
            content = md_file.read_text(encoding="utf-8")
            self._parse_file(md_file.name, content)

        self._total_docs = len(self.chunks)
        for chunk in self.chunks:
            tokens = set(self._tokenize(f"{chunk.policy_code} {chunk.section_title} {chunk.content}"))
            for token in tokens:
                self._doc_frequencies[token] = self._doc_frequencies.get(token, 0) + 1

    def _parse_file(self, file_name: str, content: str) -> None:
        """Splits markdown file into sections based on headers."""
        code_match = re.search(r"(?:07\.05\.\d+|ADS-[A-Z0-9\-]+)", content)
        policy_code = code_match.group(0) if code_match else file_name

        # Split on markdown headers (## or ###)
        sections = re.split(r"(?=\n#{2,3}\s+)", content)
        for sec in sections:
            sec_text = sec.strip()
            if not sec_text:
                continue

            header_match = re.match(r"#{2,3}\s+(.+)", sec_text)
            section_title = header_match.group(1).strip() if header_match else "General Policy Section"

            self.chunks.append(
                PolicyChunk(
                    file_name=file_name,
                    policy_code=policy_code,
                    section_title=section_title,
                    content=sec_text,
                    raw_text=sec_text,
                )
            )

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Performs BM25-style scoring to find relevant policy chunks."""
        if not self.chunks:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scored_results: List[tuple[float, PolicyChunk]] = []

        k1 = 1.5
        b = 0.75
        avg_doc_len = sum(len(self._tokenize(c.content)) for c in self.chunks) / max(len(self.chunks), 1)

        for chunk in self.chunks:
            doc_tokens = self._tokenize(f"{chunk.policy_code} {chunk.section_title} {chunk.content}")
            doc_len = len(doc_tokens)
            score = 0.0

            # Boost exact policy code matches (e.g. 07.05.070, 8-hour, strahnet, fhwa)
            text_lower = chunk.content.lower()
            if "07.05.070" in query.lower() and "07.05.070" in chunk.content:
                score += 8.0
            if "8 hour" in query.lower() or "8-hour" in query.lower():
                if "8-hour" in text_lower or "8 hours" in text_lower:
                    score += 6.0
            if "fhwa" in query.lower() and "fhwa" in text_lower:
                score += 5.0
            if "troopers" in query.lower() and "troopers" in text_lower:
                score += 4.0

            for q_term in query_tokens:
                tf = doc_tokens.count(q_term)
                if tf == 0:
                    continue

                df = self._doc_frequencies.get(q_term, 1)
                idf = math.log(1.0 + (self._total_docs - df + 0.5) / (df + 0.5))
                denom = tf + k1 * (1.0 - b + b * (doc_len / max(avg_doc_len, 1)))
                score += idf * (tf * (k1 + 1.0)) / denom

            if score > 0.1:
                scored_results.append((score, chunk))

        scored_results.sort(key=lambda x: x[0], reverse=True)
        top_chunks = scored_results[:top_k]

        return [
            {
                "score": round(score, 3),
                "policy_code": chunk.policy_code,
                "section_title": chunk.section_title,
                "file_name": chunk.file_name,
                "content": chunk.content,
            }
            for score, chunk in top_chunks
        ]


# Global singleton instance
_retriever_instance: Optional[AdsPolicyRetriever] = None


def get_policy_retriever() -> AdsPolicyRetriever:
    """Returns the singleton instance of AdsPolicyRetriever."""
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = AdsPolicyRetriever()
    return _retriever_instance


def query_ads_closure_policies(query: str, max_results: int = 3) -> str:
    """Queries official Alaska Department of Transportation (DOT&PF) and ADS policies.
    
    Includes Policy and Procedure 07.05.070 (State Highway System Closure Reporting),
    P&P 07.05.110 (511 Reporting), and winter maintenance priority standards.

    Args:
        query: The search inquiry (e.g., '8-hour closure notification FHWA', 'authority to close highway', 'plow priority levels').
        max_results: Maximum number of policy excerpts to return (default 3).

    Returns:
        Formatted string containing relevant policy excerpts and citations.
    """
    retriever = get_policy_retriever()
    results = retriever.search(query, top_k=max_results)

    if not results:
        return f"No specific ADS policy documentation found matching query: '{query}'."

    output_lines = [f"### ADS Policy Grounding Results for: '{query}'\n"]
    for i, r in enumerate(results, 1):
        output_lines.append(
            f"**[Source {i}: {r['policy_code']} - {r['section_title']}]** (Relevance: {r['score']})\n"
            f"{r['content']}\n"
            f"---"
        )

    return "\n\n".join(output_lines)
