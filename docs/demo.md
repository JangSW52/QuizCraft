# QuizCraft Zoom demo

Before the call, install the dependencies and open the terminal, GitHub, and the docs folder. Show the submitted commit on GitHub and compare it with `git rev-parse HEAD` in the demo clone. Run from that clone and keep new inputs and generated HTML outside it.

| Time | Presenter | Demo |
|---|---|---|
| 0–1 min | 1 | Explain QuizScript and show the sample input on GitHub |
| 1–2 min | 1 | Run the lexer and show kind, text, line and column |
| 2–4 min | 1 | Run the parser and point out quiz, question and field nesting |
| 4–6 min | 2 | Show `docs/errors.md` and run the three semantic failures |
| 6–8 min | 2 | Run IR and explain the resolved answer index. If time permits, open generated HTML |
| 8–9 min | 2 | Run the instructor-provided input using the requested phase |
| 9–10 min | Both | Explain code and AI use separately |

```bash
./run.sh --phase lex tests/simple.quiz
./run.sh --phase parse tests/simple.quiz
./run.sh --phase sema tests/simple.quiz
./run.sh --phase sema tests/semantic_error.quiz
./run.sh --phase sema tests/negative_points.quiz
./run.sh --phase sema tests/duplicate_question.quiz
./run.sh --phase ir tests/simple.quiz
./run.sh --compile tests/simple.quiz -o ../Compiler_Basics.html
```

Use `python tests/run_tests.py --demo` during rehearsal for the easy, medium
and invalid cases in each of the four stages. For a live syntax test use
`--phase parse`. For a live semantics test use `--phase sema`. Run
`echo $?` immediately after the compiler to show its exit status.
