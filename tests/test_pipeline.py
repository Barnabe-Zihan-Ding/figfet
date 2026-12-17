"""Digital reconstruction and boundary ownership in the 10-bit pipeline."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/ic-paper-figures/scripts"))
from converters import pipeline_trace  # noqa: E402


class PipelineTests(unittest.TestCase):
    def test_all_codes(self):
        for k in range(1024):
            # Test both the exact low edge and the center of every bin.
            for v in ((k - 512) / 512, (k - 511.5) / 512):
                rows, flash, result = pipeline_trace(v)
                self.assertEqual(result, k)
                self.assertEqual(len(rows), 8)
                self.assertIn(flash, range(4))
                for i, (x, d, r, u, term) in enumerate(rows, 1):
                    self.assertEqual(d, -1 if x < -0.25 else 0 if x < 0.25 else 1)
                    self.assertEqual(r, 2 * x - d)
                    self.assertEqual(u, d + 1)
                    self.assertEqual(term, u * 2 ** (9 - i))
        self.assertEqual(pipeline_trace(1)[2], 1023)
        for v in [1.01, -1.01]:
            with self.assertRaises(ValueError):
                pipeline_trace(v)

    def test_highlighted_sample(self):
        rows, flash, code = pipeline_trace(0.41)
        self.assertEqual(
            [round(r[2], 2) for r in rows], [-0.18, -0.36, 0.28, -0.44, 0.12, 0.24, 0.48, -0.04]
        )
        self.assertEqual([r[-1] for r in rows], [512, 128, 0, 64, 0, 8, 4, 4])
        self.assertEqual((flash, code), (1, 721))
