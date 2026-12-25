"""Rebuild the 3D hive of the web page from its sources.

    python web/scene/build.py                 everything, about four minutes on two cores
    python web/scene/build.py code            only the JavaScript, a second
    python web/scene/build.py textures model compress pictures code stills icons      any steps, in this order

Needs: pip install -r web/scene/requirements.txt, npm install in web/scene, and playwright install chromium for the stills.
Then run python web/build_page.py, which writes the new version of these files into the page.
"""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE, OUT = HERE.parent / "static" / "hive", HERE / "work" / "out"


def python(script: str, *args: str) -> None:
    subprocess.run([sys.executable, str(HERE / script), *args], check=True)


def npx(*args: str) -> None:
    subprocess.run(["npx", "--no-install", *args], check=True, cwd=HERE)


def compress() -> None:
    """Meshopt packing; the materials are kept apart by name, which the usual one-step optimiser would merge."""
    for name in ("hive", "bees"):
        npx("gltf-transform", "meshopt", str(OUT / f"{name}_raw.glb"), str(SITE / f"{name}.glb"), "--level", "high",
            "--quantize-position", "14", "--quantize-normal", "8", "--quantize-texcoord", "12", "--quantize-color", "8")
    (SITE / "hive.json").write_bytes((OUT / "hive.json").read_bytes())


def code() -> None:
    npx("esbuild", "src/index.js", "--bundle", "--format=esm", "--minify", "--target=es2021", "--legal-comments=eof", f"--outfile={SITE / 'hive3d.js'}", "--log-level=warning")


STEPS = {
    "textures": lambda: python("model/textures.py"),
    "model": lambda: python("model/export.py"),
    "compress": compress,
    "pictures": lambda: python("pictures.py"),
    "code": code,
    "stills": lambda: python("stills.py"),
    "icons": lambda: python("icons.py"),
}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(STEPS)
    unknown = [w for w in wanted if w not in STEPS]
    if unknown:
        sys.exit(f"no such step: {', '.join(unknown)}; steps are {', '.join(STEPS)}")
    SITE.mkdir(parents=True, exist_ok=True)
    for step in STEPS:
        if step in wanted:
            print(f"== {step}", flush=True)
            STEPS[step]()
