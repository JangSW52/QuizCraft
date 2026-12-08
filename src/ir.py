"""Lower validated questions into the representation used by the HTML backend."""

import json
import re

from .compiler import Diagnostic
from .semantic import Question

MAX_SCORE = 2**53 - 1


def build_ir(title: str, questions: list[Question]) -> dict:
    """Resolve labels to zero-based choice indexes and compute exact totals."""
    lowered = []
    total_points = 0
    for question in questions:
        digits = question.point_digits
        # Check length first so even huge inputs get a source diagnostic.
        if len(digits) > len(str(MAX_SCORE)) or total_points + int(digits) > MAX_SCORE:
            raise Diagnostic("IR001", question.points_line, question.points_column)
        points = int(digits)
        total_points += points

        choice_ids = [option.id for option in question.options]
        lowered.append({
            "id": question.id,
            "prompt": question.prompt,
            "choices": [option.text for option in question.options],
            "labels": choice_ids,
            "correct_index": choice_ids.index(question.answer),
            "points": points,
        })

    return {"title": title, "questions": lowered, "total_points": total_points}


def format_ir(quiz: dict) -> str:
    def operand(value):
        if re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", value):
            return value
        return json.dumps(value, ensure_ascii=False)

    lines = ["QUIZ " + json.dumps(quiz["title"], ensure_ascii=False)]
    for question in quiz["questions"]:
        lines.append("QUESTION " + operand(question["id"]))
        lines.append("TEXT " + json.dumps(question["prompt"], ensure_ascii=False))
        for label, choice in zip(question["labels"], question["choices"]):
            lines.append(f"OPTION {operand(label)} {json.dumps(choice, ensure_ascii=False)}")
        index = question["correct_index"]
        lines.append(f"ANSWER {operand(question['labels'][index])} INDEX {index}")
        lines.append(f"POINTS {question['points']}")
        lines.append("END_QUESTION")
    lines.append(f"TOTAL_POINTS {quiz['total_points']}")
    lines.append("END_QUIZ")
    return "\n".join(lines)
