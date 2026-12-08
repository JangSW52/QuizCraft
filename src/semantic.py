"""Validate the source language and extract structured questions."""

from dataclasses import dataclass

from lark import Token

from .compiler import Diagnostic, QuizAST, StringField


@dataclass(frozen=True)
class Option:
    id: str
    text: str


@dataclass(frozen=True)
class Question:
    id: str
    prompt: str
    options: tuple[Option, ...]
    answer: str
    point_digits: str
    points_line: int
    points_column: int


def analyze(quiz: QuizAST) -> tuple[list[Question], list[Diagnostic]]:
    questions = []
    diagnostics = []
    question_ids = set()

    def report(code: str, token: Token | StringField, detail: str = "") -> None:
        diagnostics.append(Diagnostic(code, token.line, token.column, detail))

    for question in quiz.questions:
        question_id = question.id
        answer = question.answer
        points = question.points

        if question_id.value in question_ids:
            report("SEM001", question_id, f": {question_id.value!r}")
        question_ids.add(question_id.value)
        if len(question.options) < 2:
            report("SEM002", question_id)

        option_ids = set()
        options = []
        for label, text in question.options:
            if label.value in option_ids:
                report("SEM003", label, f": {label.value!r}")
            option_ids.add(label.value)
            options.append(Option(label.value, text.value))

        if answer.value not in option_ids:
            report("SEM004", answer, f": {answer.value!r}")

        digits = str(points).lstrip("+-").lstrip("0")
        if str(points).startswith("-") or not digits:
            report("SEM005", points)

        questions.append(Question(
            id=question_id.value,
            prompt=question.text.value,
            options=tuple(options),
            answer=answer.value,
            point_digits=digits,
            points_line=points.line,
            points_column=points.column,
        ))

    return questions, diagnostics
