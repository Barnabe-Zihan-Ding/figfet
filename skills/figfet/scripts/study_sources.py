"""Bounded changes to two pinned ngspice examples. Never run user-supplied decks."""

import hashlib
import math
from pathlib import Path
import re
import subprocess
import tempfile


STUDIES = {
    "mixer": (
        "f67298499a6f0f72e8d6932ec791b0ef426b0c206c3177dc95eccd5eb3d33bff",
        re.compile(r"(?<=0\.25 )([0-9]+)Meg\)"),
        "100Meg)",
        2,
    ),
    "bandgap": (
        "9c6585d6d9eaff21401e10abca15e191dc5aa7819dc329e288f41e4c74bebbec",
        re.compile(r"(?<=R2 ref e3 )([0-9]+(?:\.[0-9]+)?)k"),
        "53.1k",
        1,
    ),
}


def check_value(key, value):
    if key == "mixer":
        if value not in (80, 90, 100):
            raise ValueError("Choose a coherent LO of 80, 90 or 100 MHz at RF = 110 MHz")
    elif key == "bandgap":
        if not (50 <= value <= 56 and float(value * 10).is_integer()):
            raise ValueError("Choose R2 in 0.1 kΩ increments from 50 to 56 kΩ")
    else:
        raise ValueError("Unknown study")


def parameter(key, text):
    """Accept only the reviewed circuit, with its one allowed parameter changed."""
    digest, pattern, token, count = STUDIES[key]
    values = pattern.findall(text)
    if len(values) != count or len(set(values)) != 1:
        raise ValueError(f"Missing or inconsistent {key} parameter")
    if hashlib.sha256(pattern.sub(token, text).encode()).hexdigest() != digest:
        raise ValueError(f"The {key} deck has changes outside the supported parameter")
    value = float(values[0])
    check_value(key, value)
    return int(value) if key == "mixer" else value


def configured(key, value=None):
    """Return the complete source and its resolved parameter in MHz or kΩ."""
    text = Path(__file__).with_name(key + ".cir").read_text(encoding="ascii")
    original = parameter(key, text)
    if value is None:
        return text, original
    check_value(key, float(value))
    _, pattern, _, _ = STUDIES[key]
    text = pattern.sub(f"{value:g}" + ("Meg)" if key == "mixer" else "k"), text)
    return text, parameter(key, text)


def run(key, text):
    """Validate the exact text written to the private batch directory."""
    if text is None:
        text, _ = configured(key)
    parameter(key, text)
    with tempfile.TemporaryDirectory() as tmp:
        deck = Path(tmp) / (key + ".cir")
        deck.write_text(text, encoding="ascii")
        result = subprocess.run(
            ["ngspice", "-n", "-b", deck.name],
            cwd=tmp,
            capture_output=True,
            text=True,
            timeout=60,
        )
        path = deck.with_suffix(".dat")
        if result.returncode or not path.is_file():
            raise RuntimeError(result.stdout + result.stderr)
        rows = [tuple(map(float, row.split())) for row in path.read_text().splitlines()[1:]]
    if not rows or any(not math.isfinite(v) for row in rows for v in row):
        raise ValueError("Missing or non-finite ngspice output")
    return rows
