"""Unit tests for exam-socratic-tutor."""

from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

from socratic.analyzer import analyze_notes
from socratic.cli import main
from socratic.planner import format_study_plan_text, generate_study_plan
from socratic.prompt_builder import build_socratic_prompt


REPO_ROOT = Path(__file__).resolve().parent.parent
EXAMPLE_MD = REPO_ROOT / "examples" / "calculo-ejemplo.md"


class AnalyzerTests(unittest.TestCase):
    def test_analyze_markdown_notes(self) -> None:
        text = EXAMPLE_MD.read_text(encoding="utf-8")
        analysis = analyze_notes(text, source_name="calculo-ejemplo.md")

        self.assertEqual(analysis.document_title, "Cálculo Diferencial e Integral — Apuntes de Parcial")
        self.assertEqual(len(analysis.topics), 4)
        self.assertGreaterEqual(analysis.total_definitions, 4)
        self.assertGreaterEqual(analysis.total_formulas, 4)
        self.assertIn("Límites y Continuidad", analysis.topics[0].title)

    def test_analyze_plain_text_notes(self) -> None:
        txt = (
            "1. Circuitos Resistivos\n"
            "Ley de Ohm: Relación lineal entre voltaje, corriente y resistencia.\n"
            "V = I * R\n\n"
            "2. LEYES DE KIRCHHOFF\n"
            "Ley de nodos: La suma algebraica de corrientes en un nodo es cero.\n"
            "∑ I_k = 0\n"
        )
        analysis = analyze_notes(txt, source_name="circuitos.txt")

        self.assertEqual(len(analysis.topics), 2)
        self.assertEqual(analysis.topics[0].title, "1. Circuitos Resistivos")
        self.assertGreaterEqual(analysis.total_definitions, 2)
        self.assertGreaterEqual(analysis.total_formulas, 2)


class PlannerTests(unittest.TestCase):
    def test_plan_generates_all_three_tiers(self) -> None:
        text = EXAMPLE_MD.read_text(encoding="utf-8")
        analysis = analyze_notes(text, source_name="calculo-ejemplo.md")
        plan = generate_study_plan(analysis)

        self.assertEqual(plan.keyword, "ESTUDIA")
        self.assertEqual(len(plan.topics), 4)

        for topic in plan.topics:
            tiers = {q.tier for q in topic.questions}
            self.assertEqual(tiers, {1, 2, 3})

        rendered = format_study_plan_text(plan)
        self.assertIn("Nivel 1 (Comprensión)", rendered)
        self.assertIn("Nivel 2 (Aplicación)", rendered)
        self.assertIn("Nivel 3 (Caso borde / Examen)", rendered)

        parsed = json.loads(plan.to_json())
        self.assertEqual(parsed["keyword"], "ESTUDIA")
        self.assertEqual(parsed["summary"]["topics_count"], 4)


class PromptBuilderTests(unittest.TestCase):
    def test_prompt_contains_anticheat_rules_and_context(self) -> None:
        text = EXAMPLE_MD.read_text(encoding="utf-8")
        analysis = analyze_notes(text, source_name="calculo-ejemplo.md")
        prompt = build_socratic_prompt(analysis)

        self.assertIn("REGLAS ANTI-TRAMPA", prompt)
        self.assertIn("NUNCA des la respuesta directa", prompt)
        self.assertIn("Nivel 1 (Comprensión)", prompt)
        self.assertIn("Nivel 2 (Aplicación)", prompt)
        self.assertIn("Nivel 3 (Caso borde / Examen)", prompt)
        self.assertIn("Teorema del Valor Medio", prompt)
        self.assertIn("ESTUDIA", prompt)


class CliTests(unittest.TestCase):
    def test_cli_plan_json(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["plan", str(EXAMPLE_MD), "--json"])

        self.assertEqual(code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload["source_name"], "calculo-ejemplo.md")
        self.assertEqual(len(payload["topics"]), 4)

    def test_cli_prompt(self) -> None:
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            code = main(["prompt", str(EXAMPLE_MD)])

        self.assertEqual(code, 0)
        out = stdout.getvalue()
        self.assertIn("Tutor Socrático", out)
        self.assertIn("NUNCA des la respuesta directa", out)

    def test_cli_missing_file_returns_nonzero(self) -> None:
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = main(["plan", "no-existe-este-archivo.md"])

        self.assertEqual(code, 1)
        self.assertIn("Error:", stderr.getvalue())

    def test_cli_empty_file_returns_nonzero(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            empty_path = Path(tmpdir) / "vacio.txt"
            empty_path.write_text("   \n", encoding="utf-8")
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                code = main(["prompt", str(empty_path)])

        self.assertEqual(code, 1)
        self.assertIn("vacío", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
