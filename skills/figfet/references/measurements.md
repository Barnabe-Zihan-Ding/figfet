# Quantitative figures from author data

Use `scripts/publish.py` with Python 3.9+ and python-pptx 1.0.2. The first command inventories a UTF-8 CSV or TSV, computes a content hash and proposes questions for common header pairs. A missing match means map the columns explicitly. Recommendations are exploratory. An unlabelled voltage alone cannot establish the operating stage, observation window or device polarity.

```sh
python "$FIGFET/scripts/publish.py" nominal.csv
python "$FIGFET/scripts/publish.py" nominal.json run-a --width single --render
python "$FIGFET/scripts/publish.py" nominal.json loads --compare loaded.json --factor load_f --keys "2 pF" "8 pF" --width transactions --render
```

The following measurement definition uses SI inputs and a CSV path relative to its JSON file. Include the hash from the first command under `sha256` to reject changed bytes. Keep all operating conditions, including those that do not vary. For example, `expected_sign` is an optional +1 or −1 low-frequency polarity check against phase, valid only if the sweep begins in the passband. Check the excitation and reference independently.

```json
{
  "csv": "nominal.csv", "analysis": "ac", "source": "schematic simulation",
  "x": "frequency_hz", "y": "gain_db", "phase_deg": "phase_deg",
  "units": {"frequency_hz":"Hz", "gain_db":"dB", "phase_deg":"deg"},
  "conditions": {"load_f":2e-12, "supply_v":3.3, "temperature_c":27},
  "expected_sign": 1
}
```

Use a new output directory. The result includes `figure.pptx`, `metrics.csv`, `caption.txt` and `figure.json`. The manifest records raw hashes, definitions, displayed ranges, summary labels and withheld inferences. Preserve the original source files. The caption is an English draft. Add device names and operating conditions from the manifest before submission. `--render` adds PDF, PNG and a second proof via LibreOffice and Poppler. `--panel a` or `--panel b` isolates a view. Widths `single`, `double` and `transactions` correspond to 3.5, 7 and 7.16 inches at placement. The native editing page is twice the target size. Stack panels in one column and place them side by side in two columns.

## Choose a calculation

Inputs must be finite numeric samples on a strictly increasing axis. Split repeated sweeps and check for missing runs first. Plot a difference only with a documented reference. Each record has `csv`, `analysis`, `source`, `units`, `x` and `y`. A field pointing to another column also needs its unit. `xlabel` and `ylabel` take English quantities without units.

| Analysis | Additional fields and scope |
|---|---|
| `transient` | Time in s. Optional `trigger` names an aligned input column. Set `trigger_label`. For settling in V supply `start`, `stop`, `target` and absolute `tolerance`. The stop must be sampled. Time is measured from start to the first in-band sample after the final violation through stop. Null means unsettled. The detail expands the tail after the last six-tolerance excursion when possible. The first panel retains the complete record. A separate trigger view needs its own request. Compared error curves use elapsed time from the same start and a common tail window. Hollow circles mark the observed settling samples. The gray dashed limits distinguish the tolerance band from the red reference curve. Set `end_error` only if the final sample represents the held output. |
| `transient` with `event` | Choose `undershoot` relative to the initial value, `average` by trapezoidal integration, `period` between the first two rising crossings or `hysteresis` for one inverting input cycle. The last two require `threshold` in V. Hysteresis needs a voltage `trigger`. Inspect finite ramp effects. Keep event and settling requests separate. |
| `ac` | Frequency in Hz, gain in dB and optional unwrapped `phase_deg` column in deg. Interpolate the unique 0 dB crossing on log frequency. For multiple or absent crossings inspect the curves. Report phase at unity only where resolved. Phase margin needs a verified return ratio. |
| `spectrum` | Uniform time in s, signal in V. Set `sample_rate_hz`, coherent `tone_hz` and `noise` to enabled, disabled or unknown. One rectangular power-of-two record. One-sided power, DC excluded, Nyquist counted once, all other non-carrier bins counted for SNDR. Display relative to the carrier with a −300 dBc floor. No noise deduction or averaging. |
| `phase_noise` | Positive offset in Hz and continuous SSB density in dBc/Hz. For integrated jitter set `carrier_hz` and `spur_policy` to `continuous_only` after separating discrete spurs. Integrate twice the linear density on a linear Hz axis with trapezoids over the selected band (default full sweep), take the square root and divide by 2π times the carrier. |
| `sweep` | Provide `xlabel`, `ylabel` and units. Show observed excursion. A temperature coefficient requires a separate definition. |
| `statistics` | Unique numeric sample IDs, finite y. Exact empirical CDF with repeated values and sample standard deviation. Report nonconvergence separately. |
| `power` | Load in A, total output power in W and column `pin_w` in W. Both powers must share boundaries, sign, averaging interval and bias accounting. |

Export plots independently of the circuit and model. Each key and its matching sample stay together inside the axes. Review the proof after changing the input record. The generator searches clear positions and can expand the y range for dense traces. Check the readout, axes, and any direct labels at print size.

For matched overlays declare exactly one changing `--factor` in `conditions`. Use two short `--keys` in record order. The checker compares supplied metadata, not unrecorded bench settings. Verify that the keys describe the actual records, sign convention, stimulus and observation intervals. A material second difference warrants separate plots. A changed sweep or missing control cannot support a causal improvement claim.

For multiple alternatives, use the same full-resolution inputs. Compare a combined two-panel view, stacked column view or isolated detail with its companion. Keep filenames, panel selection, definitions, provenance and hashes together. Verify axes against actual sample coordinates, inspect proof sizes and check labels against the independent source.

## Which offset range contributes the most random jitter?

Use one continuous SSB record at one operating point. Confirm that the user has separated discrete lines before setting `continuous_only`. A complete measurement definition for an illustrative spectrum might read

```json
{
  "analysis": "phase_noise",
  "csv": "sweep.csv",
  "source": "synthetic oscillator",
  "x": "offset_hz",
  "y": "phase_noise_dbc_hz",
  "units": {"offset_hz": "Hz", "phase_noise_dbc_hz": "dBc/Hz"},
  "carrier_hz": 5000000000,
  "spur_policy": "continuous_only",
  "start": 100000,
  "stop": 10000000,
  "band_edges_hz": "decades"
}
```

Use the declared limits in Hz. For explicit regions, replace `"decades"` with a list such as `[100000, 300000, 1000000, 10000000]`. Its endpoints define the window and must agree with any supplied `start` and `stop`. The integrator interpolates linear power density against linear Hz at missing boundaries. It rejects extrapolation. Check convergence on a finer sweep where the density changes rapidly. [Analog Devices MT-008, Fig. 4](https://www.analog.com/media/en/training-seminars/tutorials/MT-008.pdf#page=3) illustrates integration by offset region.

Each region's contribution is its share of the integrated variance. Combine RMS values in quadrature. Do not sum them or infer a circuit mechanism from the largest region. For relative shares alone omit `carrier_hz`. The second panel then shows cumulative variance in percent. Equal largest contributions have no unique highlight. Keep all regions in `metrics.csv`, including those outside the highlighted interval. To change the band, carrier or treatment of spurs, build a fresh plot.
