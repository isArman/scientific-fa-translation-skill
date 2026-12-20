"""Read literal TeX inclusions relative to the document's build directory."""
from pathlib import Path
import re

TOKEN = re.compile(
    r"(?<!\\)%[^\n]*"
    r"|\\begin\{(verbatim\*?|Verbatim|lstlisting|minted)\}.*?\\end\{\1\}"
    r"|\\verb\*?([^\w\s]).*?\2"
    r"|(?<!\\)\\(?:input|include)\b\s*(?:\{([^{}\n]+)\}|([^\s%{}]+))",
    re.S,
)


def read_tex(path: Path) -> tuple[str, list[tuple[Path, int]]]:
    """Return the assembled text and the original file and line for each line."""
    root = path.resolve().parent
    locations = []
    chunks = []

    def append(text, file, start):
        for offset, line in enumerate(text.splitlines(keepends=True)):
            if not chunks or chunks[-1].endswith("\n"):
                locations.append((file, start + offset))
            chunks.append(line)

    def visit(file, stack):
        file = file.resolve()
        if not file.is_relative_to(root) or file.suffix.lower() not in (".tex", ".ltx"):
            raise ValueError(f"expected a TeX source under {root}: {file}")
        if file in stack:
            raise ValueError(f"recursive TeX inclusion: {file}")
        text = file.read_text(encoding="utf-8")
        cursor = 0
        line = 1
        for match in TOKEN.finditer(text):
            name = match[3] or match[4]
            if not name:
                continue
            prefix = text[cursor:match.start()]
            append(prefix, file, line)
            line += prefix.count("\n") + match[0].count("\n")
            child = root / name.strip()
            if child.suffix.lower() not in (".tex", ".ltx"):
                child = Path(str(child) + ".tex")
            visit(child, stack + (file,))
            cursor = match.end()
        append(text[cursor:], file, line)

    visit(path, ())
    return "".join(chunks), locations
