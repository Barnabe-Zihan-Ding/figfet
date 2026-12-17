"""Build a reproducible, installable FigFET skill archive."""

import argparse
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/figfet"
REQUIRED = {
    "LICENSE",
    "SKILL.md",
    "agents/openai.yaml",
    "scripts/palette.json",
    "scripts/print_profile.json",
    "scripts/shifter_samples.json",
    "scripts/mixer_samples.json",
    "scripts/bandgap.csv",
    "scripts/shifter.cir",
    "scripts/mixer.cir",
    "scripts/bandgap.cir",
}
PATTERNS = (
    "references/*.md",
    "scripts/*.py",
    "assets/*.svg",
    "assets/*.png",
    "assets/*.json",
)


def collect_files():
    folders = (SKILL / d for d in ("agents", "references", "scripts", "assets"))
    for folder in (SKILL.parent, SKILL, *folders):
        if folder.is_symlink():
            raise ValueError(f"Symlinked directory: {folder.relative_to(ROOT)}")

    names = REQUIRED.copy()
    for pattern in PATTERNS:
        for path in SKILL.glob(pattern):
            if not path.name.startswith("."):
                names.add(path.relative_to(SKILL).as_posix())

    files = {}
    for name in sorted(names):
        path = SKILL / name
        if path.is_symlink() or not path.is_file() or "\\" in name:
            raise ValueError(f"Expected a regular file: {name}")
        files[name] = path.read_bytes()

    if files["LICENSE"] != (ROOT / "LICENSE").read_bytes():
        raise ValueError("The skill and repository licenses differ")
    guide = files["SKILL.md"].decode("utf-8")
    header = guide.split("---", 2)
    if len(header) != 3 or header[0] or f"name: {SKILL.name}" not in header[1].splitlines():
        raise ValueError("SKILL.md must declare the skill directory name")
    for link in re.findall(r"\]\(((?:references|scripts|assets)/[^)]+)\)", guide):
        if link.split("#")[0] not in files:
            raise ValueError(f"Missing skill resource: {link}")

    # The interface uses one scalar per line. Icons are optional.
    interface = files["agents/openai.yaml"].decode("utf-8")
    if "interface:" not in interface.splitlines():
        raise ValueError("Expected an interface in agents/openai.yaml")
    display = re.search(r'^ +display_name: *"([^"]+)" *$', interface, re.M)
    prompt = re.search(r'^ +default_prompt: *"([^"]+)" *$', interface, re.M)
    if not display or display[1] != "FigFET":
        raise ValueError("The skill must be displayed as FigFET")
    if not prompt or re.findall(r"[$]([a-z0-9-]+)", prompt[1]) != [SKILL.name]:
        raise ValueError(f"The default prompt must invoke ${SKILL.name}")
    for icon in re.findall(r"^[ \t]*icon_(?:small|large):([^\n]*)", interface, re.M):
        name = icon.split("#")[0].strip().strip("\"'").removeprefix("./")
        if not name.startswith("assets/") or name not in files:
            raise ValueError(f"Missing interface icon: {name}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        type=Path,
        nargs="?",
        default=ROOT / "build/figfet-skill.zip",
        help="Archive path (default: build/figfet-skill.zip)",
    )
    output = parser.parse_args().output
    if output.suffix.lower() != ".zip" or output.is_symlink():
        parser.error("Choose a .zip output path that is not a symlink")
    try:
        files = collect_files()
        output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(output, "w") as archive:
            for name, data in files.items():
                entry = ZipInfo(f"{SKILL.name}/{name}", (1980, 1, 1, 0, 0, 0))
                entry.create_system = 3  # Unix
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Built {output.name} ({len(files)} files)")


if __name__ == "__main__":
    main()
