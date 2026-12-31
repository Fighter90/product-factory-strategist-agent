"""pyproject обещает Python 3.9: на нём работает системный python3 в macOS."""
from __future__ import annotations

import io
import sys
import tokenize
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipIf(sys.version_info < (3, 12), "на старом Python файл с ошибкой просто не импортируется")
class Python39Syntax(unittest.TestCase):
    def test_no_nested_quotes_in_fstrings(self):
        """До 3.12 внутри f"…" нельзя повторить ту же кавычку и поставить обратную черту в выражении."""
        bad = []
        files = [*ROOT.glob("tools/**/*.py"), *ROOT.glob("scripts/*.py"), *ROOT.glob("qa/**/*.py"), *ROOT.glob(".claude/hooks/*.py")]
        self.assertGreater(len(files), 20)
        for f in files:
            stack: list[str] = []
            for tok in tokenize.generate_tokens(io.StringIO(f.read_text(encoding="utf-8")).readline):
                name = tokenize.tok_name[tok.type]
                if name in ("FSTRING_START", "STRING") and stack:
                    quote = tok.string.lstrip("rRbBfFuU")
                    if any(quote.startswith(q) for q in stack) or (name == "STRING" and "\\" in tok.string):
                        bad.append(f"{f.relative_to(ROOT)}:{tok.start[0]}")
                if name == "FSTRING_START":
                    stack.append(tok.string.lstrip("rRfF"))
                elif name == "FSTRING_END":
                    stack.pop()
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
