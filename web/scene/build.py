"""Rebuild the 3D hive of the web page from its sources.

    python web/scene/build.py                 everything, about six minutes on two cores
    python web/scene/build.py code            only the JavaScript, a second
    python web/scene/build.py textures model compress hands pictures code stills icons      any steps, in this order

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


def hands() -> None:
    """The gloved hand, made from a bare one that comes with the kit of the WebXR profiles (model/hand/), and packed like the rest."""
    python("model/hands.py")
    npx("gltf-transform", "meshopt", str(OUT / "hands_raw.glb"), str(SITE / "hands.glb"), "--level", "high",
        "--quantize-position", "14", "--quantize-normal", "8", "--quantize-texcoord", "12", "--quantize-color", "8", "--quantize-weight", "8")


def code() -> None:
    """One file for the page, and beside it the licences of the two libraries inside."""
    npx("esbuild", "src/index.js", "--bundle", "--format=esm", "--minify", "--target=es2021", "--legal-comments=eof", f"--outfile={SITE / 'hive3d.js'}", "--log-level=warning",
        "--banner:js=/*! Nghe To, MIT. Inside: three.js (c) three.js authors, MIT; meshoptimizer decoder (c) Arseny Kapoulkine, MIT. Full texts: LICENSE-3d.txt */")
    parts = [("three.js", HERE / "node_modules" / "three" / "LICENSE"), ("meshoptimizer (decoder)", HERE / "node_modules" / "meshoptimizer" / "LICENSE.md"),
             ("the hand in hands.glb: WebXR input profiles", HERE / "model" / "hand" / "LICENSE.txt")]
    text = "\n\n".join(f"{name}\n{'=' * len(name)}\n\n{path.read_text(encoding='utf-8').strip()}" for name, path in parts)
    (SITE / "LICENSE-3d.txt").write_text(f"hive3d.js holds parts of two libraries, and hands.glb is made from the hand of a third. Their licences:\n\n{text}\n", encoding="utf-8", newline="\n")


STEPS = {
    "textures": lambda: python("model/textures.py"),
    "model": lambda: python("model/export.py"),
    "compress": compress,
    "hands": hands,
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
