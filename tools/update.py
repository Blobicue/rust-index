"""Temporary stand-in, to test that the monthly job can open a pull request."""
from pathlib import Path
p = Path(__file__).resolve().parent.parent / "README.md"
s = p.read_text(encoding="utf-8")
p.write_text(s.replace("<!-- popular -->1,269", "<!-- popular -->1,268"), encoding="utf-8")
