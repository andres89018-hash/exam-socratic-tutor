"""Offline parser and analyzer for .md and .txt study notes."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import re
from typing import List, Optional


_MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_TXT_NUMBERED_HEADING_RE = re.compile(
    r"^(?:TEMA|UNIT|CAP[IÍ]TULO|M[ÓO]DULO|SECCI[ÓO]N)?\s*\d+(?:\.\d+)*[.):\-]\s+([A-ZÁÉÍÓÚÑ0-9].{2,80})$",
    re.IGNORECASE,
)
_TXT_UPPER_HEADING_RE = re.compile(r"^[A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑ0-9\s,:\-()]{3,70}$")

_BOLD_DEF_RE = re.compile(r"^(?:[-*+]\s+)?\*\*([^*]{2,70})\*\*\s*[:\-–]\s+(.+)$")
_PLAIN_DEF_RE = re.compile(
    r"^(?:[-*+]\s+)?([A-ZÁÉÍÓÚÑ][^:=]{2,55}?)\s*:\s+(.{8,})$"
)
_EXPLICIT_DEF_RE = re.compile(
    r"^(?:[-*+]\s+)?(?:Definici[óo]n(?:\s+formal)?|Concepto|Teorema|Propiedad|Nota(?:\s+de\s+examen)?)\s*:\s+(.+)$",
    re.IGNORECASE,
)

_LATEX_INLINE_RE = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$")
_MATH_OP_RE = re.compile(
    r"(?:\\frac|\\lim|\\int|\\sum|\\prod|\\partial|\\sin|\\cos|\\tan|lim_|[∫∑∏∂√≈≠≤≥∈→⇒]|f'\(|f\([a-zA-Z]\)\s*=)"
)
_EQUATION_RE = re.compile(r"[A-Za-z0-9_)'\]]\s*=\s*[^=]")
_BOLD_TERM_RE = re.compile(r"\*\*([^*]{2,60})\*\*")


@dataclass
class Definition:
    term: str
    explanation: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TopicSection:
    title: str
    level: int = 1
    definitions: List[Definition] = field(default_factory=list)
    formulas: List[str] = field(default_factory=list)
    concepts: List[str] = field(default_factory=list)
    raw_lines: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "level": self.level,
            "definitions": [d.to_dict() for d in self.definitions],
            "formulas": list(self.formulas),
            "concepts": list(self.concepts),
        }


@dataclass
class StudyNotesAnalysis:
    source_name: str
    document_title: str
    topics: List[TopicSection] = field(default_factory=list)
    total_definitions: int = 0
    total_formulas: int = 0
    total_concepts: int = 0

    def to_dict(self) -> dict:
        return {
            "source_name": self.source_name,
            "document_title": self.document_title,
            "summary": {
                "topics_count": len(self.topics),
                "definitions_count": self.total_definitions,
                "formulas_count": self.total_formulas,
                "concepts_count": self.total_concepts,
            },
            "topics": [t.to_dict() for t in self.topics],
        }


def _dedupe_preserve(items: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for item in items:
        norm = item.strip()
        if norm and norm not in seen:
            seen.add(norm)
            result.append(norm)
    return result


def _detect_heading(line: str, next_line: Optional[str]) -> Optional[tuple[int, str]]:
    md_match = _MD_HEADING_RE.match(line)
    if md_match:
        return len(md_match.group(1)), md_match.group(2).strip()

    if next_line is not None and re.match(r"^[=-]{3,}\s*$", next_line):
        level = 1 if next_line.startswith("=") else 2
        if line.strip():
            return level, line.strip()

    num_match = _TXT_NUMBERED_HEADING_RE.match(line)
    if num_match and "=" not in line and "$" not in line:
        return 2, line.strip()

    if _TXT_UPPER_HEADING_RE.match(line) and not line.endswith("."):
        return 2, line.strip().title()

    return None


def _extract_formulas(line: str) -> List[str]:
    formulas: List[str] = []
    for block_expr, inline_expr in _LATEX_INLINE_RE.findall(line):
        expr = (block_expr or inline_expr).strip()
        # Keep meaningful expressions/equations rather than bare function calls like $f(x)$.
        if len(expr) >= 3 and any(ch in expr for ch in "=+-*/^_\\<>∫∑∏∂'"):
            formulas.append(expr)

    cleaned = _LATEX_INLINE_RE.sub("", line).strip(" -*+\t")
    if not formulas and cleaned:
        if _MATH_OP_RE.search(line) or (
            _EQUATION_RE.search(cleaned) and len(cleaned) <= 120
        ):
            formulas.append(cleaned)

    return _dedupe_preserve(formulas)


def _extract_definition(line: str) -> Optional[Definition]:
    bold_match = _BOLD_DEF_RE.match(line)
    if bold_match:
        return Definition(
            term=bold_match.group(1).strip(),
            explanation=bold_match.group(2).strip(),
        )

    explicit_match = _EXPLICIT_DEF_RE.match(line)
    if explicit_match:
        body = explicit_match.group(1).strip()
        prefix = line.split(":", 1)[0].lstrip("-*+ ").strip()
        return Definition(term=prefix, explanation=body)

    plain_match = _PLAIN_DEF_RE.match(line)
    if plain_match:
        term = plain_match.group(1).strip()
        explanation = plain_match.group(2).strip()
        # Avoid treating URLs or short labels without real explanation as definitions.
        if not term.lower().startswith(("http", "ejemplo", "nota")) and " " in explanation:
            return Definition(term=term, explanation=explanation)

    return None


def _extract_concepts(line: str) -> List[str]:
    concepts = [m.strip() for m in _BOLD_TERM_RE.findall(line) if len(m.strip()) >= 3]
    return _dedupe_preserve(concepts)


def analyze_notes(text: str, source_name: str = "apuntes.md") -> StudyNotesAnalysis:
    """Parse markdown or plain-text study notes into structured topics, definitions, and formulas."""
    lines = text.splitlines()
    document_title = source_name
    topics: List[TopicSection] = []
    current_topic: Optional[TopicSection] = None

    i = 0
    while i < len(lines):
        raw_line = lines[i]
        line = raw_line.strip()
        next_line = lines[i + 1].strip() if i + 1 < len(lines) else None

        if not line or re.match(r"^[=-]{3,}\s*$", line):
            i += 1
            continue

        heading = _detect_heading(line, next_line)
        if heading:
            level, title = heading
            if next_line is not None and re.match(r"^[=-]{3,}\s*$", next_line):
                i += 1  # consume underline
            if level == 1 and document_title == source_name and not topics:
                document_title = title
            else:
                current_topic = TopicSection(title=title, level=level)
                topics.append(current_topic)
            i += 1
            continue

        if current_topic is None:
            current_topic = TopicSection(title=document_title, level=1)
            topics.append(current_topic)

        current_topic.raw_lines.append(line)

        definition = _extract_definition(line)
        if definition is not None:
            current_topic.definitions.append(definition)
            current_topic.concepts.append(definition.term)

        for formula in _extract_formulas(line):
            current_topic.formulas.append(formula)

        for concept in _extract_concepts(line):
            current_topic.concepts.append(concept)

        i += 1

    # Deduplicate per topic and compute totals
    total_definitions = 0
    total_formulas = 0
    total_concepts = 0
    filtered_topics: List[TopicSection] = []

    for topic in topics:
        topic.formulas = _dedupe_preserve(topic.formulas)
        topic.concepts = _dedupe_preserve(topic.concepts)
        if not (topic.definitions or topic.formulas or topic.concepts or topic.raw_lines):
            continue
        total_definitions += len(topic.definitions)
        total_formulas += len(topic.formulas)
        total_concepts += len(topic.concepts)
        filtered_topics.append(topic)

    if not filtered_topics and text.strip():
        filtered_topics.append(
            TopicSection(title=document_title, level=1, raw_lines=[text.strip()])
        )

    return StudyNotesAnalysis(
        source_name=source_name,
        document_title=document_title,
        topics=filtered_topics,
        total_definitions=total_definitions,
        total_formulas=total_formulas,
        total_concepts=total_concepts,
    )
