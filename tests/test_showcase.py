"""Device lead regressions and electrical checks for the showcase figures."""

from collections import defaultdict
import cmath
from io import BytesIO
import itertools
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
import adc_system  # noqa: E402
import imager  # noqa: E402
import interleaved  # noqa: E402
import link  # noqa: E402
import pll  # noqa: E402
import quadrature as iq  # noqa: E402
import register  # noqa: E402
import symbols as s  # noqa: E402
from gate_leads import check_gates  # noqa: E402
from inspect_pptx import inspect, issues  # noqa: E402


class GateLeadTests(unittest.TestCase):
    def test_mirrored_gate_requires_a_wire(self):
        for pm, side, horizontal, reverse in itertools.product(
            (False, True), (-1, 1), (False, True), (False, True)
        ):
            with self.subTest(pm=pm, side=side, horizontal=horizontal, reverse=reverse):
                deck, root = s.canvas(100, 100)
                device = s.group(s.group(root, "Stage"), "MOS")
                gate = s.fet(device, 50, 50, pm, side, horizontal, reverse=reverse)["G"]
                slide = deck.slides[0]._element
                # A named port directly on the intrinsic 1.5 pt stub is insufficient.
                ring = s.circle(device, *gate)
                s.label(device, gate[0] + 9, gate[1] + 9, "EN")
                self.assertEqual(len(check_gates(slide)), 1)
                # Real wiring may sit in a sibling group and run toward the gate.
                port = (50, 50 + side * 27) if horizontal else (50 + side * 27, 50)
                ring.left += s.unit(port[0] - gate[0])
                ring.top += s.unit(port[1] - gate[1])
                s.line(s.group(root, "External net"), port, gate)
                self.assertEqual(check_gates(slide), [])

    def test_guide_and_short_stub_do_not_count(self):
        deck, root = s.canvas(100, 100)
        g = s.group(root, "Incomplete gate connection")
        gate = s.fet(g, 50, 50)["G"]
        s.label(g, 23, 42, "EN")
        s.dashed(g, gate, (12, 50))
        s.line(g, gate, (30, 50))  # 5 pt, below the 6 pt minimum
        s.line(g, gate, (48, 50))  # points back into the device
        s.line(g, gate, (35, 75))  # does not extend the gate outwards
        data = BytesIO()
        deck.save(data)
        report = inspect(data)
        self.assertEqual(issues(report), [])
        (error,) = issues(report, native=True)
        self.assertIn("missing MOS gate wire", error)


class ShowcaseModelTests(unittest.TestCase):
    def test_pixel_reset_minus_signal(self):
        # 1000 electrons on 8 fF give a 20.03 mV drop before follower gain.
        self.assertAlmostEqual(1e3 * imager.cds(1000 * 1.602176634e-19, 8e-15, 0.8), 16.02176634)
        self.assertEqual(imager.cds(0, 1e-15), 0)
        for case in [(-1, 1, 1), (1, 0, 1), (1, 1, 0)]:
            with self.subTest(case=case), self.assertRaises(ValueError):
                imager.cds(*case)

    def test_pam4_gray_bit_error_rate_and_eye_width(self):
        # At mid-UI without jitter the three threshold distances are 1, 3 and 5 half-steps.
        def tail(mv):
            return 0.5 * math.erfc(mv / (math.sqrt(2) * link.VNOISE))

        exact = (3 * tail(100) + 2 * tail(300) - tail(500)) / 4
        self.assertAlmostEqual(link.ber(0, jitter=0) / exact, 1)
        self.assertAlmostEqual(link.ber(1, jitter=0), 0.5)
        self.assertAlmostEqual(link.ber(0.35, 20), link.ber(-0.35, -20))
        width = link.width(1e-6)
        self.assertAlmostEqual(width * link.UI, 10.37, places=2)
        # The width is two-sided. Its positive crossing lies between adjacent 1 mUI samples.
        self.assertLessEqual(link.ber(math.floor(500 * width) / 1000), 1e-6)
        self.assertGreaterEqual(link.ber(math.ceil(500 * width) / 1000), 1e-6)
        self.assertLess(link.width(1e-9), width)

    def test_sar_code_boundaries_and_charge_redistribution(self):
        for code in range(64):
            for vin in (-1024 + code * 32, -1024 + code * 32 + 31.5):
                steps = adc_system.conversion(vin)
                self.assertEqual([b for b, *_ in steps], list(range(5, -1, -1)))
                self.assertEqual(sum(d << b for b, _, _, d in steps), code)
                for _, p, n, d in steps:
                    self.assertEqual(p + n, 1024)
                    self.assertEqual(d, int(p >= n))
        # The displayed 364 mV trial switches matched pairs from 16C down to 1C.
        self.assertEqual(
            [p - n for _, p, n, _ in adc_system.conversion()], [364, -148, 108, -20, 44, 12]
        )
        for vin in (-1025, 1024):
            with self.assertRaises(ValueError):
                adc_system.conversion(vin)

    def test_iq_image_polarity_and_noisy_fft(self):
        a, b = iq.coefficients()
        for theta in (0, math.pi / 2, -math.pi / 3):
            z = a * cmath.exp(1j * theta) + b * cmath.exp(-1j * theta)
            self.assertAlmostEqual(z.real, math.cos(theta))
            self.assertAlmostEqual(z.imag, iq.GAIN * math.sin(theta - iq.PHASE))
        rejection = iq.rejection(iq.GAIN_DB, iq.PHASE_DEG)
        self.assertAlmostEqual(rejection, 20 * math.log10(abs(a / b)))
        self.assertEqual(iq.rejection(0, 0), math.inf)
        spectrum = dict(iq.spectrum())
        self.assertEqual(max(spectrum, key=spectrum.get), iq.IF)
        self.assertAlmostEqual(spectrum[-iq.IF], -rejection, delta=0.1)

    def test_rising_edge_register(self):
        (clock, data, master, output), samples = register.waveforms()
        self.assertEqual([t for t, _ in samples], clock[::2])
        self.assertEqual([bit for _, bit in samples], [1, 0, 0, 1])
        self.assertGreater(min(abs(t - u) for t in data for u in clock), register.LATCH_DELAY)
        # A complete data pulse during the second high interval is invisible to the master.
        self.assertEqual(sum(clock[2] < t < clock[3] for t in data), 2)
        self.assertFalse(any(clock[2] < t < clock[3] for t in master))
        for t, bit in samples:
            self.assertEqual(sum(edge < t for edge in data) % 2, bit)
            self.assertEqual(sum(edge < t for edge in master) % 2, bit)
        self.assertEqual(output, [clock[i] + register.CLOCK_TO_Q for i in (0, 2, 6)])


def _traces(deck):
    """Read native freeform vertices in print points from unscaled groups."""
    traces = defaultdict(list)
    for shape in deck.slides[0]._element.xpath(".//p:sp[p:spPr/a:custGeom]"):
        name = shape.xpath("./p:nvSpPr/p:cNvPr")[0].get("name")
        origin = shape.xpath("./p:spPr/a:xfrm/a:off")[0]
        traces[name].append(
            [
                tuple((int(origin.get(k)) + int(pt.get(k))) / s.unit(1) for k in "xy")
                for pt in shape.xpath(".//a:path/a:*/a:pt")
            ]
        )
    return traces


class DrawnWaveformTests(unittest.TestCase):
    def test_interleaved_buck_slopes_and_cancellation(self):
        traces = _traces(interleaved.interleaved())
        currents = []
        for branch in ("1", "2"):
            (current,) = traces["Inductor current " + branch]
            (voltage,) = traces["Switch voltage " + branch]
            currents.append(current)
            self.assertEqual((len(current), len(voltage)), (7, 12))
            durations = [b[0] - a[0] for a, b in zip(current, current[1:])]
            self.assertGreater(min(durations), 0)
            self.assertEqual(len(set(durations)), 1)
            high = min(y for _, y in voltage)  # Drawing coordinates increase downward.
            self.assertEqual(voltage[0][1] == high, branch == "1")
            for j, ((x0, y0), (x1, y1)) in enumerate(zip(current, current[1:])):
                (start, level), (end, last) = voltage[2 * j : 2 * j + 2]
                self.assertEqual((start, end, level), (x0, x1, last))
                self.assertNotEqual(y0, y1)
                self.assertEqual(y1 < y0, level == high)
        self.assertEqual([x for x, _ in currents[0]], [x for x, _ in currents[1]])
        self.assertEqual(len({a[1] + b[1] for a, b in zip(*currents)}), 1)

    def test_pll_reset_overlap_and_signed_charge(self):
        traces = _traces(pll.pll())
        for i, sign in enumerate((1, 0, -1)):
            ref, fb, up, dn = (traces[key][i] for key in ("Reference", "Feedback", "UP", "DN"))
            start, stop = ref[1][0], fb[1][0]
            self.assertEqual(stop - start, sign * pll.SKEW)
            self.assertEqual((up[1][0], dn[1][0]), (start, stop))
            reset = max(start, stop) + pll.RESET
            self.assertEqual((up[3][0], dn[3][0]), (reset, reset))
            voltage = traces["Filter response"][i]
            delta = voltage[0][1] - voltage[-1][1]
            if sign:
                pulse = traces["Net current"][0 if sign > 0 else 1]
                self.assertEqual([pulse[k][0] for k in (1, 3)], sorted((start, stop)))
                self.assertGreater(sign * (pulse[0][1] - pulse[2][1]), 0)
                self.assertGreater(sign * delta, 0)
            else:
                self.assertEqual(len({y for _, y in voltage}), 1)
        # At long times only the charge on the two parallel capacitances remains.
        t = pll.SKEW + 40 * pll.TAU
        self.assertAlmostEqual(pll._step(t) - pll._step(t - pll.SKEW), pll.SKEW)
        # At turn-on only the shunt capacitance takes current. The initial
        # slope relative to the long-term slope is (Cp + Cz) / Cp.
        dt = 1e-7 * pll.TAU
        self.assertAlmostEqual(pll._step(dt) / dt, 1 + pll.CAP_RATIO, places=5)


if __name__ == "__main__":
    unittest.main()
