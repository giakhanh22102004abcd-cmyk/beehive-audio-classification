"""The icons of the installed page, from the still picture of the closed hive (stills.py icon)."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "static" / "icons"
BOX = (180, 215, 880, 900)  # the hive in the 1024 px still
N = 1024


def app_icon(still: Image.Image, fill: float) -> Image.Image:
    """The hive on a warm dark ground, ``fill`` of the square wide, its lamp made bright enough for a small screen."""
    ground = Image.new("RGBA", (N, N), "#1b1916")
    light = Image.new("L", (N, N), 0)
    ImageDraw.Draw(light).ellipse((140, 120, 884, 860), fill=150)
    ground.paste(Image.new("RGBA", (N, N), "#6b5338"), (0, 0), light.filter(ImageFilter.GaussianBlur(120)))

    solid = still.copy()
    solid.putalpha(still.getchannel("A").point(lambda v: 0 if v < 100 else v))  # without the pool of light on the floor
    width = int(N * fill)
    hive = solid.crop(BOX).resize((width, int(width * (BOX[3] - BOX[1]) / (BOX[2] - BOX[0]))), Image.LANCZOS)
    x0, y0 = (N - hive.size[0]) // 2 + 5, (N - hive.size[1]) // 2 + 10
    ground.alpha_composite(hive, (x0, y0))

    rgb, scale = still.convert("RGB").load(), width / (BOX[2] - BOX[0])
    spots = ((rgb[x, y][1] - rgb[x, y][0], x, y) for x in range(BOX[0], BOX[2], 3) for y in range(BOX[1], BOX[3], 3) if still.getpixel((x, y))[3] > 200 and rgb[x, y][1] > 200)
    _, sx, sy = max(spots)  # the greenest bright point is the lamp
    x, y, r = int(x0 + (sx - BOX[0]) * scale), int(y0 + (sy - BOX[1]) * scale), int(30 * fill / 0.98)
    halo = Image.new("L", (N, N), 0)
    ImageDraw.Draw(halo).ellipse((x - 3 * r, y - 3 * r, x + 3 * r, y + 3 * r), fill=190)
    glow = Image.new("RGBA", (N, N), (47, 217, 139, 0))
    glow.putalpha(halo.filter(ImageFilter.GaussianBlur(r * 1.2)))
    ground.alpha_composite(glow)
    ImageDraw.Draw(ground).ellipse((x - r, y - r, x + r, y + r), fill="#7dffc4", outline="#eafff6", width=max(2, r // 6))
    return ground.convert("RGB")


def badge() -> Image.Image:
    """The small white sign a phone puts in its status bar."""
    b = Image.new("RGBA", (384, 384), (0, 0, 0, 0))
    d = ImageDraw.Draw(b)
    d.rounded_rectangle((52, 84, 332, 142), 14, fill="white")
    d.rectangle((78, 156, 306, 290), fill="white")
    d.rectangle((118, 246, 228, 270), fill=(0, 0, 0, 0))
    d.ellipse((236, 178, 284, 226), fill=(0, 0, 0, 0))
    d.rectangle((96, 290, 126, 326), fill="white")
    d.rectangle((258, 290, 288, 326), fill="white")
    return b.resize((96, 96), Image.LANCZOS)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    still = Image.open(HERE / "work" / "icon.webp").convert("RGBA")
    for name, size, fill in (("icon-512", 512, 0.98), ("icon-192", 192, 0.98), ("icon-mask-512", 512, 0.74)):
        icon = app_icon(still, fill).resize((size, size), Image.LANCZOS)
        if "mask" not in name:  # round corners; a maskable icon is cut by the phone itself
            corner = Image.new("L", (size * 4, size * 4), 0)
            ImageDraw.Draw(corner).rounded_rectangle((0, 0, size * 4 - 1, size * 4 - 1), radius=size * 4 * 0.22, fill=255)
            icon.putalpha(corner.resize((size, size), Image.LANCZOS))
        icon.save(OUT / f"{name}.png")
    badge().save(OUT / "badge-96.png")


if __name__ == "__main__":
    main()
