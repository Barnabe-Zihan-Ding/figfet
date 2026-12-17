"""Check the models behind the figure labels without reading exported artwork."""

import math
import statistics
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "ic-paper-figures" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import amplifier  # noqa: E402
import comparator  # noqa: E402
import performance  # noqa: E402
import results  # noqa: E402
import settling  # noqa: E402
import variation  # noqa: E402
from check_wiring import audit  # noqa: E402
from mdac import mdac_transfer  # noqa: E402


class ConverterTests(unittest.TestCase):
    def test_code_edges_and_static_extrema(self):
        edges = performance.transitions()
        self.assertEqual((len(edges), edges[0], edges[-1]), (1025, 0, 1024))
        dnl = [b - a - 1 for a, b in zip(edges, edges[1:])]
        inl = [x - i for i, x in enumerate(edges)]
        self.assertGreater(min(dnl), -1)
        for series, bounds in [(dnl, (-0.35, 0.29)), (inl, (-0.75, 0.75))]:
            self.assertEqual((round(min(series), 2), round(max(series), 2)), bounds)

    def test_spectral_labels_and_folded_third_harmonic(self):
        for tone in performance.SWEEP:
            with self.subTest(tone=tone):
                db, sndr, sfdr, spur = performance.spectrum(tone)
                self.assertEqual(len(db), performance.N // 2)
                self.assertEqual(db[tone - 1], 0)
                residual = db[: tone - 1] + db[tone:]
                power = math.fsum(10 ** (d / 10) for d in residual)
                self.assertAlmostEqual(sndr, -10 * math.log10(power))
                self.assertAlmostEqual(sfdr, -max(residual))
                folded = abs(math.remainder(3 * tone, performance.N))
                self.assertEqual(spur, folded)
                self.assertAlmostEqual(db[spur - 1], -sfdr)
                if tone == performance.TONE:
                    self.assertEqual((round(sndr, 2), round(sfdr, 2)), (57.99, 64.73))

    def test_reject_invalid_carriers(self):
        for tone in (-1, 0, 2, performance.N // 2, performance.N // 2 + 1):
            with self.subTest(tone=tone), self.assertRaises(ValueError):
                performance.spectrum(tone)

    def test_mdac_decisions_and_residue(self):
        # With a 2 V reference the two comparators trip at ±0.5 V.
        for vin, expected in [
            (-2, (0, 0, -1, -2)),
            (-0.5, (0, 1, 0, -1)),
            (0.5, (1, 1, 1, -1)),
            (2, (1, 1, 1, 2)),
        ]:
            self.assertEqual(mdac_transfer(vin, 2), expected)
        for i in range(-256, 257):
            vin = i / 256
            _, _, digit, residue = mdac_transfer(vin)
            self.assertLessEqual(abs(residue), 1)
            self.assertEqual((residue + digit) / 2, vin)
        for vin, ref in [(0, 0), (0, -1), (1.01, 1), (-1.01, 1), (math.nan, 1)]:
            with self.assertRaises(ValueError):
                mdac_transfer(vin, ref)


class ReferenceTests(unittest.TestCase):
    def test_temperature_coefficients(self):
        for corner, nominal, span in [
            ("TT", 1200, 1.944),
            ("SS", 1203.65, 1.458),
            ("FF", 1196.9, 2.09525),
        ]:
            with self.subTest(corner=corner):
                self.assertAlmostEqual(variation.reference(corner, 25), nominal)
                excursion, tc = variation.drift(corner)
                self.assertAlmostEqual(excursion, span)
                self.assertAlmostEqual(tc, 1e6 * span / (165 * nominal))

    def test_histogram_counts_and_labels(self):
        samples = variation.mismatch()
        self.assertEqual(samples, variation.mismatch())
        self.assertEqual(len(samples), 1000)
        self.assertEqual(round(statistics.mean(samples), 2), 1200.01)
        self.assertEqual(round(statistics.stdev(samples), 2), 1.47)
        bins = variation.counts(samples)
        self.assertEqual(len(bins), 30)
        # At 0.4 mV/bin, five bins lie beyond each ±4 mV limit.
        self.assertEqual((sum(bins[:5]), sum(bins[5:25]), sum(bins[25:])), (3, 992, 5))
        for bad in (variation.LOW - 0.01, variation.HIGH, math.nan):
            with self.assertRaises(ValueError):
                variation.counts([1200, bad])


class PowerTests(unittest.TestCase):
    def test_ldo_peak_and_last_band_entry(self):
        for rising, start, end, edge, dv, recovery in [
            (True, 5, 105, 0.16, 38.8, 1.33),
            (False, 105, 5, 0.12, 43.4, 1.98),
        ]:
            with self.subTest(rising=rising):
                for t, load in [(-1, start), (edge / 2, 55), (edge, end)]:
                    self.assertEqual(settling.load_current(t, rising), load)
                old, target = (1200, 1196) if rising else (1196, 1200)
                self.assertEqual(settling.output_voltage(0, rising), old)
                self.assertAlmostEqual(settling.output_voltage(20, rising), target)
                peak, magnitude, entry, duration = settling.load_metrics(rising)
                self.assertEqual((round(magnitude, 1), round(duration, 2)), (dv, recovery))
                vpeak = settling.output_voltage(peak, rising)
                self.assertAlmostEqual(vpeak - old, -magnitude if rising else magnitude)
                self.assertAlmostEqual(duration, entry - edge)
                self.assertAlmostEqual(abs(settling.output_voltage(entry, rising) - target), 2)
                # Independently sample the waveform to reject an earlier crossing.
                trace = [settling.output_voltage(i / 1000, rising) for i in range(4001)]
                self.assertAlmostEqual(max(abs(v - old) for v in trace), magnitude, delta=0.001)
                last = max(i for i, v in enumerate(trace) if abs(v - target) > 2)
                self.assertAlmostEqual(last / 1000, entry, delta=0.001)

    def test_paired_gain_is_signed_percentage_points(self):
        # At 1 V and 100 mA, 25 and 100 mW losses give 80% and 50%.
        rows = [
            (name, load, 1, loss, 0, 0, 0, 0)
            for name, pair in [("Base", (25, 200)), ("Mid", (50, 100)), ("New", (100, 50))]
            for load, loss in zip((100, 200), pair)
        ]
        by = results.organize(rows, 100)
        gain, totals = results.compare(by, 100)
        self.assertEqual(gain, {100: -30, 200: 30})
        self.assertEqual(totals, [25, 50, 100])
        self.assertEqual(results.compare(by, 200)[1], [200, 100, 50])
        with self.assertRaises(ValueError):
            results.organize(rows[:-1] + [("New", 200, 1.1, 50, 0, 0, 0, 0)], 100)


class CircuitTests(unittest.TestCase):
    def assert_net(self, spec, net, *pins):
        self.assertEqual({p for p, n in spec["expected"].items() if n == net}, set(pins))

    def test_folded_outputs_and_common_mode_sensor(self):
        spec = amplifier.amplifier_spec()
        self.assertEqual(audit(spec), [])
        self.assert_net(spec, "om", "M5.D", "M7.D", "O1", "CL1.H")
        self.assert_net(spec, "op", "M6.D", "M8.D", "O2", "CL2.H")
        self.assert_net(spec, "sense", "RS1.B", "RS2.B", "CS1.B", "CS2.B", "VS")
        self.assert_net(spec, "fb", "M13.D", "M15.D", "VFB")
        spec["wires"].append([spec["pins"]["O1"], spec["pins"]["O2"]])
        self.assertIn("short", str(audit(spec)))

    def test_cross_coupled_latch_and_decision_polarity(self):
        spec = comparator.comparator_spec()
        self.assertEqual(audit(spec), [])
        self.assert_net(spec, "om", "M3.D", "M4.G", "M5.D", "M6.G", "M7.D", "O-")
        self.assert_net(spec, "op", "M3.G", "M4.D", "M5.G", "M6.D", "M8.D", "O+")
        self.assertEqual(comparator.nodes(0), (1, 1, 1, 1))
        self.assertEqual(comparator.nodes(1), (0.62, 0.76, 1, 1))
        x, y, minus, plus = comparator.nodes(2)
        self.assertLess(x, y)
        self.assertLess(minus, 0.1)
        self.assertGreater(plus, 0.9)
        # A dot at the bare gate crossing would tie the two outputs together.
        spec["dots"].append([130, 83])
        self.assertIn("short", str(audit(spec)))


if __name__ == "__main__":
    unittest.main()
