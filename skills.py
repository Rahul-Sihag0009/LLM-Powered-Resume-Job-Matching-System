from collections import defaultdict
from typing import Iterable, List, Set, Tuple

import spacy

_NLP = None


def _get_nlp():
    """
    Lazy-load spaCy model.

    For portability, use a small English pipeline; in a real system you would
    package the model or handle download at build time.
    """
    global _NLP
    if _NLP is None:
        try:
            _NLP = spacy.load("en_core_web_sm")
        except OSError:
            # Fallback to a blank model if the full model is not available.
            _NLP = spacy.blank("en")
    return _NLP


# Simple starter taxonomy; in production this would come from a managed source.
SKILL_TAXONOMY = {
    "python": {"python", "py"},
    "machine learning": {"machine learning", "ml"},
    "deep learning": {"deep learning", "neural networks"},
    "nlp": {"nlp", "natural language processing"},
    "sql": {"sql"},
    "pandas": {"pandas"},
    "fastapi": {"fastapi"},
    "docker": {"docker"},
    "kubernetes": {"kubernetes", "k8s"},
}


def normalize_skill(skill: str) -> str:
    return skill.strip().lower()


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from text using a simple taxonomy and spaCy tokenization.

    This is intentionally lightweight but structured enough for production
    extension (e.g. pattern matchers, phrase matchers).
    """
    nlp = _get_nlp()
    doc = nlp(text.lower())

    found: Set[str] = set()
    tokens = [t.text for t in doc]
    joined = " ".join(tokens)

    for canonical, synonyms in SKILL_TAXONOMY.items():
        for s in synonyms:
            if s in joined:
                found.add(canonical)
                break

    return sorted(found)


def jaccard_similarity(a: Iterable[str], b: Iterable[str]) -> float:
    set_a = {normalize_skill(x) for x in a}
    set_b = {normalize_skill(x) for x in b}
    if not set_a and not set_b:
        return 0.0
    intersection = set_a & set_b
    union = set_a | set_b
    return len(intersection) / len(union) if union else 0.0


def compute_skill_overlap(
    candidate_skills: Iterable[str], job_skills: Iterable[str]
) -> Tuple[float, List[str], List[str]]:
    """
    Compute overlap score plus matched and missing skills.
    """
    cand = {normalize_skill(s) for s in candidate_skills}
    job = {normalize_skill(s) for s in job_skills}
    matched = sorted(cand & job)
    missing = sorted(job - cand)
    score = jaccard_similarity(cand, job)
    return score, matched, missing


