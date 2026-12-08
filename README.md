# QuizCraft

QuizCraft compiles QuizScript into a self-contained HTML quiz. It uses Python 3.10+ and Lark.

```bash
python -m pip install -r requirements.txt
./run.sh --phase lex tests/simple.quiz
./run.sh --phase parse tests/simple.quiz
./run.sh --phase sema tests/simple.quiz
./run.sh --phase ir tests/simple.quiz
./run.sh --compile tests/simple.quiz -o ../Compiler_Basics.html
python tests/run_tests.py --demo
python tests/run_tests.py
```

On Windows, use Git Bash for `run.sh` or replace `./run.sh` with `python -m src.cli`.
Open the generated page and choose A (Lexer) to score 10/10. Without `-o`, compilation
writes to a title-derived HTML filename beside the source.

## QuizScript example

```text
quiz "Compiler Basics" {
    question "Q1" {
        text: "Which compiler phase creates tokens?";
        option "A": "Lexer";
        option "B": "Parser";
        answer: "A";
        points: 10;
    }
}
```

A quiz has a quoted title and one or more questions. A question has an ID, text,
options, an answer and integer points in that order. Quoted strings accept JSON
escapes. IDs and labels are case sensitive.

- **Lex** reports token kinds, text and one-based source positions, including EOF.
- **Parse** displays the nested quiz, question and field AST.
- **Sema** checks unique question IDs, at least two options, unique labels, answer references and positive points. It prints the question symbol table.
- **IR** lowers the validated AST to quiz and question records. The answer line shows its source label and resolved zero-based index. The backend uses the index for grading and the total for score display.

See [diagnostics](docs/errors.md), the [Zoom runbook](docs/demo.md) and [AI usage](docs/AI_USAGE.md).
