# Set up FigFET

[Home](../README.md) · [简体中文](zh-CN/setup.md) · [Workflow](workflow.md)

## Use with an agent

Install [FigFET](../skills/figfet/SKILL.md) as `figfet` and invoke it with `$figfet`.

With Node.js and the [Skills CLI](https://github.com/vercel-labs/skills) available, run the installer in the intended project and select a host.

```sh
npx skills add Barnabe-Zihan-Ding/figfet --skill figfet
```

For manual installation, expand the [release ZIP](https://github.com/Barnabe-Zihan-Ding/figfet/releases/latest/download/figfet-skill.zip) and place its single `figfet` directory in your skills location. For example, the Codex user location is `$CODEX_HOME/skills` or `~/.codex/skills`. Preserve any local edits before updating. Start a new session after installing. If working from a clone, you can use `skills/figfet` directly.

The agent needs Python 3.9+ with `python-pptx==1.0.2`. Select a virtual environment and tell the agent which Python executable to use. The presentation builder runs locally. It does not require a running PowerPoint instance or API credentials.

## Upgrading from v1

FigFET 2 uses a new skill identifier. Back up any edits and install `figfet` in the same scope as the old version. Update saved prompts to `$figfet` and local script paths to `skills/figfet/scripts/`. Start a fresh session and try a figure. Once it works, move the old skill outside the discovery directory or remove it with the installer you used. Keep only one active copy. Use the [v1.2.0 release](https://github.com/Barnabe-Zihan-Ding/figfet/releases/tag/v1.2.0) to reproduce a project pinned to the old paths.

## Reproduce a figure

From a terminal with Git and Python installed, run these commands. On Windows, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` for the two environment steps.

```sh
git clone https://github.com/Barnabe-Zihan-Ding/figfet.git
cd figfet
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python skills/figfet/scripts/studio.py build --only comparator
python skills/figfet/scripts/check_wiring.py build/comparator.json
python skills/figfet/scripts/verify_drawing.py build/comparator.pptx --example comparator
python skills/figfet/scripts/inspect_pptx.py build/comparator.pptx --native --clean --width-mm 177.8
```

Open `build/comparator.pptx` to edit the transistors and timing traces. Use a new output directory for each revision. Keep manual edits separate from files you plan to regenerate.

Rendering uses bundled samples. Install ngspice only to [replay the three circuit studies](../skills/figfet/references/routing.md). After manual changes, inspect the [rendered differences](../skills/figfet/references/proofs.md) and the native wiring separately.

## Rendering

Exporting PDF and PNG uses LibreOffice Impress and Poppler. On macOS with Homebrew, install them with the following commands.

```sh
brew install --cask libreoffice
brew install poppler
```

On Ubuntu, install the command-line tools and a compatible fallback font.

```sh
sudo apt-get update
sudo apt-get install python3-venv make libreoffice-impress poppler-utils fonts-liberation
```

On other systems, put `soffice`, `pdftocairo`, `pdftotext`, `pdffonts` and `pdfimages` on PATH. Then run the export from your clone.

```sh
python skills/figfet/scripts/render.py --check --proof-px 880 build/comparator.pptx
```

The expected outputs are `comparator.pdf`, `comparator.png` and `comparator.proof.png`. The examples use Arial Bold at twice the final size. Include the wide PDF at 177.8 mm in your manuscript. Reflow dense figures for narrower columns. Check the actual print size with the proof book.

## Common questions

| Symptom | What to check |
|---|---|
| The client cannot find FigFET | Verify the path ends in `figfet/SKILL.md` and reopen the session. Invoke it with `$figfet`. |
| The module `pptx` cannot be imported | Run `python -m pip show python-pptx` with the same interpreter used by the agent. |
| A subscript looks smaller in the PDF | Check the substituted font, then review the [subscript rendering notes](../skills/figfet/references/templates.md). Only a temporary export copy is adjusted. |
| A label is rejected | Write visible labels in English. Keep the user's terminology and retain Greek variables, symbols and units. |
| I have a different circuit | Give the agent a schematic or terminal list, operating states and the question the figure should answer. The examples provide reusable primitives. |
| I need measured results | Bring source values, units and test conditions. The gallery uses illustrative data. |

Only render decks you trust. Inspect any third-party slide files before processing them with a local office suite.

## Standalone panels

Select one or more views by letter. `--columns both` produces native pages at the two print widths. See [individual panels and custom revisions](../skills/figfet/references/panels.md).

```sh
python skills/figfet/scripts/studio.py --only vco --panel list
python skills/figfet/scripts/studio.py build/tank --only vco --panel a --columns both --render
```
