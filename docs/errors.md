# Diagnostic reference

Successful commands exit with status 0. Invalid input and CLI usage errors exit with status 2. Diagnostics go to standard error. Source diagnostics include the path and one-based line and column. CLI usage errors print usage and a message from argparse.

| Code | Message | Trigger |
| --- | --- | --- |
| LEX001 | Unexpected character | A character cannot be tokenized |
| PAR001 | Unexpected token | The token or end of input violates the grammar |
| PAR002 | Input is empty | The input is empty or contains only whitespace |
| PAR003 | Invalid string escape or character | A quoted token contains an invalid JSON escape or invalid Unicode |
| SEM001 | Duplicate question ID | A question ID occurs more than once |
| SEM002 | A question needs at least two options | A question has zero or one option |
| SEM003 | Duplicate option ID | An option ID occurs more than once within a question |
| SEM004 | Answer does not reference an option | The answer ID is absent from the question's options |
| SEM005 | Points must be positive | A question is worth zero or negative points |
| IR001 | Total points exceed the JavaScript safe integer range | The HTML target cannot represent the cumulative score as an exact safe integer |
| IO001 | Cannot read UTF-8 input | Input is missing, inaccessible, or invalid UTF-8 |
| IO002 | Cannot write HTML | The output path cannot be written |

Example

```text
tests/semantic_error.quiz:6:17: error[SEM004]: Answer does not reference an option: 'C'
```
