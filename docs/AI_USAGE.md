# AI usage

1. **Tools and stages.** OpenAI Codex drafted the Python/Lark implementation, phase commands, HTML backend, test harness and documentation. The team supplied the QuizScript design and the instructor's demo requirements.
2. **Helpful example.** Codex built a repeatable set of good and bad inputs for all four phases. The demo command prints the expected and actual exit statuses for each case.
3. **Incorrect output and correction.** The first generated version used a different QuizScript syntax and accepted custom stage flags. Comparing it against the team's submitted design and demo checklist exposed those mismatches. The implementation was updated to accept the submitted quiz blocks and the official `--phase` commands.
4. **Testing.** The team's submitted Compiler Basics example is the hand-specified reference input. Codex added derived invalid inputs, a multi-question example, and CLI assertions for output, diagnostics and exit status.
5. **Files for the viva.** Review `src/quiz.lark` for field and nesting rules and `src/semantic.py` for the symbol checks. Both presenters should confirm which files they can explain line by line before the demo.
