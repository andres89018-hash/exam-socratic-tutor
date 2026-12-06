"""Active Socratic study plan generator (Nivel 1, Nivel 2, Nivel 3)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from typing import List

from socratic.analyzer import StudyNotesAnalysis, TopicSection


@dataclass
class SocraticQuestion:
    tier: int
    tier_label: str
    question: str
    goal: str

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class TopicStudyPlan:
    title: str
    definitions_detected: int
    formulas_detected: int
    concepts: List[str] = field(default_factory=list)
    formulas: List[str] = field(default_factory=list)
    questions: List[SocraticQuestion] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "definitions_detected": self.definitions_detected,
            "formulas_detected": self.formulas_detected,
            "concepts": list(self.concepts),
            "formulas": list(self.formulas),
            "questions": [q.to_dict() for q in self.questions],
        }


@dataclass
class StudyPlan:
    source_name: str
    document_title: str
    keyword: str
    summary: dict
    topics: List[TopicStudyPlan] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "source_name": self.source_name,
            "document_title": self.document_title,
            "keyword": self.keyword,
            "summary": dict(self.summary),
            "topics": [t.to_dict() for t in self.topics],
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, indent=indent)


def _build_questions_for_topic(topic: TopicSection) -> List[SocraticQuestion]:
    questions: List[SocraticQuestion] = []

    primary_term = (
        topic.definitions[0].term
        if topic.definitions
        else (topic.concepts[0] if topic.concepts else topic.title)
    )
    secondary_term = (
        topic.definitions[1].term
        if len(topic.definitions) > 1
        else (topic.concepts[1] if len(topic.concepts) > 1 else None)
    )
    primary_formula = topic.formulas[0] if topic.formulas else None

    # Nivel 1 — Comprensión
    if topic.definitions:
        questions.append(
            SocraticQuestion(
                tier=1,
                tier_label="Nivel 1 (Comprensión)",
                question=(
                    f"Sin leer tus apuntes, ¿cómo explicarías con tus propias palabras qué es "
                    f"'{primary_term}' y qué problema resuelve dentro de '{topic.title}'?"
                ),
                goal="Verificar intuición y comprensión conceptual sin memorización literal.",
            )
        )
    else:
        questions.append(
            SocraticQuestion(
                tier=1,
                tier_label="Nivel 1 (Comprensión)",
                question=(
                    f"¿Cuál es la idea central de '{topic.title}' y qué conceptos previos "
                    f"necesitas dominar para entenderla?"
                ),
                goal="Activar conocimiento previo y resumir la idea núcleo.",
            )
        )

    if primary_formula:
        questions.append(
            SocraticQuestion(
                tier=1,
                tier_label="Nivel 1 (Comprensión)",
                question=(
                    f"Observa la expresión `{primary_formula}`: ¿qué representa físicamente o "
                    f"geométricamente cada término o variable que aparece ahí?"
                ),
                goal="Conectar la notación simbólica con su significado real.",
            )
        )

    # Nivel 2 — Aplicación
    if primary_formula:
        questions.append(
            SocraticQuestion(
                tier=2,
                tier_label="Nivel 2 (Aplicación)",
                question=(
                    f"Si te dan un ejercicio nuevo sobre '{topic.title}' donde debes usar "
                    f"`{primary_formula}`, ¿qué datos comprobarías primero antes de empezar a calcular y cuál sería tu primer paso?"
                ),
                goal="Practicar selección de método y planteamiento paso a paso.",
            )
        )
    elif secondary_term:
        questions.append(
            SocraticQuestion(
                tier=2,
                tier_label="Nivel 2 (Aplicación)",
                question=(
                    f"¿Cómo se relacionan '{primary_term}' y '{secondary_term}' en un problema práctico? "
                    f"Construye un ejemplo mínimo donde ambos intervengan."
                ),
                goal="Transferir conceptos a un caso concreto.",
            )
        )
    else:
        questions.append(
            SocraticQuestion(
                tier=2,
                tier_label="Nivel 2 (Aplicación)",
                question=(
                    f"Propón un ejercicio breve de '{topic.title}' y describe qué estrategia "
                    f"seguirías para resolverlo sin hacer cuentas todavía."
                ),
                goal="Fomentar modelado y estrategia antes del cálculo mecánico.",
            )
        )

    # Nivel 3 — Caso borde / Examen
    if primary_formula:
        questions.append(
            SocraticQuestion(
                tier=3,
                tier_label="Nivel 3 (Caso borde / Examen)",
                question=(
                    f"¿Qué hipótesis o condición de '{topic.title}' podría fallar al aplicar "
                    f"`{primary_formula}` (por ejemplo: división por cero, discontinuidad, no derivabilidad o cambio de dominio)? "
                    f"Da un contraejemplo o trampa típica de parcial."
                ),
                goal="Detectar condiciones de frontera, hipótesis ocultas y errores frecuentes de examen.",
            )
        )
    else:
        questions.append(
            SocraticQuestion(
                tier=3,
                tier_label="Nivel 3 (Caso borde / Examen)",
                question=(
                    f"¿En qué caso límite o supuesto de '{topic.title}' el resultado esperado "
                    f"deja de cumplirse o cambia de comportamiento? ¿Cómo lo detectarías en un examen?"
                ),
                goal="Evaluar pensamiento crítico ante casos borde y contraejemplos.",
            )
        )

    return questions


def generate_study_plan(analysis: StudyNotesAnalysis) -> StudyPlan:
    """Build a tiered Socratic study plan from analyzed notes."""
    topic_plans: List[TopicStudyPlan] = []
    for topic in analysis.topics:
        questions = _build_questions_for_topic(topic)
        topic_plans.append(
            TopicStudyPlan(
                title=topic.title,
                definitions_detected=len(topic.definitions),
                formulas_detected=len(topic.formulas),
                concepts=list(topic.concepts),
                formulas=list(topic.formulas),
                questions=questions,
            )
        )

    summary = {
        "topics_count": len(topic_plans),
        "definitions_count": analysis.total_definitions,
        "formulas_count": analysis.total_formulas,
        "concepts_count": analysis.total_concepts,
        "questions_count": sum(len(t.questions) for t in topic_plans),
    }

    return StudyPlan(
        source_name=analysis.source_name,
        document_title=analysis.document_title,
        keyword="ESTUDIA",
        summary=summary,
        topics=topic_plans,
    )


def format_study_plan_text(plan: StudyPlan) -> str:
    """Format a StudyPlan into readable Markdown/text for terminal output."""
    lines: List[str] = [
        f"# Plan de Estudio Socrático: {plan.document_title}",
        f"Fuente: {plan.source_name} | Modo: {plan.keyword} (0% trampa, 100% razonamiento activo)",
        (
            f"Resumen detectado: {plan.summary['topics_count']} temas, "
            f"{plan.summary['definitions_count']} definiciones, "
            f"{plan.summary['formulas_count']} fórmulas/expresiones, "
            f"{plan.summary['questions_count']} preguntas socráticas."
        ),
        "",
    ]

    for idx, topic in enumerate(plan.topics, start=1):
        lines.append(f"## Tema {idx}: {topic.title}")
        if topic.concepts:
            lines.append(f"- Conceptos clave: {', '.join(topic.concepts[:8])}")
        if topic.formulas:
            lines.append(f"- Fórmulas/Expresiones: {' | '.join(topic.formulas[:5])}")
        lines.append("")
        for q in topic.questions:
            lines.append(f"  [{q.tier_label}] {q.question}")
            lines.append(f"    -> Objetivo: {q.goal}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
