# json2resume

Builds a resume PDF from a JSON file.

![Example resume](docs/example.png)

## Setup

You need Python 3 and [Tectonic](https://tectonic-typesetting.github.io/en-US/install.html),
which compiles the LaTeX. On macOS, `brew install tectonic` works. Then, from a
clone of this repo:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The first build needs an internet connection, because Tectonic downloads the
LaTeX packages it uses.

## Usage

```bash
cp example.json resume.json                 # then fill in your details
python build.py resume.json                 # writes resume.pdf next to the JSON
python build.py resume.json --icons         # icons in the contact line
python build.py resume.json -o out/jane.pdf # choose the output path
```

`example.json` shows every supported field. Only `name` is required; sections
you leave out are skipped.

- `**text**` becomes bold.
- LaTeX special characters (`%`, `&`, `#`, `_`, `$`, ...) are escaped for you.
- `website` has no `https://`. `github` and `linkedin` are usernames, and a
  project's `github` is `user/repo`.

The layout is in `template.tex.j2`.

Git ignores PDFs and every JSON file in the project root except `example.json`,
so your personal details don't get committed by accident.

## Docker

To skip the setup, use the prebuilt image. From the folder with your
`resume.json`:

```bash
docker run --rm -u "$(id -u):$(id -g)" -v "$PWD:/data" ghcr.io/bullet-ant/json2resume resume.json
```

It takes the same options as `build.py`. Paths are relative to the current
folder, which is the only one the container can see.

## Contributing

Issues and pull requests are welcome. Run the tests before you open one:

```bash
pip install pytest
python -m pytest
```

Use made-up details in bug reports, not your real resume.

## Credits

The layout is based on [Jake Gutierrez's resume template](https://github.com/jakegut/resume),
which is based on [sb2nov/resume](https://github.com/sb2nov/resume).

## License

[MIT](LICENSE)
