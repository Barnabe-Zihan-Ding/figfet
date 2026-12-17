"""Optional release utility. Requires PyMuPDF and the normal project dependencies."""

from pathlib import Path
import re
import sys
import fitz

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
from studio import CATEGORIES  # noqa: E402


def assemble():
    doc = fitz.open()
    toc = []
    for section, keys in CATEGORIES.items():
        catalog = (ROOT / "gallery" / (section + ".md")).read_text(encoding="utf-8")
        titles = re.findall(r"^##? (.+)$", catalog, re.MULTILINE)
        toc.append([1, titles[0], len(doc) + 1])
        if len(keys) != len(titles) - 1:
            raise ValueError("gallery and builder counts differ")
        for key, title in zip(keys, titles[1:]):
            with fitz.open(ROOT / "examples" / (key + ".pdf")) as source:
                if len(source) != 1 or source[0].get_images():
                    raise ValueError("expected one vector page for " + key)
                area = source[0].rect
                page = doc.new_page(width=504, height=504 * area.height / area.width)
                page.show_pdf_page(page.rect, source, 0)
                toc.append([2, title, len(doc)])
    doc.set_toc(toc, collapse=1)
    doc.set_metadata(
        {
            "title": "FigFET | IC paper figures at print size",
            "author": "FigFET contributors",
            "subject": "Original circuit illustrations and synthetic examples at 177.8 mm",
        }
    )
    doc.save(ROOT / "gallery/IC-Paper-Figures.pdf", garbage=4, deflate=True)
    doc.close()


if __name__ == "__main__":
    assemble()
