"""Every Python file has a header docstring, and every source file says how to use it.

The course rubric asks for a header with usage information at the top of every
file. A source file (anything outside tests/) must show usage in its docstring:
a "Usage" section or a `python ...` command. Runnable modules (an
`if __name__ == "__main__":` block or a package's __main__.py) must show a command.
"""
import ast
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = {".venv", "venv", "data", "build", "__pycache__", ".git", "node_modules", "research_notes", "planning"}


def project_files():
    """Python files in the repository, without descending into data or environment folders."""
    found = []
    for folder, subfolders, files in os.walk(ROOT):
        subfolders[:] = [d for d in subfolders if d not in SKIP and not d.startswith(".")]
        found += [Path(folder, f) for f in files if f.endswith(".py")]
    return sorted(found)


class HeaderTests(unittest.TestCase):
    def test_every_file_has_a_docstring(self):
        missing = [str(p.relative_to(ROOT)) for p in project_files()
                   if not ast.get_docstring(ast.parse(p.read_text(encoding="utf-8")))]
        self.assertEqual(missing, [])

    def test_every_source_file_shows_usage(self):
        missing = []
        for p in project_files():
            if p.parts[-2] == "tests":
                continue
            doc = ast.get_docstring(ast.parse(p.read_text(encoding="utf-8"))) or ""
            if "Usage" not in doc and "python " not in doc:
                missing.append(str(p.relative_to(ROOT)))
        self.assertEqual(missing, [])

    def test_runnable_modules_show_a_command(self):
        missing = []
        for p in project_files():
            if p.parts[-2] == "tests":
                continue
            text = p.read_text(encoding="utf-8")
            if 'if __name__ == "__main__"' in text or "if __name__ == '__main__'" in text or p.name == "__main__.py":
                doc = ast.get_docstring(ast.parse(text)) or ""
                if "Usage" not in doc and "python " not in doc:
                    missing.append(str(p.relative_to(ROOT)))
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
