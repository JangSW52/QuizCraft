"""Exercise the official phase flags, diagnostics, and HTML backend."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CASES = (
    ("lex", "STRING", "lexer_error", "LEX001"),
    ("parse", 'Quiz("Compiler', "parser_error", "PAR001"),
    ("sema", "Question Symbol Table:", "semantic_error", "SEM004"),
    ("ir", "TOTAL_POINTS", "ir_error", "IR001"),
)


def invoke(*args, encoding="utf-8"):
    return subprocess.run(
        [sys.executable, "-m", "src.cli", *map(str, args)],
        cwd=ROOT, capture_output=True, text=True, encoding=encoding, timeout=10,
        env={**os.environ, "PYTHONIOENCODING": encoding},
    )


def demo_results():
    for phase, marker, invalid, code in CASES:
        for stem, status, expected in (
            ("simple", 0, marker), ("medium", 0, marker),
            (invalid, 2, f"error[{code}]:"),
        ):
            path = f"tests/{stem}.quiz"
            result = invoke("--phase", phase, path)
            actual = result.stdout if status == 0 else result.stderr
            other = result.stderr if status == 0 else result.stdout
            ok = (
                result.returncode == status and expected in actual
                and not other and "Traceback" not in actual
            )
            yield phase, path, status, result, ok


class CompilerTests(unittest.TestCase):
    def check_error(self, phase, path, code):
        result = invoke("--phase", phase, path)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, "")
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertRegex(result.stderr, rf":\d+:\d+: error\[{code}\]: ")

    def test_demo_matrix(self):
        for phase, path, _, result, ok in demo_results():
            self.assertTrue(ok, (phase, path, result.stdout, result.stderr))

    def test_example_outputs(self):
        path = "tests/simple.quiz"
        tokens = invoke("--phase", "lex", path).stdout
        self.assertIn("1:1 QUIZ('quiz')", tokens)
        self.assertIn("EOF('')", tokens)
        tree = invoke("--phase", "parse", path).stdout
        self.assertIn('Option("A", "Lexer")', tree)
        symbols = invoke("--phase", "sema", path).stdout
        self.assertIn('"points": 10', symbols)
        ir = invoke("--phase", "ir", path).stdout.splitlines()
        self.assertIn("ANSWER A INDEX 0", ir)
        self.assertIn("TOTAL_POINTS 10", ir)

    def test_semantic_and_ir_errors(self):
        for stem, code in (("negative_points", "SEM005"), ("duplicate_question", "SEM001")):
            self.check_error("sema", f"tests/{stem}.quiz", code)
        self.assertEqual(invoke("--phase", "sema", "tests/ir_error.quiz").returncode, 0)
        self.check_error("ir", "tests/ir_error.quiz", "IR001")

    def test_boundary_cases(self):
        sample = (ROOT / "tests/simple.quiz").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "case.src"
            self.check_error("ir", path, "IO001")
            for text, code in (
                ("", "PAR002"),
                ("@garbage", "LEX001"),
                (sample.replace('"Lexer"', r'"\q"'), "PAR003"),
                (sample.replace('option "B": "Parser";', ""), "SEM002"),
                (sample.replace('option "B"', 'option "A"'), "SEM003"),
                (sample.replace("10;", "9" * 5000 + ";"), "IR001"),
            ):
                path.write_text(text, encoding="utf-8")
                self.check_error("ir", path, code)
            path.write_bytes(b"\xff")
            self.check_error("ir", path, "IO001")
            path.write_text(sample.replace("Compiler Basics", "컴파일러"), encoding="utf-8-sig")
            result = invoke("--phase", "ir", path, encoding="ascii")
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_html(self):
        sample = (ROOT / "tests/simple.quiz").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "case.src"
            path.write_text(sample.replace('"Lexer"', '"<Lexer>"'), encoding="utf-8")
            result = invoke("--compile", path)
            self.assertEqual(result.returncode, 0, result.stderr)
            html = (path.parent / "Compiler_Basics.html").read_text(encoding="utf-8")
            self.assertIn("<title>Compiler Basics</title>", html)
            self.assertIn('data-answer="0" data-points="10"', html)
            self.assertIn("&lt;Lexer&gt;", html)


def show_demo():
    passed = total = 0
    for phase, path, status, result, ok in demo_results():
        passed += ok
        total += 1
        print(f"{'PASS' if ok else 'FAIL'} {phase:5} {path:26} exit {result.returncode}/{status}")
        if status or not ok:
            print((result.stderr or result.stdout).rstrip())
    print(f"\n{passed}/{total} demo cases passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["--demo"]:
        sys.exit(show_demo())
    unittest.main(verbosity=2)
