# Six CMOS circuits for reproducible figure tests

These original netlists exercise differential polarity, feedback, interleaved signal edges, frequency response, hysteresis and periodic measurements. All six use the same simplified level 1 CMOS model parameters with body effect, output conductance and intrinsic and overlap capacitances. Every trace is from a transistor-level schematic simulation at 27 °C. The models are illustrative. They have no foundry calibration, extracted layout, mismatch, transient noise or measured silicon behind them.

## Replay

Run from the repository root with Python 3.9+ and ngspice on PATH. The reference run used Python 3.11 and ngspice 46. Only the standard library is needed for the circuit tests.

```sh
python research/circuits/run.py build/traces
python research/circuits/validate.py > build/convergence.csv
```

Choose a new or empty trace directory. The first command produces 24 CSV files and a [manifest](run.py) with one record per trace. The second command runs all 24 points twice, with the baseline and refined sampling grids. Compare its columns to [the reference run](convergence.csv). ngspice builds and platforms may differ slightly. Compare quantities and tolerances across machines. The recorded hashes identify the actual files consumed in a particular run.

The six fixed sources contain circuit definitions. Each has the **second** sweep value as its default. The runner checks its SHA-256 before making literal substitutions, adding the analysis and invoking `ngspice -n -b` in a temporary directory. It does not read user-supplied decks. The runner exports all points on a uniform time grid using ngspice `linearize` or a logarithmic AC grid. The reported measurements refer to these samples. The transient solver may use finer internal steps.

## Test matrix

Each row is one design with four operating conditions. This gives six topology clusters and 24 plots to test. The two-stage amplifier is also reused inside the track-and-hold, and the regulator shares an input-stage architecture with that amplifier. Keep this relationship when splitting data. These are development circuits for a software experiment.

| Circuit | MOS count | Variable in order of file suffix 1–4 | Primary metric at point 2 | Expected trend across these four runs |
|---|---:|---|---|---|
| [Differential track-and-hold](sha.cir) | 19 | 1, 3, 5, 8 pF on **each output** | 60 ns acquisition settling | Longer settling |
| [PMOS series regulator](ldo.cir) | 7 | 5, 10, 15, 20 mA high load | 7.681 mV dip | Larger dip |
| [Two-stage Miller OTA](ota.cir) | 8 | 1, 3, 5, 8 pF output load | 19.811 MHz unity crossing | Lower frequency |
| [Five-inverter ring](ring.cir) | 10 | 50, 100, 150, 200 fF per stage | 3.174 ns period | Longer period |
| [Inverting Schmitt trigger](schmitt.cir) | 6 | 10, 20, 50, 100 fF output load | 552.64 mV dynamic hysteresis | Wider dynamic hysteresis |
| [Full-wave RF rectifier](rectifier.cir) | 4 | 2, 5, 10, 20 kΩ load | 1.0961 V mean | Higher mean |

### Measurement definitions

- **Track-and-hold.** Differential signals are positive minus negative. Two complementary transmission gates feed 4 pF sampling capacitors and separate unity-gain buffers with common bias. The input goes from −300 to +300 mV at 20 ns. Measure from the start of the 1 ns edge to the first sample after the last excursion outside +300 ± 1 mV through the 395 ns observation point. The switches open at 400 ns. A second input step at 450 ns tests isolation. Report the signed errors at 395 ns and at 600 ns separately. For example, the point 2 acquisition error is about −2.41 µV but the final hold error is +1.26 mV. The acquisition limit does not describe the entire hold phase.
- **Regulator.** A 0.75 V reference, 60 kΩ upper resistor and 100 kΩ lower resistor set the ideal output to 1.2 V. The differential pair drives the PMOS gate. With a 1 µF output capacitor and 1 Ω ESR, step from 1 mA at 5 µs through a 400 ns ramp and return after a 15 µs plateau. The dip is the initial output minus the minimum across the whole record. Load current is positive out of the regulator. Check the divider against 0.625 times the output.
- **OTA.** Apply equal and opposite 0.5 V AC phasors at 0.9 V common mode for 1 V differential excitation. M1 is the inverting input and M2 is noninverting. Sweep 10 Hz to 1 GHz at 40 points per decade. Report the first downward 0 dB crossing by linear interpolation of gain in dB versus log frequency. Phase is unwrapped in degrees. The first gain sample is at 10 Hz. This open-loop transfer function alone does not establish closed-loop phase margin.
- **Ring.** Initialize alternating node voltages to seed oscillation. Export 10–30 ns and interpolate the first two rising 0.9 V crossings of stage 1 to find a period. Cross-check against the final complete period. This is a deterministic oscillation test with no phase-noise estimate.
- **Schmitt trigger.** Ramp the input between the rails in 200 ns in each direction. Interpolate input voltage at the falling and rising 0.9 V output crossings, then subtract the lower threshold from the upper. The finite ramp and output delay contribute to this dynamic width.
- **Rectifier.** A floating 10 MHz, 1.5 V peak sinusoidal source drives the cross-coupled bridge through 50 Ω. The reported input is the differential voltage **after** this resistance. Average the 500 pF reservoir voltage by trapezoidal integration over 4.6–5.0 µs, four complete source cycles. The DC result says nothing by itself about power efficiency.

## Controls and numerical checks

1. Every record carries its CSV hash, normalized source hash, exact simulation deck hash, condition values, units, polarity-specific column names and ngspice version. `min`, `max` and `p2p` describe the declared response on the complete export interval.
2. The runner computes quantities independently of FigFET's plotting code. It also checks the results against ngspice `meas` on the same samples. The default relative tolerance of 2 × 10⁻⁵ accounts for the console precision. For the OTA, a second log-frequency probe must agree to 2 × 10⁻⁶. The ordinary ngspice frequency interpolation works on linear Hz and is checked separately to 10⁻³. Use the full-precision Python metrics for plotting comparisons.
3. The refinement test halves both the maximum transient integration step and the export interval, or doubles the AC density. Compare [all paired results](convergence.csv) and check the direction of successive changes on both grids. The SHA delay must agree within 1 ns. The relative limits for regulator dip, OTA crossing, ring period, dynamic hysteresis and rectifier mean are 2%, 0.2%, 0.5%, 1% and 0.2%, respectively. These engineering tolerances apply only to these circuits. Sampling refinement checks numerical sensitivity without validating device-model accuracy.
4. A failed solver, missing or non-finite samples, irregular record size, missing crossings, incorrect divider ratio, or disagreement beyond the checks terminates the corresponding run. Keep the error log. Never drop a failed case from the denominator.

The [study protocol](../protocol.md) covers separate tests of figure selection, export and revision.
