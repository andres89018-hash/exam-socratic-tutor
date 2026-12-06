"""Command-line interface for exam-socratic-tutor."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import List, Optional

from socratic import __version__
from socratic.analyzer import analyze_notes
from socratic.planner import format_study_plan_text, generate_study_plan
from socratic.prompt_builder import build_socratic_prompt


def _read_notes_file(file_path: str) -> tuple[str, str]:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"No se encontró el archivo de apuntes: {file_path}")
    if not path.is_file():
        raise IsADirectoryError(f"La ruta no es un archivo válido: {file_path}")
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        raise ValueError(f"El archivo de apuntes está vacío: {file_path}")
    return path.name, content


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="socratic",
        description="Tutor socrático offline para estudiar apuntes (.md/.txt) sin hacer trampa.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    plan_parser = subparsers.add_parser(
        "plan",
        help="Genera un plan de estudio activo con preguntas socráticas escalonadas.",
    )
    plan_parser.add_argument(
        "file",
        help="Ruta al archivo de apuntes (.md o .txt).",
    )
    plan_parser.add_argument(
        "--json",
        action="store_true",
        help="Imprime el plan de estudio en formato JSON estructurado.",
    )

    prompt_parser = subparsers.add_parser(
        "prompt",
        help="Genera un System Prompt socrático anti-trampa listo para pegar en cualquier LLM.",
    )
    prompt_parser.add_argument(
        "file",
        help="Ruta al archivo de apuntes (.md o .txt).",
    )

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        source_name, content = _read_notes_file(args.file)
    except (OSError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    analysis = analyze_notes(content, source_name=source_name)

    if args.command == "plan":
        plan = generate_study_plan(analysis)
        if args.json:
            print(plan.to_json())
        else:
            print(format_study_plan_text(plan), end="")
        return 0

    if args.command == "prompt":
        print(build_socratic_prompt(analysis), end="")
        return 0

    parser.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
