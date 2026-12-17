# Refresh the Gilbert mixer or bandgap reference

Use this path when a reader wants to change a parameter of either included teaching circuit and regenerate its plots and annotations. Start in a fresh output directory with ngspice on PATH. The installed decks, stored data and approved figures stay unchanged.

```sh
S=skills/figfet/scripts
python "$S/study_refresh.py" mixer build/lo90 --lo-mhz 90
python "$S/study_refresh.py" bandgap build/r51 --r2-kohm 51
python "$S/render.py" --check --proof-px 880 build/lo90/mixer.pptx
python "$S/render.py" --check --proof-px 880 build/r51/bandgap.pptx
python "$S/print_audit.py" build/r51/bandgap.pptx --width-mm 177.8 --pdf build/r51/bandgap.pdf
```

Each run saves the executed circuit, raw analysis record, display samples, grouped PPTX, pin map and `study.json`. The latter contains the conditions, metrics, suggested English caption, simulator version and SHA-256 hashes of the input, samples and native files. The run checks the saved conductor geometry against the study pin map. Inspect the resulting plots and labels at publication size. Keep any edited revision separate.

| Study | Allowed change | Recomputed views |
|---|---|---|
| Gilbert mixer | LO of 80, 90 or 100 MHz with fixed 110 MHz RF | Two LO periods of current steering, differential voltage, difference-frequency component, positive-frequency spectrum and four product annotations |
| Bandgap | R2 from 50.0 to 56.0 kΩ in 0.1 kΩ steps | Resistor label, PTAT drop, reference sweep, vertical range and peak-to-peak excursion |

The simulator accepts only the two hash-checked templates with the stated changes. It never executes a supplied netlist. An unsupported change, stale display sample set or inconsistent source pair stops the build. The original `studio.py` command still draws from stored samples without ngspice. For a different topology use the netlist workflow and simulation data from a trusted source.

## Reading the data

- **Mixer.** The saved voltage is the differential output `op - on`. Gain uses the peak at RF minus LO relative to the incident differential RF peak. The 100 ns rectangular record starts at 100 ns. It contains 4,000 samples at 40 GHz with a final point kept only for drawing. There is no averaging or transient noise. Panel (b) resamples two LO cycles at 100 display intervals per cycle. The Fourier calculation uses the full record. Panel (d) retains products down to −40 dB in a view extending to 440, 550 or 650 MHz for 80, 90 or 100 MHz LO, respectively. Use the common frequency range when comparing operating points. The example assumes coherent tones and a Level 1 device model.
- **Bandgap.** The infinite-gain model and finite-gain ngspice result each use 166 temperatures from −40 to 125 °C. Open circles mark nine simulated temperatures. The plotted numerical excursion refers to the analytic curve. Obtain the simulated peak-to-peak value from all 166 DC points in `raw.csv`. Do not infer startup, stability or loaded performance from the unloaded DC calculation.

## Reproduce the two adaptation checks

With ngspice 46, lowering LO from 100 to 90 MHz moves the difference frequency from 10 to 20 MHz. The latter component measures about 63.273 mV peak. Reducing R2 from 53.1 to 51 kΩ changes the simulated excursion from 1.9040 to 11.0464 mV. The independent analytic value at 51 kΩ is 11.0453 mV. The example uses idealized models and does not establish silicon performance.

Run `python -m unittest discover -s tests -p test_adapt.py -v` in the repository. The replay tests recompute the mixer peak from time stamps and the bandgap excursion from all reference samples. They check the labels on the saved slide and reject deck-only changes with the old display samples. These two development cases should stay separate from held-out evaluation tasks.
