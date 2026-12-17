# Choosing evidence when the brief is open

Treat the following as questions to try on the author's inputs. They do not imply 36 built-in calculators. Start with one primary comparison, then add a second view only if it resolves a distinct ambiguity. Report the next useful measurement if an inference would overreach. Offer a compact result, a mechanism and a range study when the evidence supports all three. Keep data selection constant across layout variants.

| Circuit and question | Main panel | Conditional companion | Evidence and limit |
|---|---|---|---|
| SHA · settled at readout? | Clock and held output | Final approach to a signed band | Target, tolerance, time origin and observation point. Re-entry matters. |
| SHA · does EQ help? | Aligned EQ-off/on residuals | First-stage recovery | Same initial conditions and clock edges. Internal cause needs a node probe. |
| SHA · input bandwidth? | THD and SFDR vs input frequency | Spectra at marked tones | Equal amplitude and consistent sample instant. A single tone gives one result. |
| ADC · noise or spurs? | Output spectrum | Largest spur and integrated noise | Record length, gain, noise flag, sampling rate and harmonic policy. |
| ADC · missing codes? | DNL and INL vs code | Occupancy | Known excitation distribution and endpoint or best-fit convention. |
| ADC · usable range? | SNDR vs amplitude | SFDR vs input frequency | Sweep amplitude and frequency independently. |
| OTA · limiting load? | Return ratio and phase | Phase margin vs load | State injection point and handle every crossing. |
| OTA · slew or linear settling? | Large-signal step | Slope and settling tail | Show edge rate, target, step size and load. |
| OTA · noise bandwidth? | Input-referred density | Integrated RMS noise | Input reference, window and density convention. |
| LDO · dip or recovery? | Output and load step | Local excursion | Match capacitor, ESR, baseline, edge rate and band. |
| LDO · weakest rejection? | PSRR vs frequency | Worst point by load | Specify sign and injection amplitude. |
| LDO · dropout? | Output vs input | Dropout vs load | Mark the criterion and temperature. |
| Buck · where does adaptation help? | Efficiency vs load | Switching frequency on the same abscissa | Same operating points and bias boundary. |
| Multi-output · where is power lost? | Efficiency by load split | Loss stack | Simultaneous rail powers. State source of each loss estimate. |
| Multiphase · ripple cancellation? | Individual and summed currents | Ripple vs duty ratio | Synchronized sign and phase references. |
| PLL · which offsets dominate? | SSB phase noise | Cumulative jitter and [variance by band](measurements.md#which-offset-range-contributes-the-most-random-jitter) | Confirm offsets and spur handling. Absolute jitter requires the carrier. |
| PLL · reference spur? | Carrier and sidebands | Spur vs reference rate | Resolution bandwidth and frequency offset. |
| VCO · tuning gaps? | Frequency vs control voltage by code | Tuning sensitivity | Preserve overlapping and missing bands. |
| Mixer · flat conversion? | Gain vs RF frequency | Differential output spectrum | Define IF, ports, power vs voltage and folding. |
| RF · nonlinear onset? | Fundamental and IM3 vs drive | Compression | Known two-tone spacing and fitting region. |
| LNA · match/noise tradeoff? | Gain and input reflection | Noise figure | Same bias, impedance and frequency. |
| Reference · residual drift? | Reference vs temperature | Curvature | Full range, coefficient definition, simulation vs analytical. |
| Reference · trimming yield? | Individual sweeps | Before/after distribution | Pair by part ID, report losses and denominator. |
| Reference · startup? | Reference and supply ramp | Delay vs ramp rate | Define readiness and retain failed starts. |
| SerDes · timing aperture? | Eye | BER vs phase | State UI, bit count and extrapolation. |
| CDR · jitter tolerance? | Tolerance vs modulation frequency | Jitter transfer | Separate injection threshold and small-signal transfer. |
| Link · equalization? | Channel and equalized responses | Cursor amplitudes | Match channel, rate and tap convention. |
| SRAM · read disturb? | Read and hold butterflies | SNM distribution | Same supply and access state, independent square fit. |
| Digital · voltage floor? | Frequency–voltage shmoo | Failure map | Distinguish failures and untested cells. |
| Logic · limiting edge? | Propagation delay vs load | Threshold crossings | State direction, reference edge and thresholds. |
| AFE · CDS benefit? | Before/after density | In-band RMS | Same sampling rate, bandwidth and input reference. |
| Imager · read noise? | Photon transfer curve | Conversion gain | Repeated flat fields and dark subtraction. |
| Filter · dispersion? | Magnitude | Group delay | Unwrapped phase and differentiation rule. |
| PVT · worst condition? | Corner scan with limits | Limiting waveform | Preserve missing corners and the actual operating condition. |
| Monte Carlo · tail improvement? | Empirical CDF | Paired errors | Match seeds and disclose failed trials. |
| System · energy tradeoff? | Accuracy vs power | Matched breakdown | Comparable task, throughput, supply boundary and metric. |

If a current trace is missing, a voltage transient can still show an absolute excursion. If the load edge differs, label both operating conditions and withhold a matched improvement. An observed correlation alone does not establish the internal mechanism. For a conceptual figure only, draw an explicitly schematic trajectory without measured scales.
