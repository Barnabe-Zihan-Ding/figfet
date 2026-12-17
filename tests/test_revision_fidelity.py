"""Test plot edits against the native legend and the integration definition."""

from pathlib import Path
import sys
import tempfile
import unittest

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/figfet/scripts"))
from colors import BLUE, RED  # noqa: E402
from evidence import analyze  # noqa: E402
from publish import build, record  # noqa: E402
from revise import apply, native, refresh, verify  # noqa: E402


class LegendEdits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.folder = Path(temp.name)
        cls.master = cls.folder / "baseline"
        cls.runs = [
            record(ROOT / "research/transfer" / f"{name}.json")
            for name in ("nominal", "loaded")
        ]
        build(cls.runs, cls.master, keys=["2 pF", "8 pF"], factor="load_f", only=1)

    def edit(self, change):
        path = self.folder / "edited.pptx"
        deck = Presentation(str(self.master / "figure.pptx"))
        change(native(deck)["panel.1"]["key.0"])
        deck.save(path)
        return path

    def test_matching_color_and_move_survive_refresh(self):
        def edit(q):
            q.left += 25400
            q.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(
                RED
            )

        out = self.folder / "revised"
        state = refresh(self.master, self.edit(edit), self.runs, out)
        self.assertEqual(
            state["revision"]["placements"],
            [dict(panel="panel.1", label="key.0", dx=25400, dy=0, color=RED)],
        )
        self.assertTrue(verify(out, self.runs))

    def test_key_cannot_take_the_other_series_color(self):
        def edit(q):
            q.text_frame.paragraphs[0].runs[0].font.color.rgb = RGBColor.from_string(
                BLUE
            )

        out = self.folder / "swapped"
        with self.assertRaisesRegex(ValueError, "legend text"):
            refresh(self.master, self.edit(edit), self.runs, out)
        self.assertFalse(out.exists())
        wrong = dict(panel="panel.1", label="key.1", dx=0, dy=0, color=RED)
        with self.assertRaisesRegex(ValueError, "legend text"):
            apply(self.edit(lambda q: None), [wrong], 88.9)

    def test_supported_edit_cannot_hide_unsupported_styling(self):
        def moved_with_fill(q):
            q.left += 25400
            q.fill.solid()
            q.fill.fore_color.rgb = RGBColor.from_string("FFFFFF")

        def recolored_and_aligned(q):
            p = q.text_frame.paragraphs[0]
            p.runs[0].font.color.rgb = RGBColor.from_string(RED)
            p.alignment = PP_ALIGN.RIGHT

        out = self.folder / "unsupported"
        for edit in (moved_with_fill, recolored_and_aligned):
            with self.subTest(edit=edit.__name__):
                with self.assertRaisesRegex(ValueError, "unsupported styling"):
                    refresh(self.master, self.edit(edit), self.runs, out)
                self.assertFalse(out.exists())


class PhaseNoiseEdits(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.path = self.folder / "ssb.csv"
        self.path.write_text("f,L\n100,-120\n1000,-121\n10000,-122\n", encoding="utf-8")
        self.cfg = dict(
            x="f",
            y="L",
            units={"f": "Hz", "L": "dBc/Hz"},
            source="synthetic",
            analysis="phase_noise",
            carrier_hz=1e9,
            spur_policy="continuous_only",
        )

    def test_explicit_band_carrier_and_spur_policy_define_identity(self):
        for field, original, changed in (
            (
                "band_edges_hz",
                dict(band_edges_hz=[100, 1000, 10000]),
                dict(band_edges_hz=[100, 2000, 10000]),
            ),
            ("start", dict(start=100, stop=10000), dict(start=200, stop=10000)),
            ("stop", dict(start=100, stop=10000), dict(start=100, stop=9000)),
            ("carrier_hz", {}, dict(carrier_hz=2e9)),
            ("spur_policy", {}, {}),
        ):
            with self.subTest(field=field):
                before = analyze(self.path, dict(self.cfg, **original))
                config = dict(self.cfg, **changed)
                if field == "spur_policy":
                    del config["spur_policy"]
                after = analyze(self.path, config)
                master = self.folder / field
                build([before], master, only=1)
                out = self.folder / "unexpected"
                with self.assertRaisesRegex(ValueError, "identity changed: " + field):
                    refresh(master, master / "figure.pptx", [after], out)
                self.assertFalse(out.exists())

    def test_default_limits_follow_the_csv_endpoints(self):
        master = self.folder / "full"
        build([analyze(self.path, self.cfg)], master, only=1)
        deck = master / "figure.pptx"
        self.path.write_text("f,L\n200,-120\n1000,-121\n10000,-122\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "frequency range changed"):
            refresh(
                master, deck, [analyze(self.path, self.cfg)], self.folder / "narrow"
            )
        self.path.write_text("f,L\n100,-120\n500,-121\n10000,-123\n", encoding="utf-8")
        updated = [analyze(self.path, self.cfg)]
        out = self.folder / "same-band"
        refresh(master, deck, updated, out)
        self.assertTrue(verify(out, updated))
