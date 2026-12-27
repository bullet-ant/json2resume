#!/usr/bin/env python3
"""Build a resume PDF from a JSON file: python build.py resume.json"""

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent

TEX_SPECIALS = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
    "%": r"\%",
    "&": r"\&",
    "#": r"\#",
    "_": r"\_",
    "$": r"\$",
    "—": "---",
    "→": r"$\rightarrow$",
}


class Url(str):
    """Marks a template value as a link target, which needs lighter escaping."""


def to_latex(value):
    """Escape every value the template prints, and turn **bold** into \\textbf{}."""
    if isinstance(value, Url):
        # Percent-encode everything else, so a link cannot smuggle in LaTeX commands
        return re.sub(r"([%&#_])", r"\\\1", quote(value, safe="/:?#[]@!&'()*+,;=~%"))
    text = "".join(TEX_SPECIALS.get(ch, ch) for ch in str(value))
    return re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)


def render(data: dict, icons: bool) -> str:
    env = Environment(
        loader=FileSystemLoader(ROOT),
        finalize=to_latex,
        block_start_string="<%",
        block_end_string="%>",
        variable_start_string="<<",
        variable_end_string=">>",
        comment_start_string="<#",
        comment_end_string="#>",
    )
    env.filters["url"] = Url
    return env.get_template("template.tex.j2").render({**data, "icons": icons})


def compile_pdf(tex: str, output: Path, **run_options) -> bool:
    """Compile LaTeX source to output. Extra options go to subprocess.run."""
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "resume.tex"
        source.write_text(tex, encoding="utf-8")
        if subprocess.run(["tectonic", "--untrusted", str(source)], **run_options).returncode:
            return False
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(source.with_suffix(".pdf"), output)
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a resume PDF from a JSON file.")
    parser.add_argument("json", type=Path, help="resume data")
    parser.add_argument("-o", "--output", type=Path, help="output PDF (default: next to the JSON)")
    parser.add_argument("--icons", action="store_true", help="add icons to the contact line")
    args = parser.parse_args()

    if not shutil.which("tectonic"):
        raise SystemExit("Error: tectonic is not installed (brew install tectonic)")
    try:
        data = json.loads(args.json.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"Error: cannot read {args.json}: {e}")
    if not isinstance(data, dict) or not data.get("name"):
        raise SystemExit(f'Error: {args.json} must be a JSON object with a "name"')

    output = args.output or args.json.with_suffix(".pdf")
    if not compile_pdf(render(data, args.icons), output):
        raise SystemExit("Error: tectonic failed (see output above)")
    print(f"Generated: {output}")


if __name__ == "__main__":
    main()
