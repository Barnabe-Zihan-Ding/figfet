"""The shared publication palette. Values passed to python-pptx omit the hash."""

from pathlib import Path
import json

DATA = json.loads(Path(__file__).with_name("palette.json").read_text(encoding="utf-8"))
VECTOR = {key: value[1:] for key, value in DATA["vector"].items()}


def role(name):
    return tuple(VECTOR[c] for c in DATA["roles"][name])


INK, BLUE = role("implementation")
WHITE = VECTOR["paper"]
GRID = VECTOR["guide"]
RED = VECTOR["contrast"]
ORANGE = VECTOR["second_path"]
GREY = VECTOR["secondary"]
STACK = tuple(c[1:] for c in DATA["raster_samples"]["loss_stack_bottom_up"])
