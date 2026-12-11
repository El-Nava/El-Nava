"""Validate inline local Markdown references in the profile README."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]
INLINE_LINK = re.compile(r"(!?)\[([^\[\]\n]*)\]\(([^\s)]+)\)")
SVG_TAG = "{http://www.w3.org/2000/svg}svg"


def main():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    errors = []

    for image, label, target in INLINE_LINK.findall(readme):
        if image and not label.strip():
            errors.append(f"Imagen sin descripción: {target}")

        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            continue

        path = (ROOT / unquote(url.path)).resolve()
        if not path.is_relative_to(ROOT) or not path.exists():
            errors.append(f"Ruta local inválida: {target}")
            continue

        if image and path.suffix.lower() == ".svg":
            try:
                if ElementTree.parse(path).getroot().tag != SVG_TAG:
                    errors.append(f"El archivo no es un SVG: {target}")
            except (ElementTree.ParseError, OSError) as exc:
                errors.append(f"SVG inválido ({target}): {exc}")

    if errors:
        raise SystemExit("\n".join(errors))

    print("Referencias locales del perfil verificadas.")


if __name__ == "__main__":
    main()
