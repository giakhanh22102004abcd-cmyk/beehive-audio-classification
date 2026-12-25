"""The textures and the baked soft shadows, at the size and weight the web page loads."""

from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TEX, OUT, SITE = HERE / "work" / "tex", HERE / "work" / "out", HERE.parent / "static" / "hive"


def save(source: str, name: str, size: tuple[int, int], quality: int, mode: str = "RGB") -> None:
    Image.open(TEX / f"{source}.png").convert(mode).resize(size, Image.LANCZOS).save(SITE / f"{name}.webp", quality=quality, method=6)


def main() -> None:
    SITE.mkdir(parents=True, exist_ok=True)
    # new pine is paler and less orange than the first drawing of it
    wood = np.asarray(Image.open(TEX / "wood_color.png").convert("RGB")).astype(np.float32) / 255
    grey = wood @ np.array([0.30, 0.59, 0.11], np.float32)
    wood = (grey[..., None] + (wood - grey[..., None]) * 0.80) * np.array([1.045, 1.05, 1.045], np.float32) + 0.018
    Image.fromarray((wood.clip(0, 1) * 255).astype(np.uint8)).resize((2048, 1024), Image.LANCZOS).save(SITE / "wood.webp", quality=80, method=6)
    save("wood_normal", "wood_n", (1024, 512), 82)
    save("end_color", "end", (256, 256), 80)
    save("brood_color", "comb", (1024, 478), 80)
    save("brood_normal", "comb_n", (1024, 478), 78)
    save("wing", "wing", (512, 256), 80, "RGBA")

    # the baked shadows: smooth the speckle of the path tracer, keep the edges (only close values are averaged)
    a = np.asarray(Image.open(OUT / "light_raw.png")).astype(np.float32)
    total, weight = np.zeros_like(a), np.zeros_like(a)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            s = np.roll(a, (dy, dx), (0, 1))
            k = np.exp(-(((s - a) / 22) ** 2) - (dx * dx + dy * dy) / 5)
            total += k * s
            weight += k
    Image.fromarray((total / weight).clip(0, 255).astype(np.uint8)).save(SITE / "light.webp", quality=84, method=6)


if __name__ == "__main__":
    main()
