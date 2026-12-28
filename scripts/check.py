"""Check the distributed files. Add --full after a build for shaping and UI tests."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import re
import subprocess
import sys

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "sources"
sys.path.insert(0, str(SOURCE))
import compression  # Registers the system Brotli fallback when needed.


def check_files():
    copyright_line = (ROOT / "OFL.txt").read_text().splitlines()[0]
    assert (ROOT / "fonts/web/OFL.txt").read_bytes() == (ROOT / "OFL.txt").read_bytes()
    files = sorted((ROOT / "fonts").rglob("Quarela*.*"))
    assert len(files) == 44
    for path in files:
        with TTFont(path) as font:
            name = font["name"].getDebugName
            assert name(0) == copyright_line and name(9) == "JoaEinsson", path
            assert name(6) == path.stem and name(16).startswith("Quarela "), path
            assert "SIL Open Font License, Version 1.1" in name(13)
            assert name(14) == "https://openfontlicense.org"
            assert len(font.getBestCmap()) == 352 and len(font.getGlyphOrder()) == 652
            assert ("fvar" in font) == ("Variable" in path.stem)
            if "CFF " in font:
                assert font["CFF "].cff.fontNames == [path.stem]
            assert font["OS/2"].fsType == 0, path
            assert {"ss01","ss02","ss03","smcp","c2sc","tnum","onum","frac","liga"} <= {
                record.FeatureTag for record in font["GSUB"].table.FeatureList.FeatureRecord}
    for css in (ROOT / "fonts/web").rglob("*.css"):
        refs = re.findall(r'url\("([^"]+)"\)', css.read_text())
        assert {css.parent / url for url in refs} == set(css.parent.glob("*.woff2"))
    for doc in (ROOT / "README.md", ROOT / "examples/article.html", ROOT / "BUILD.md"):
        for ref in re.findall(r'(?:\]\(|href=")([^)"]+)', doc.read_text()):
            if not ref.startswith("https://"):
                assert (doc.parent / ref).exists(), (doc, ref)
    print("Checked 44 font files, licenses, stylesheets and documentation links.")


def test(script):
    subprocess.run([sys.executable, script], check=True, cwd=SOURCE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run the checks without Python's -O flag.")
    check_files()
    if args.full:
        for path in (ROOT / "fonts").rglob("Quarela*.*"):
            tmp = "variable" if "Variable" in path.stem else "release"
            assert path.read_bytes() == (SOURCE / tmp / path.name).read_bytes()
        assert (ROOT / "docs/index.html").read_bytes() == (SOURCE / "release/index.html").read_bytes()
        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(test, ["checks.py", "testvf.py", "verify.py", "kerncheck.py"]))
        print("Shaping, variation, kerning and tester checks passed.")
