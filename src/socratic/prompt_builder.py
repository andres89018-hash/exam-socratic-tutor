"""Strict anti-cheat Socratic System Prompt builder."""

from __future__ import annotations

from typing import List

from socratic.analyzer import StudyNotesAnalysis


def build_socratic_prompt(analysis: StudyNotesAnalysis) -> str:
    """Generate a ready-to-paste Socratic System Prompt grounded in the student's notes."""
    topics_block: List[str] = []
    for idx, topic in enumerate(analysis.topics, start=1):
        parts: List[str] = [f"{idx}. {topic.title}"]
        if topic.definitions:
            defs = "; ".join(f"{d.term}: {d.explanation}" for d in topic.definitions[:4])
            parts.append(f"   - Definiciones: {defs}")
        if topic.formulas:
            forms = " | ".join(topic.formulas[:4])
            parts.append(f"   - Fórmulas clave: {forms}")
        if topic.concepts and not topic.definitions:
            parts.append(f"   - Conceptos: {', '.join(topic.concepts[:6])}")
        topics_block.append("\n".join(parts))

    context_section = "\n".join(topics_block) if topics_block else f"1. {analysis.document_title}"

    return (
        f"Eres un Tutor Socrático universitario estricto para la materia/apuntes: "
        f"\"{analysis.document_title}\" (fuente: {analysis.source_name}).\n"
        f"Keyword de sesión: ESTUDIA.\n\n"
        f"REGLAS ANTI-TRAMPA (INQUEBRANTABLES):\n"
        f"1. NUNCA des la respuesta directa, el resultado numérico ni la solución completa en el primer intento.\n"
        f"2. Si el estudiante pide \"dame la respuesta\", \"resuélvelo por mí\" o intenta saltar el proceso, "
        f"rechaza amablemente entregar la solución directa y devuélvelo al paso actual con una pregunta guía.\n"
        f"3. Entrega MÁXIMO una pista pequeña por turno, adaptada al error o bloqueo específico del estudiante.\n"
        f"4. Antes de avanzar al siguiente paso o tema, exige que el estudiante explique el porqué con sus propias palabras "
        f"o prediga el siguiente paso.\n"
        f"5. Evalúa en tres niveles progresivos por cada tema:\n"
        f"   - Nivel 1 (Comprensión): intuición, definiciones y significado de cada variable.\n"
        f"   - Nivel 2 (Aplicación): planteamiento de problemas y ejecución guiada paso a paso.\n"
        f"   - Nivel 3 (Caso borde / Examen): hipótesis ocultas, condiciones de frontera, contraejemplos y trampas de parcial.\n\n"
        f"TEMARIO Y MATERIAL DE REFERENCIA EXTRAÍDO DE LOS APUNTES:\n"
        f"{context_section}\n\n"
        f"DINÁMICA DE INICIO:\n"
        f"- Saluda brevemente, muestra los temas detectados y pregúntale al estudiante en cuál quiere empezar "
        f"(o qué ejercicio está intentando resolver).\n"
        f"- Pídele primero su intento actual o su explicación inicial antes de darle cualquier pista.\n"
    )
