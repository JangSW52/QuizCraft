"""Command-line entry point for each cumulative compiler stage."""

import argparse
import json
from pathlib import Path
import re
import sys

from .compiler import Diagnostic, format_ast, parse, tokenize
from .ir import build_ir, format_ir
from .render import render_html
from .semantic import analyze


def main():
    arguments = argparse.ArgumentParser(prog="QuizCraft")
    stages = arguments.add_mutually_exclusive_group()
    for stage in ("lexer", "parser", "semantic", "ir", "compile"):
        stages.add_argument(f"--{stage}", dest="stage", action="store_const", const=stage)
    phase_names = {"lex": "lexer", "parse": "parser", "sema": "semantic", "ir": "ir"}
    stages.add_argument("--phase", choices=phase_names)
    arguments.set_defaults(stage="compile")
    arguments.add_argument("source", type=Path)
    arguments.add_argument("-o", "--output", type=Path)
    args = arguments.parse_args()
    if args.phase:
        args.stage = phase_names[args.phase]
    if args.output and args.stage != "compile":
        arguments.error("--output requires compilation")

    try:
        source = args.source.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        print(f"{args.source}:1:1: error[IO001]: Cannot read UTF-8 input: {error}", file=sys.stderr)
        return 2

    try:
        tokens = tokenize(source)
        if args.stage == "lexer" and tokens:
            for token in tokens:
                print(f"{token.line}:{token.column} {token.type.removeprefix('_')}({str(token)!r})")
            line = source.count("\n") + 1
            column = len(source.rsplit("\n", 1)[-1]) + 1
            print(f"{line}:{column} EOF('')")
            return 0

        ast = parse(source, tokens)
        if args.stage == "parser":
            print(format_ast(ast))
            return 0

        questions, diagnostics = analyze(ast)
        if diagnostics:
            raise diagnostics[0]
        if args.stage == "semantic":
            table = {
                q.id: {"options": [option.id for option in q.options],
                       "answer": q.answer,
                       "points": int(q.point_digits) if len(q.point_digits) <= 16 else q.point_digits}
                for q in questions
            }
            print("Question Symbol Table:")
            print(json.dumps(table, indent=2, ensure_ascii=True))
            print(f"Semantic analysis passed for {len(questions)} question(s).")
            return 0

        quiz = build_ir(ast.title.value, questions)
        if args.stage == "ir":
            print(format_ir(quiz))
        else:
            title_slug = re.sub(r"[^\w-]+", "_", ast.title.value).strip("_")[:80]
            output = args.output or args.source.with_name(f"{title_slug or 'Quiz'}.html")
            try:
                if output.resolve() == args.source.resolve() or (
                    output.exists() and output.samefile(args.source)
                ):
                    arguments.error("output must differ from the source")
                output.write_text(render_html(quiz), encoding="utf-8")
            except (OSError, RuntimeError) as error:
                print(f"{output}:1:1: error[IO002]: Cannot write HTML: {error}", file=sys.stderr)
                return 2
            print(f"Generated {output}")
    except Diagnostic as error:
        print(f"{args.source}:{error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())
