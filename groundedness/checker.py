"""A deterministic, sentence-level groundedness checker.

This deliberately small baseline uses normalized token overlap with a
high-priority check for conflicting numeric values. It is useful for
demonstrating the input/output contract, but it is not a semantic entailment
model and should not be used as a production fact checker.
"""

from __future__ import annotations

import re
from collections.abc import Iterable

from .models import CheckResult, ClaimVerdict

# Common grammatical words carry little grounding signal. Keep content words
# and numbers so key policy details such as "30 days" remain significant.
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "being", "by",
    "can", "could", "did", "do", "does", "for", "from", "had", "has",
    "have", "he", "her", "hers", "him", "his", "i", "in", "into", "is",
    "it", "its", "may", "might", "of", "on", "or", "our", "shall", "she",
    "should", "that", "the", "their", "them", "there", "these", "they",
    "this", "those", "to", "was", "we", "were", "will", "with", "would",
    "you", "your",
}

_TOKEN_RE = re.compile(r"[a-z0-9]+")
_NUMBER_RE = re.compile(r"\b\d+(?:\.\d+)?\b")
_SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|[\r\n]+")


def _tokens(text: str) -> set[str]:
    """Return normalized content tokens from text."""
    return {
        token
        for token in _TOKEN_RE.findall(text.lower())
        if token not in _STOP_WORDS
    }


def _numbers(text: str) -> set[str]:
    """Return numeric values that should not be silently mismatched."""
    return set(_NUMBER_RE.findall(text))


def _split_sentences(text: str) -> list[str]:
    """Split text into simple sentence-like units, dropping empty parts."""
    return [part.strip() for part in _SENTENCE_RE.split(text.strip()) if part.strip()]


def _validate_text(reference_text: str, answer_text: str) -> None:
    if not isinstance(reference_text, str) or not reference_text.strip():
        raise ValueError("reference_text must be a non-empty string")
    if not isinstance(answer_text, str) or not answer_text.strip():
        raise ValueError("answer_text must be a non-empty string")


def _evaluate_claim(claim: str, reference_sentences: Iterable[str]) -> ClaimVerdict:
    claim_tokens = _tokens(claim)
    claim_numbers = _numbers(claim)

    if not claim_tokens:
        return ClaimVerdict(
            claim=claim,
            verdict="unsupported",
            evidence=[],
            explanation="No meaningful content terms were found in this claim.",
        )

    scored: list[tuple[float, str, set[str]]] = []
    for sentence in reference_sentences:
        evidence_tokens = _tokens(sentence)
        if not evidence_tokens:
            continue

        evidence_numbers = _numbers(sentence)
        # A numeric detail is material in policy text. If both sides state
        # numbers but those values differ, this sentence cannot support the
        # claim even when most surrounding words are identical.
        if claim_numbers and evidence_numbers and claim_numbers != evidence_numbers:
            score = 0.0
            intersection: set[str] = set()
        else:
            intersection = claim_tokens & evidence_tokens
            # Claim coverage asks what fraction of the claim's content words
            # occur in one reference sentence.
            score = len(intersection) / len(claim_tokens)

        scored.append((score, sentence, intersection))

    if not scored:
        return ClaimVerdict(
            claim=claim,
            verdict="unsupported",
            evidence=[],
            explanation="The reference contains no comparable content terms.",
        )

    best_score = max(item[0] for item in scored)
    best_matches = [item for item in scored if item[0] == best_score]
    evidence = [item[1] for item in best_matches if item[0] > 0]

    matched_count = len(max(best_matches, key=lambda item: len(item[2]))[2])
    total_count = len(claim_tokens)

    if best_score >= 0.80:
        verdict = "supported"
        explanation = (
            f"{matched_count} of {total_count} claim content terms match a "
            "reference sentence."
        )
    elif best_score >= 0.40:
        verdict = "partially_supported"
        explanation = (
            f"{matched_count} of {total_count} claim content terms match a "
            "reference sentence."
        )
    else:
        verdict = "unsupported"
        if claim_numbers and any(
            _numbers(sentence) and _numbers(sentence) != claim_numbers
            for sentence in reference_sentences
        ):
            explanation = "The claim's numeric value conflicts with the reference."
        else:
            explanation = (
                f"Only {matched_count} of {total_count} claim content terms "
                "match a reference sentence."
            )

    return ClaimVerdict(
        claim=claim,
        verdict=verdict,
        evidence=evidence,
        explanation=explanation,
    )


def check_groundedness(reference_text: str, answer_text: str) -> CheckResult:
    """Evaluate every sentence in an answer against a reference document.

    Verdicts:
      * supported: at least 80% of claim content tokens occur in one reference
        sentence, with no conflicting numeric value;
      * partially_supported: 40%-79% lexical coverage;
      * unsupported: less than 40% lexical coverage or a numeric conflict.

    These are lexical heuristics, not proof of logical entailment.
    """
    _validate_text(reference_text, answer_text)
    reference_sentences = _split_sentences(reference_text)
    answer_claims = _split_sentences(answer_text)

    claim_results = [
        _evaluate_claim(claim, reference_sentences)
        for claim in answer_claims
    ]

    verdicts = {result.verdict for result in claim_results}
    if verdicts == {"supported"}:
        overall = "supported"
    elif verdicts == {"unsupported"}:
        overall = "unsupported"
    else:
        overall = "partially_supported"

    return CheckResult(overall_verdict=overall, claims=claim_results)
