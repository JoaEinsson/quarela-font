"""Build fixed and variable fonts, web stylesheets and the offline specimen."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import shutil
import subprocess
import sys
import unicodedata

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sources"
ENV = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONHASHSEED="0")
ENV.setdefault("SOURCE_DATE_EPOCH", "1798416000")
STYLES = ("display displayregular lightitalic displayitalic regular medium "
          "semibold bold italic mediumitalic semibolditalic bolditalic").split()


def run(args):
    print("Building", *args, flush=True)
    subprocess.run([sys.executable, *args], cwd=SOURCE, env=ENV, check=True)


def publish(folder, pattern, destination, expected):
    files = sorted((SOURCE / folder).glob(pattern))
    if len(files) != expected:
        raise ValueError(f"Expected {expected} files for {folder}/{pattern}, got {len(files)}")
    out = ROOT / destination
    out.mkdir(parents=True, exist_ok=True)
    for path in files:
        shutil.copyfile(path, out / path.name)


def web():
    run(["web.py"])
    (ROOT / "fonts/web").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "OFL.txt", ROOT / "fonts/web/OFL.txt")
    publish("release", "Quarela*.ttf", "fonts/ttf", 12)
    publish("release", "Quarela*.otf", "fonts/otf", 12)
    publish("release", "Quarela*.woff2", "fonts/web/static", 12)
    publish("release", "quarela.css", "fonts/web/static", 1)
    publish("variable", "Quarela*.ttf", "fonts/variable", 4)
    publish("variable", "Quarela*.woff2", "fonts/web/variable", 4)
    publish("variable", "quarela-variable.css", "fonts/web/variable", 1)
    publish("release", "index.html", "docs", 1)
    with TTFont(ROOT / "fonts/ttf/QuarelaText-Regular.ttf") as font:
        cmap = font.getBestCmap()
        rows = ["Quarela 2.0 | Unicode coverage", "", "Code    Character    Unicode name"]
        for code in sorted(cmap):
            char = chr(code)
            mark = "◌" + char if unicodedata.combining(char) else char
            rows.append(f"U+{code:04X}  {mark}            {unicodedata.name(char)}")
        (ROOT / "docs/characters.txt").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run, [("desenho.py", s) for s in STYLES]))
        list(pool.map(run, [("variable.py", family, style)
                            for family in ("Display", "Text")
                            for style in ("roman", "italic")]))
    web()
