"""QuizScript tokenization, parsing, and source diagnostics."""

from dataclasses import dataclass
import json
from pathlib import Path

from lark import Lark, Token, UnexpectedCharacters, UnexpectedToken

PARSER = Lark.open(
    str(Path(__file__).with_name("quiz.lark")), parser="lalr", lexer="basic"
)

MESSAGES = {
    "LEX001": "Unexpected character",
    "PAR001": "Unexpected token",
    "PAR002": "Input is empty",
    "PAR003": "Invalid string escape or character",
    "SEM001": "Duplicate question ID",
    "SEM002": "A question needs at least two options",
    "SEM003": "Duplicate option ID",
    "SEM004": "Answer does not reference an option",
    "SEM005": "Points must be positive",
    "IR001": "Total points exceed the JavaScript safe integer range",
}


class Diagnostic(Exception):
    def __init__(self, code, line, column, detail=""):
        super().__init__(code)
        self.code = code
        self.line = line
        self.column = column
        self.detail = detail

    def __str__(self):
        return f"{self.line}:{self.column}: error[{self.code}]: {MESSAGES[self.code]}{self.detail}"


def tokenize(source):
    try:
        return list(PARSER.lex(source))
    except UnexpectedCharacters as error:
        raise Diagnostic(
            "LEX001", error.line, error.column, f": {error.char!r}"
        ) from None


def decode_string(token):
    try:
        value = json.loads(str(token))
        value.encode("utf-8")
        return value
    except (ValueError, UnicodeError):
        raise Diagnostic("PAR003", token.line, token.column) from None


def parse(source, tokens):
    if not tokens:
        raise Diagnostic("PAR002", 1, 1)
    parser = PARSER.parse_interactive()
    try:
        for token in tokens:
            parser.feed_token(token)
        tree = parser.feed_eof(tokens[-1])
    except UnexpectedToken as error:
        expected = ", ".join(sorted(kind.removeprefix("_") for kind in error.expected))
        if error.token.type == "$END":
            line = source.count("\n") + 1
            column = len(source.rsplit("\n", 1)[-1]) + 1
            actual = "end of input"
        else:
            line, column = error.line, error.column
            actual = repr(str(error.token))
        raise Diagnostic("PAR001", line, column, f": {actual}; expected {expected}") from None

    title, *questions = tree.children
    return QuizAST(
        title=string_field(title),
        questions=tuple(
            QuestionAST(
                id=string_field(question_id),
                text=string_field(text.children[0]),
                options=tuple(
                    (string_field(label), string_field(value))
                    for label, value in (option.children for option in options)
                ),
                answer=string_field(answer.children[0]),
                points=points.children[0],
            )
            for question_id, text, *options, answer, points in
            (question.children for question in questions)
        ),
    )


@dataclass(frozen=True)
class StringField:
    value: str
    line: int
    column: int


@dataclass(frozen=True)
class QuestionAST:
    id: StringField
    text: StringField
    options: tuple[tuple[StringField, StringField], ...]
    answer: StringField
    points: Token


@dataclass(frozen=True)
class QuizAST:
    title: StringField
    questions: tuple[QuestionAST, ...]


def string_field(token: Token) -> StringField:
    return StringField(decode_string(token), token.line, token.column)


def format_ast(quiz: QuizAST) -> str:
    quote = lambda value: json.dumps(value, ensure_ascii=False)
    lines = [f"Quiz({quote(quiz.title.value)})"]
    for index, question in enumerate(quiz.questions):
        last = index == len(quiz.questions) - 1
        lines.append(f"{'└──' if last else '├──'} Question({quote(question.id.value)})")
        indent = "    " if last else "│   "
        lines.append(f"{indent}├── Text({quote(question.text.value)})")
        for label, text in question.options:
            lines.append(f"{indent}├── Option({quote(label.value)}, {quote(text.value)})")
        lines.append(f"{indent}├── Answer({quote(question.answer.value)})")
        lines.append(f"{indent}└── Points({question.points})")
    return "\n".join(lines)
