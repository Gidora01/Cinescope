"""Tidy adjacent inline controls and final CSS declarations after formatting."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent

for path in (ROOT / "templates").rglob("*.html"):
    text = path.read_text(encoding="utf-8")
    lines = []
    for line in text.splitlines():
        indent = re.match(r"\s*", line).group()
        line = re.sub(
            r"(</(?:a|button|span)>)(?=<(?:a|button|span)\b)",
            lambda match: match.group(1) + "\n" + indent,
            line,
        )
        lines.append(line)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

path = ROOT / "static/css/style.css"
text = path.read_text(encoding="utf-8")
text = re.sub(r"([^\s;{}])\n(\s*})", r"\1;\n\2", text)
path.write_text(text, encoding="utf-8", newline="\n")
print("Separated adjacent controls and completed CSS declaration punctuation.")
