"""Build the collection covers and home page plates from the original vector proofs."""

from pathlib import Path
import sys
import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
from studio import CATEGORIES  # noqa: E402

MEDIA = ROOT / "docs/media"
EX = ROOT / "examples"
OPTIONS = ROOT / "gallery/options/adc"
NAVY = (0.06, 0.13, 0.26)
BLUE = (0.10, 0.25, 0.91)
RULE = (0.77, 0.82, 0.91)
WARM = (0.94, 0.40, 0.05)

# Keep the complete local signal chain or complete axes. Rectangles use print points.
FOCUS = {
    "ns_sar": ("Noise-shaping SAR", (0, 17, 300, 155)),
    "vco": ("Cross-coupled LC oscillator", (0, 17, 255, 185)),
    "multiphase": ("Interleaved hybrid converter", (0, 16, 339, 207)),
    "link": ("112 Gb/s PAM4 eye", (0, 14, 318, 203)),
    "imager": ("4T pixel and column sampling", (204, 0, 504, 148)),
    "sram": ("6T SRAM read and write", (0, 255, 504, 410)),
}


def place(page, target, src, area=None):
    with fitz.open(src) as doc:
        crop = None if area is None else fitz.Rect(*(v * 2 for v in area))
        page.show_pdf_page(fitz.Rect(*target), doc, 0, clip=crop, keep_proportion=True)


def text(p, x, y, label, size=17, color=NAVY):
    p.insert_text((x, y), label, fontname="hebo", fontsize=size, color=color)


def save(page, name, scale=2):
    page.get_pixmap(matrix=fitz.Matrix(scale, scale)).save(MEDIA / (name + ".png"))


def covers():
    (MEDIA / "collections").mkdir(parents=True, exist_ok=True)
    for idx, (section, keys) in enumerate(CATEGORIES.items(), 1):
        key = keys[0]
        title, clip = FOCUS[key]
        with fitz.open() as doc:
            p = doc.new_page(width=504, height=328)
            text(p, 17, 29, f"{idx:02d}", 17, BLUE)
            p.draw_line((46, 15), (46, 30), color=RULE, width=1)
            text(p, 58, 29, title, 18)
            p.draw_polyline(
                [(439, 28), (450, 28), (450, 16), (473, 16), (473, 28), (485, 28)],
                color=BLUE,
                width=2.3,
            )
            p.draw_circle((450, 16), 3.2, fill=WARM, color=None)
            p.draw_line((16, 41), (488, 41), color=RULE, width=0.9)
            if key == "sram":
                place(p, (8, 50, 263, 318), EX / "sram.pdf", (0, 0, 264, 240))
                place(p, (267, 50, 496, 318), EX / "sram.pdf", (267, 0, 504, 240))
            else:
                place(p, (10, 49, 494, 319), EX / (key + ".pdf"), clip)
            save(p, "collections/" + section)


def selected():
    with fitz.open() as doc:
        p = doc.new_page(width=900, height=370)
        for left, right, subject, title in [
            (10, 235, "IMAGING", "Stacked CMOS sensor"),
            (255, 561, "RF FRONT END", "Low-IF image rejection"),
            (583, 890, "WIRELINE", "112 Gb/s PAM4"),
        ]:
            p.draw_line((left, 15), (right, 15), color=RULE, width=1)
            p.draw_line((left, 15), (left + 27, 15), color=BLUE, width=3)
            text(p, left, 35, subject, 10, BLUE)
            text(p, left, 56, title, 17)
        place(p, (10, 67, 234, 359), EX / "imager.pdf", (0, 0, 204, 263))
        place(p, (251, 67, 565, 202), EX / "quadrature.pdf", (0, 18, 317, 154))
        place(p, (249, 209, 567, 361), EX / "quadrature.pdf", (0, 174, 317, 323))
        place(p, (580, 64, 895, 232), EX / "link.pdf", FOCUS["link"][1])
        place(p, (580, 236, 895, 361), EX / "link.pdf", (0, 220, 318, 345))
        save(p, "selected", 2.5)


def layouts():
    with fitz.open() as doc:
        p = doc.new_page(width=900, height=595)
        for i, (letter, title) in enumerate(
            zip("ABC", ("Balanced", "Spectrum first", "Linearity first"))
        ):
            left = 10 + 299 * i
            ink = BLUE if i == 1 else NAVY
            p.draw_rect(
                (left, 10, left + 282, 193),
                color=BLUE if i == 1 else RULE,
                width=2 if i == 1 else 1,
            )
            text(p, left + 10, 31, letter, 14, ink)
            text(p, left + 34, 31, title, 14, ink)
            place(p, (left + 6, 39, left + 276, 188), OPTIONS / f"performance_{letter}.pdf")
        p.draw_polyline([(559, 23), (564, 28), (573, 18)], color=BLUE, width=2.5)
        p.draw_line((450, 193), (450, 217), color=BLUE, width=2)
        p.draw_polyline([(444, 211), (450, 218), (456, 211)], color=BLUE, width=2)
        place(p, (125, 226, 775, 585), OPTIONS / "performance_B.pdf")
        save(p, "layouts", 2.5)


if __name__ == "__main__":
    covers()
    selected()
    layouts()
