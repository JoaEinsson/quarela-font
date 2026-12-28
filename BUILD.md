# Working on Quarela

The compiled fonts are checked in. You only need the tools below to change the design or run the tests.

## Build

Use Python 3.12 with the GEOS C library on the shared library path. The full tests also use HarfBuzz, Node.js and a Pillow build with FreeType, WOFF2 and RAQM support. The README illustrations use RAQM to select the actual stylistic sets.

On Debian or Ubuntu, the system packages include `libgeos-dev`, `libharfbuzz-dev`, `python3-venv` and `nodejs`. Use a Python 3.12 environment and a recent Node.js installation. From the repository root, run

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/build.py
python scripts/specimens.py
python scripts/check.py --full
```

The build writes intermediate masters to `sources/release`, `sources/variable` and `sources/work`. You can delete all three after testing. The distributable files go to [fonts](fonts) and [docs](docs).

Run `python scripts/check.py` without a build to check the committed binaries, naming, license metadata, embedding permissions, CSS references and documentation links. The full suite also exercises the OpenType features in HarfBuzz, compares the variable fonts with their fixed masters, checks kerning against the pair data, and runs the tester controls in a mock DOM under Node.

## Source map

- [master.py](sources/master.py) defines the letter skeletons and the optical cuts. [desenho.py](sources/desenho.py) assembles the outlines, metrics, names and tables.
- [cursive.py](sources/cursive.py) handles italic forms. [weights.py](sources/weights.py) handles weight changes.
- [editorial.py](sources/editorial.py) and [assinatura.py](sources/assinatura.py) draw the extra glyphs and define their OpenType rules.
- [pares.tsv](sources/pares.tsv), `.ajustes` and `.spacing` files hold pair and spacing adjustments.
- [variable.py](sources/variable.py) prepares compatible outlines and builds the weight axis. It uses an internal fontTools interpolation routine, so check the instance comparisons before updating fontTools.
- [tester.html](sources/tester.html), [estilos.css](sources/estilos.css) and [web.py](sources/web.py) generate the offline tester and stylesheets. Edit these files instead of the generated HTML.

## Local packages

```sh
python scripts/package.py
npm pack ./fonts/web --ignore-scripts --pack-destination ./dist
```

The ZIP in `dist` is for readers who want to install the fonts. The npm tarball contains the web fonts, both stylesheets, a short README and the license. From a project that bundles CSS, install the local tarball with `npm install /path/to/quarela-font-2.0.0.tgz`. See [the package README](fonts/web/README.md) for the imports.

To preview the tester on a static server, serve the `docs` directory. Its [index.html](docs/index.html) embeds all 16 WOFF2 files. The [article](examples/article.html) uses relative links and needs the full directory layout.
