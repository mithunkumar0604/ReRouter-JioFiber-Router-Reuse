#!/usr/bin/env python3
"""Generate an original, non-personal JPEG test pattern for ReRouter USB-01.

Requires Pillow. No network, no external source image, no personal data.
Run from this directory: python make_test_pattern.py
"""
from pathlib import Path
from hashlib import sha256

from PIL import Image, ImageDraw, ImageFont


def font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def centered(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], text: str, face, fill="white") -> None:
    x0, y0, x1, y1 = box
    l, t, r, b = draw.textbbox((0, 0), text, font=face)
    draw.text((x0 + (x1 - x0 - (r - l)) / 2 - l, y0 + (y1 - y0 - (b - t)) / 2 - t), text, font=face, fill=fill)


def main() -> None:
    w, h = 1024, 768
    im = Image.new("RGB", (w, h), "#111111")
    d = ImageDraw.Draw(im)
    # Four large, unmistakable colour fields with white gutters.
    d.rectangle((0, 0, w // 2 - 8, h // 2 - 8), fill="#e53935")      # red
    d.rectangle((w // 2 + 8, 0, w, h // 2 - 8), fill="#00a86b")   # green
    d.rectangle((0, h // 2 + 8, w // 2 - 8, h), fill="#1e88e5")   # blue
    d.rectangle((w // 2 + 8, h // 2 + 8, w, h), fill="#ffb300")   # amber
    d.rectangle((0, 0, w - 1, h - 1), outline="white", width=12)

    # High-contrast checker strips at the outside edges.
    for row, y0 in enumerate((24, h - 54)):
        for i in range(32):
            if (i + row) % 2 == 0:
                d.rectangle((i * 32, y0, i * 32 + 32, y0 + 30), fill="#ffffff")

    # Labels for each quadrant.
    face_quad = font(29)
    centered(d, (40, 80, w // 2 - 40, 170), "RED", face_quad)
    centered(d, (w // 2 + 40, 80, w - 40, 170), "GREEN", face_quad)
    centered(d, (40, h // 2 + 70, w // 2 - 40, h // 2 + 160), "BLUE", face_quad)
    centered(d, (w // 2 + 40, h // 2 + 70, w - 40, h // 2 + 160), "AMBER", face_quad, fill="#1a1a1a")

    # Central identifier band and bullseye.
    d.rectangle((122, 276, 902, 500), fill="#111111", outline="white", width=5)
    centered(d, (122, 286, 902, 378), "REROUTER USB-01", font(66))
    centered(d, (122, 376, 902, 445), "ORIGINAL TEST PATTERN", font(34))
    centered(d, (122, 437, 902, 495), "2026-12-26", font(30))
    cx, cy = w // 2, h // 2
    d.ellipse((cx - 86, cy - 86, cx + 86, cy + 86), outline="white", width=16)
    d.ellipse((cx - 31, cy - 31, cx + 31, cy + 31), fill="white")
    d.line((cx - 120, cy, cx + 120, cy), fill="white", width=8)
    d.line((cx, cy - 120, cx, cy + 120), fill="white", width=8)

    # Colour-bar strip below the identifier.
    bars = ["#ffffff", "#ffeb3b", "#00e5ff", "#00c853", "#e040fb", "#ff5252", "#2962ff"]
    x0, x1, y0, y1 = 152, 872, 548, 674
    step = (x1 - x0) / len(bars)
    for i, colour in enumerate(bars):
        d.rectangle((round(x0 + i * step), y0, round(x0 + (i + 1) * step), y1), fill=colour)
    d.rectangle((x0, y0, x1, y1), outline="white", width=4)

    # Large corner orientation markers.
    for bx, by, colour in ((64, 52, "#ffffff"), (w - 64, 52, "#ffffff"), (64, h - 52, "#ffffff"), (w - 64, h - 52, "#ffffff")):
        d.rectangle((bx - 11, by - 11, bx + 11, by + 11), fill=colour)
    d.rectangle((0, 0, w, 0), fill="white")

    out = Path(__file__).with_name("test-pattern.jpg")
    im.save(out, "JPEG", quality=94, subsampling=0, optimize=True)
    digest = sha256(out.read_bytes()).hexdigest()
    print(f"created {out.name}: {w}x{h}, {out.stat().st_size} bytes, sha256 {digest}")
    print("quadrant samples:", im.getpixel((100, 200)), im.getpixel((900, 200)), im.getpixel((100, 600)), im.getpixel((900, 600)))
    print("has EXIF:", bool(im.getexif()))


if __name__ == "__main__":
    main()
