# AI Usage

1. **Tools and stages**  
   Our team designed the QuizScript input syntax and specified the expected output of each compiler phase. We used Codex to write and revise the Python/Lark implementation and tests based on that design.

2. **Where AI helped**  
   Codex helped prepare an easy valid input, a medium-difficulty valid input, and an invalid input for each compiler phase. This let us run the same input through multiple phases and check whether each phase produced the expected output and exit code.

3. **What AI got wrong and how we corrected it**  
   The initial implementation used a different QuizScript syntax from our proposal and did not support the instructor's required `--phase` option. We identified these differences by comparing the implementation with our submitted example and the demo checklist. We then revised it to support `question` blocks inside a `quiz` block and to accept the required phase commands.

4. **How we tested**  
   We used the `Compiler Basics` example that our team wrote for the proposal as the reference input. We used Codex to write additional valid and invalid inputs and the automated tests. All 12 demo cases passed. For example, `answer: "C";` passes parsing, but if the question has no option C, semantic analysis reports `SEM004` and exits with code 2.

5. **Files we will explain during the demo Q&A**  
   In `src/quiz.lark`, we will explain how questions are nested inside a quiz and how the grammar defines each field. In `src/semantic.py`, we will explain how the compiler detects duplicate question IDs and checks that the answer label matches an option in the same question.
