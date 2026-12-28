"""Make the downloadable font bundle from checked-in files."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import json

from check import check_files

ROOT = Path(__file__).resolve().parents[1]


def package():
    check_files()
    version = json.loads((ROOT / "fonts/web/package.json").read_text())["version"]
    name = f"Quarela-{version}"
    target = ROOT / "dist"
    target.mkdir(exist_ok=True)
    paths = ["INSTALL.txt", "OFL.txt", "AUTHORS.txt", "docs/characters.txt",
             "docs/index.html", "examples/article.html", "fonts/web/OFL.txt"]
    paths.extend(str(p.relative_to(ROOT)) for p in sorted((ROOT / "fonts").rglob("*"))
                 if p.suffix in {".ttf", ".otf", ".woff2", ".css"})
    bundle = target / (name + ".zip")
    with ZipFile(bundle, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in paths:
            archive.write(ROOT / path, name + "/" + path)
    print(bundle)


if __name__ == "__main__":
    package()
