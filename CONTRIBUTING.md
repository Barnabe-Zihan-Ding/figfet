# Contributing

[简体中文](docs/zh-CN/contributing.md)

Use original circuits and analytically reproducible or clearly labeled synthetic data. For a bug report, include the smallest public pin map or CSV that demonstrates the issue, the rendering engine and font substitution details, the target width, and a crop showing the problem. Keep private manuscripts, device models, netlists, credentials and unpublished measurements out of issues and commits.

## Change a symbol or add a figure

1. Work in `skills/ic-paper-figures/scripts`. Keep anchors in print points. When changing a MOS device, verify the returned D/G/S pins and both gate orientations. Treat a new color as a semantic decision shared by every panel using that quantity.
2. Register new examples in `studio.py`, the Makefile and the model notes. Give each group a functional name. Add tests for electrical invariants and for a deliberately incorrect case. Gate-level or analog simulation claims require separate evidence.
3. Run `make render`. Review every changed image at actual width and enlarged. Copy only reviewed outputs and the corresponding synthetic CSV or wiring JSON from `build` into `examples`. Check waveform units and sample positions, contact marks, branch polarity, one-elbow routes, text baselines and line weights.
4. Run `make test`. The rebuild test compares slide XML, not archive timestamps. Rendered pixels can differ with font availability or LibreOffice versions. Check the actual export before merging. Update both READMEs and indicate which files need to be regenerated.
5. Distribute only files you have permission to publish. Check PPTX notes and metadata, local paths, PDF properties and the provenance of any new fixture. Keep the installed skill usable without repository-only files.

Include the before/after figure, target width, model assumptions and verification commands in the pull request.

## Gallery releases

Register each key once in `CATEGORIES`. Include its model in the guide and its preview, PDF, deck and generator in the corresponding `gallery/*.md` page. Keep `EXAMPLES` in that order. For a release, regenerate the optional bookmarked gallery with `python tools/proof_book.py` from an environment containing PyMuPDF in addition to the normal build dependencies. The proof book places each page at 177.8 mm. Update the matching entry under `docs/zh-CN/gallery` and run `python tools/gallery_covers.py` to rebuild the collection plates. The standalone skill and regular CI checks do not require PyMuPDF.


## Rebuild the walkthrough and package

The homepage animation traces the drawing workflow. Its Symbols icon uses the native triangles, control leads and inversion bubble of `symbols.tg`. Its dark workflow colors are separate from the paper palette. Run the optional animation renderer from the root with the normal dependencies already installed. Use Avenir Next and Menlo if available or DejaVu Sans and DejaVu Sans Mono.

```sh
python -m pip install resvg-py==0.5.0 "Pillow>=10"
python tools/demo.py --still 1.25 --width 1440 --output docs/media/workflow.png
python tools/demo.py
python tools/package_skill.py
```

The ZIP contains only the skill, its two icon files and the MIT license. Compare the packaged contents with the expected manifest and test an extracted copy in a clean environment. To prepare a release, run `make test` and `make render` and check both README languages, the active topic links and the animation at the GitHub content width.
