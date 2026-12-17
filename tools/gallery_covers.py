"""Render the six collection plates from the full vector proofs using PyMuPDF."""

from pathlib import Path
import sys

import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
from studio import CATEGORIES  # noqa: E402

TITLES = {
    "adc_system": "Differential SAR",
    "pll": "Charge-pump PLL",
    "interleaved": "Two-phase buck",
    "link": "112 Gb/s PAM4",
    "imager": "Stacked CMOS imager",
    "register": "Transmission-gate register",
}
NAVY = (0.06, 0.13, 0.26)
COBALT = (0.10, 0.25, 0.91)
ORANGE = (1.00, 0.49, 0.05)


def render():
    folder = ROOT / "docs/media/collections"
    folder.mkdir(parents=True, exist_ok=True)
    for index, (section, keys) in enumerate(CATEGORIES.items(), start=1):
        key = keys[0]
        with fitz.open(ROOT / "examples" / f"{key}.pdf") as src, fitz.open() as doc:
            page = doc.new_page(width=504, height=402)
            page.insert_text((17, 29), f"{index:02d}", fontname="hebo", fontsize=17, color=COBALT)
            page.draw_line((46, 15), (46, 30), color=(0.73, 0.78, 0.85), width=1)
            page.insert_text((58, 29), TITLES[key], fontname="hebo", fontsize=18, color=NAVY)
            # A low-high-low clock glyph closes the masthead on each plate.
            page.draw_polyline(
                [(439, 28), (450, 28), (450, 16), (473, 16), (473, 28), (485, 28)],
                color=COBALT,
                width=2.3,
            )
            page.draw_circle((450, 16), 3.2, fill=ORANGE, color=None)
            page.draw_line((16, 41), (488, 41), color=(0.79, 0.84, 0.94), width=0.9)
            page.show_pdf_page(fitz.Rect(12, 51, 492, 390), src, 0, keep_proportion=True)
            page.get_pixmap(matrix=fitz.Matrix(2, 2)).save(folder / (section + ".png"))


if __name__ == "__main__":
    render()
