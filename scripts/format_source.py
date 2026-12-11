"""Format maintained source files and verify Python syntax trees are unchanged.

One-time tools can be installed with:
python -m pip install --target .format-deps black djlint jsbeautifier cssbeautifier
"""

from pathlib import Path
import ast
import subprocess
import sys
import re

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / ".format-deps"
sys.path.insert(0, str(TOOLS))


def main():
    import black
    import cssbeautifier
    import jsbeautifier

    python_files = [ROOT / "manage.py"]
    for directory in ["config", "movies", "scripts"]:
        python_files.extend(sorted((ROOT / directory).rglob("*.py")))

    changed_python = 0
    for path in python_files:
        original = path.read_text(encoding="utf-8")
        formatted = (
            black.format_str(original or "\n", mode=black.Mode(line_length=88))
            if original.strip()
            else original
        )
        assert ast.dump(ast.parse(original)) == ast.dump(ast.parse(formatted)), path
        if formatted != original:
            path.write_text(formatted, encoding="utf-8", newline="\n")
            changed_python += 1

    javascript_files = list((ROOT / "static").rglob("*.js"))
    javascript_files.extend((ROOT / "scripts").glob("*.js"))
    javascript_files.extend((ROOT / "scripts").glob("*.cjs"))
    options = jsbeautifier.default_options()
    options.indent_size = 2
    options.wrap_line_length = 100
    options.end_with_newline = True
    options.preserve_newlines = True
    for path in javascript_files:
        original = path.read_text(encoding="utf-8")
        path.write_text(
            jsbeautifier.beautify(original, options), encoding="utf-8", newline="\n"
        )

    options = cssbeautifier.default_options()
    options.indent_size = 2
    options.end_with_newline = True
    for path in (ROOT / "static").rglob("*.css"):
        original = path.read_text(encoding="utf-8")
        path.write_text(
            cssbeautifier.beautify(original, options), encoding="utf-8", newline="\n"
        )

    # Split compact HTML/Django boundaries first. Keep whole HTML tags atomic
    # so conditional attributes and quoted template expressions stay intact.
    token_pattern = re.compile(r"""<(?:[^>"']|"[^"]*"|'[^']*')*>|\{%[\s\S]*?%\}""")
    containers = {
        "html",
        "head",
        "body",
        "header",
        "nav",
        "main",
        "footer",
        "div",
        "section",
        "article",
        "aside",
        "form",
        "fieldset",
        "select",
        "dl",
        "ul",
        "ol",
    }
    leaves = {
        "p",
        "h1",
        "h2",
        "h3",
        "h4",
        "label",
        "legend",
        "dt",
        "dd",
        "li",
        "option",
    }
    voids = {"input", "img", "meta", "link"}
    for path in (ROOT / "templates").rglob("*.html"):
        original = path.read_text(encoding="utf-8")

        def split_token(match):
            token = match.group()
            if token.startswith("{%"):
                return "\n" + token + "\n"
            tag = re.match(r"</?([a-zA-Z][\w-]*)", token)
            if not tag:
                return token
            name = tag.group(1).lower()
            if name in containers or name in voids:
                return "\n" + token + "\n"
            if name in leaves:
                return token + "\n" if token.startswith("</") else "\n" + token
            return token

        prepared = token_pattern.sub(split_token, original)
        prepared = re.sub(r"\n[ \t]*\n+", "\n", prepared)
        path.write_text(prepared, encoding="utf-8", newline="\n")

    environment = __import__("os").environ.copy()
    environment["PYTHONPATH"] = str(TOOLS)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "djlint",
            str(ROOT / "templates"),
            "--profile",
            "django",
            "--reformat",
            "--indent",
            "2",
            "--max-line-length",
            "100",
            "--format-css",
            "--format-js",
            "--quiet",
        ],
        env=environment,
        cwd=ROOT,
        check=False,
    )
    print(f"Formatted {changed_python} Python files, CSS, JavaScript, and templates.")
    print("All Python syntax trees are unchanged.")


if __name__ == "__main__":
    main()
