"""Check visible artwork text separately from multilingual briefs and notes."""

import unicodedata

TEXT_TAG = "{http://schemas.openxmlformats.org/drawingml/2006/main}t"


def unsupported(text):
    """Reject foreign scripts and CJK forms. English wording still needs review."""
    for ch in text:
        n = ord(ch)
        if n < 128:
            continue
        kind = unicodedata.name(ch, "")
        if (
            0x2E80 <= n <= 0x30FF
            or 0xFE10 <= n <= 0xFE1F
            or 0xFE30 <= n <= 0xFE4F
            or 0xFF01 <= n <= 0xFFEF
            or ch == "\ufffd"
            or (
                ch.isalpha()
                and not kind.startswith(
                    (
                        "LATIN ",
                        "GREEK ",
                        "MODIFIER LETTER ",
                        "MATHEMATICAL ",
                        "MICRO SIGN",
                        "OHM SIGN",
                        "ANGSTROM SIGN",
                        "DOUBLE-STRUCK ",
                        "SCRIPT ",
                        "PLANCK CONSTANT",
                        "KELVIN SIGN",
                    )
                )
            )
        ):
            return True
    return False


def flagged_text(root):
    return [elt.text for elt in root.iter(TEXT_TAG) if elt.text and unsupported(elt.text)]


def require_english(text):
    if unsupported(text):
        raise ValueError(
            f"English labels only. Translate this figure text before export: {text!r}"
        )


def check_slide(root):
    for txt in flagged_text(root):
        require_english(txt)
