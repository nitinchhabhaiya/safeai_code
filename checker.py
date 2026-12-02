"""A small, dependency-free lexical checker for answer claims."""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "by",
    "can", "could", "did", "do", "does", "for", "from", "had", "has",
    "have", "he", "her", "here", "hers", "him", "his", "how", "i", "if",
    "in", "into", "is", "it", "its", "may", "might", "must", "of", "on",
    "or", "our", "she", "should", "that", "the", "their", "them", "there",
    "they", "this", "to", "was", "we", "were", "what", "when", "where",
    "which", "who", "why", "will", "with", "would", "you", "your",
}
NEGATIONS = {"cannot", "never", "no", "not", "without"}
WORD_RE = re.compile(r"[a-z0-9]+(?:'[a-z]+)?", re.IGNORECASE)


@dataclass(frozen=True)
class ClaimVerdict:
    claim: str
    verdict: str
    matched_reference: str | None
    coverage: float


def split_sentences(text: str) -> list[str]:
    """Split on sentence punctuation and semicolons, retaining nonempty parts."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+|\s*;\s*", text) if part.strip()]


def content_words(text: str) -> set[str]:
    return {word.lower() for word in WORD_RE.findall(text) if word.lower() not in STOP_WORDS}


def _is_negated(text: str) -> bool:
    words = [word.lower() for word in WORD_RE.findall(text)]
    return any(word in NEGATIONS or word.endswith("n't") for word in words)


def check_answer(reference: str, answer: str) -> list[ClaimVerdict]:
    """Classify each answer sentence using best reference-sentence word coverage.

    Thresholds are intentionally conservative and simple: >= .75 is supported,
    >= .35 needs review, and lower coverage is unsupported. Negation flips a
    sufficiently overlapping claim to contradicts.
    """
    reference_sentences = split_sentences(reference)
    claims = split_sentences(answer)
    reference_words = [content_words(sentence) for sentence in reference_sentences]
    results: list[ClaimVerdict] = []

    for claim in claims:
        words = content_words(claim)
        if not words:
            results.append(ClaimVerdict(claim, "needs_review", None, 0.0))
            continue

        best_score = 0.0
        best_sentence: str | None = None
        for sentence, sentence_words in zip(reference_sentences, reference_words):
            score = len(words & sentence_words) / len(words)
            if score > best_score:
                best_score, best_sentence = score, sentence

        if best_score >= 0.5 and _is_negated(claim) != _is_negated(best_sentence or ""):
            verdict = "contradicts"
        elif best_score >= 0.75:
            verdict = "supported"
        elif best_score >= 0.35:
            verdict = "needs_review"
        else:
            verdict = "unsupported"
        results.append(ClaimVerdict(claim, verdict, best_sentence, best_score))
    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check answer claims against a reference document.")
    parser.add_argument("reference", type=Path, help="text file containing the reference policy")
    parser.add_argument("answer", help="answer to check, in quotes")
    args = parser.parse_args(argv)

    try:
        reference = args.reference.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"Could not read reference file: {exc}", file=sys.stderr)
        return 2

    for item in check_answer(reference, args.answer):
        print(f"[{item.verdict.upper()}] {item.claim}")
        if item.matched_reference:
            print(f"  Best match ({item.coverage:.0%} word coverage): {item.matched_reference}")
        else:
            print("  No matching reference sentence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
