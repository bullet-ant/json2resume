import json
import shutil
import subprocess
import sys

import pytest

from build import ROOT, Url, render, to_latex


def test_escapes_latex_specials():
    assert to_latex("50% of R&D_x #1 $5") == r"50\% of R\&D\_x \#1 \$5"
    assert to_latex(r"\input{x}") == r"\textbackslash{}input\{x\}"


def test_bold():
    assert to_latex("a **b & c** d") == r"a \textbf{b \& c} d"


def test_url_keeps_tilde():
    assert to_latex(Url("example.com/~jane_d")) == r"example.com/~jane\_d"


def test_url_cannot_inject_latex():
    assert to_latex(Url(r"x}{\input{f}}")) == r"x\%7D\%7B\%5Cinput\%7Bf\%7D\%7D"


def test_icons_key_in_data_is_ignored():
    assert "fontawesome" not in render({"name": "Jane Doe", "icons": True}, icons=False)


def test_only_name_is_required():
    tex = render({"name": "Jane Doe"}, icons=False)
    assert "Jane Doe" in tex
    assert r"\section{" not in tex


def test_example_renders_every_section():
    data = json.loads((ROOT / "example.json").read_text(encoding="utf-8"))
    tex = render(data, icons=False)
    for section in ("Summary", "Experience", "Technical Skills", "Projects", "Education"):
        assert rf"\section{{{section}}}" in tex


@pytest.mark.skipif(not shutil.which("tectonic"), reason="tectonic is not installed")
@pytest.mark.parametrize("flags", [[], ["--icons"]])
def test_builds_pdf(tmp_path, flags):
    out = tmp_path / "out" / "resume.pdf"
    cmd = [sys.executable, ROOT / "build.py", ROOT / "example.json", "-o", out, *flags]
    subprocess.run(cmd, check=True)
    assert out.read_bytes().startswith(b"%PDF")
