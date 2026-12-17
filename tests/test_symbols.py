"""Check editable glyph geometry, analytical examples and gallery navigation."""

import itertools
import math
import sys
import unittest
from pathlib import Path

from pptx.shapes.connector import Connector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/ic-paper-figures/scripts"))
import symbols as s  # noqa: E402
from studio import CATEGORIES, ALL, BUILDERS  # noqa: E402


def vertices(shape):
    return [
        ((shape.left + int(pt.get("x"))) / 25400, (shape.top + int(pt.get("y"))) / 25400)
        for pt in shape._element.xpath(".//a:path/a:*/a:pt")
    ]


class SymbolTests(unittest.TestCase):
    def test_mos_orientation_and_arrow(self):
        # Check the actual freeform tip and the declared terminals independently.
        for pm, side, horiz, rev in itertools.product(
            (True, False), (-1, 1), (True, False), (True, False)
        ):
            _, g = s.canvas(100)
            p = s.fet(g, 50, 50, pm, side, horiz, True, rev)
            axis = int(not horiz)
            polarity = (-1 if pm else 1) * (-1 if rev else 1)
            self.assertEqual(p["S"][axis], 50 + polarity * 8)
            self.assertEqual(p["D"][axis], 50 - polarity * 8)
            self.assertEqual(p["G"][1 - axis], 50 + side * 15)
            self.assertEqual(p["B"][1 - axis], 50 - side * 5)
            (glyph,) = [z for z in g if z.name == "Source arrow"]
            tip, b, c = vertices(glyph)
            self.assertAlmostEqual(tip[axis], 50 + polarity * 6.8, places=4)
            direction = (tip[1 - axis] - (b[1 - axis] + c[1 - axis]) / 2) * side
            self.assertAlmostEqual(direction, 5.3 if pm else -5.3, places=4)
        with self.assertRaises(ValueError):
            s.fet(g, 50, 50, side=0)

    def test_emitter_and_diode(self):
        for pnp in (True, False):
            _, g = s.canvas(100)
            pins = s.bjt(g, 50, 50, pnp)
            tip, b, c = vertices(next(z for z in g if z.name == "Arrowhead"))
            self.assertEqual(pins["E"][1], 32 if pnp else 68)
            self.assertEqual(tip[0] < b[0] and tip[0] < c[0], pnp)
            self.assertEqual(tip[1] < 50, pnp)
            self.assertEqual(s.diode(g, 50, 50), {"A": (50, 45), "K": (50, 55)})
            self.assertEqual(g[-1].name, "Cathode")
            self.assertEqual(g[-1].top, 55 * 25400)

    def test_transmission_gate_geometry(self):
        for vertical, controls in itertools.product((False, True), repeat=2):
            with self.subTest(vertical=vertical, controls=controls):
                _, g = s.canvas(100)
                pins = (
                    s.tg(g, 50, 50)
                    if controls and not vertical
                    else s.tg(g, 50, 50, controls=controls, vertical=vertical)
                )

                def local(x, y):
                    # Undo the clockwise rotation in screen coordinates.
                    u, v = (y - 50, 50 - x) if vertical else (x - 50, y - 50)
                    return round(u, 3), round(v, 3)

                ports = {key: local(*point) for key, point in pins.items()}
                self.assertEqual(
                    ports,
                    {"A": (-17.6, 0), "B": (17.6, 0), "EN": (0, -21), "EN_BAR": (0, 21)},
                )
                # Suppressing the clock labels must leave the four physical leads intact.
                leads = {
                    frozenset(
                        (
                            local(z.begin_x / 25400, z.begin_y / 25400),
                            local(z.end_x / 25400, z.end_y / 25400),
                        )
                    )
                    for z in g
                    if isinstance(z, Connector)
                }
                for key, point in (
                    ("A", (-9, 0)),
                    ("B", (9, 0)),
                    ("EN", (0, -4.5)),
                    ("EN_BAR", (0, 8.7)),
                ):
                    self.assertIn(frozenset((point, ports[key])), leads)
                self.assertEqual(sum(z.name == "Complement" for z in g), int(controls))
                (bubble,) = [z for z in g if z.name == "TG inversion"]
                self.assertAlmostEqual(bubble.width / 25400, 4.2, places=4)
                self.assertEqual(bubble.height, bubble.width)
                cx = (bubble.left + bubble.width / 2) / 25400
                cy = (bubble.top + bubble.height / 2) / 25400
                self.assertEqual(local(cx, cy), (0, 6.6))
                for name, direction in (("TG forward", 1), ("TG reverse", -1)):
                    (glyph,) = [z for z in g if z.name == name]
                    start, a, b, end = [local(*pt) for pt in vertices(glyph)]
                    self.assertEqual(start, (9 * direction, 0))
                    self.assertEqual(end, start)
                    base = -4.5 * direction
                    self.assertEqual({a, b}, {(base, -6.75), (base, 6.75)})

    def test_transmission_gate_devices(self):
        _, g = s.canvas(100)
        tg = s.tg_devices(g, 50, 50)
        self.assertEqual(tg["EN"], (50, 29))
        self.assertEqual(tg["EN_BAR"], (50, 71))
        self.assertEqual(sum(z.name == "Complement" for z in g), 1)
        arrows = [vertices(z)[0] for z in g if z.name == "Source arrow"]
        self.assertEqual(len(arrows), 2)
        self.assertAlmostEqual(arrows[0][0], arrows[1][0])
        self.assertLess(arrows[0][0], 50)

    def test_comparators(self):
        _, g = s.canvas(100)
        for side, plus in itertools.product([-1, 1], [True, False]):
            pins = s.comparator_symbol(g, 100, 50, side, plus)
            self.assertEqual(pins["+"], (100, 41 if plus else 59))
            self.assertEqual(pins["-"], (100, 59 if plus else 41))
            self.assertEqual(pins["out"], (100 + 34 * side, 50))

    def test_arrow_weights_and_path_validation(self):
        _, g = s.canvas(90)
        for key in ("current", "stronger", "signal", "dimension"):
            s.annotate(g, (10, 10), (50, 10), key)
            self.assertAlmostEqual(g[-1].shapes[-1].line.width / 25400, s.ARROWS[key][0], places=4)
        s.signal_path(g, [(10, 30), (50, 30), (50, 60)])
        curve = g[-1].shapes[0]
        self.assertAlmostEqual(curve.line.width / 25400, 1.78, places=4)
        self.assertGreater(len(vertices(curve)), 8)
        for xy in [[(0, 0), (2, 2)], [(0, 0), (0, 1)], [(0, 0), (0, 10), (0, 20)]]:
            with self.assertRaises(ValueError):
                s.signal_path(g, xy)


class AnalysisTests(unittest.TestCase):
    def test_filter_pies_and_chopper(self):
        import budget
        import filter_response as rc
        import chopper

        f = 1 / (math.tau * rc.R_F * rc.C_F)
        self.assertAlmostEqual(rc.response(f), 1 - 1j)
        for lev, nominal in zip(chopper.levels(0.5), (32, 16, 24)):
            self.assertAlmostEqual(lev, nominal)
        self.assertAlmostEqual(chopper.levels(0.6)[2] - 24, 1.6)
        for i, total in ((1, 820), (2, 84000)):
            x = [row[i] for row in budget.BUDGET]
            self.assertEqual(sum(x), total)
            self.assertAlmostEqual(sum(budget.shares(x)), 1)
        with self.assertRaises(ValueError):
            budget.shares([1, 1, 1, 1, 0])

    def test_common_centroid(self):
        from matching import center, CENTROID, SPLIT

        self.assertEqual(center(CENTROID, "A"), center(CENTROID, "B"))
        self.assertEqual(center(SPLIT, "B")[0] - center(SPLIT, "A")[0], 20)
        self.assertEqual(center(CENTROID, "A"), (30, 30))

    def test_model_slice_and_zoom(self):
        from design_map import minimum_current, settling_time
        import scope_view as scope

        for load, expected in [(3, 62.7), (4, 99.8), (6, 201.8)]:
            value = minimum_current(load)
            self.assertAlmostEqual(value, expected, places=1)
            self.assertAlmostEqual(settling_time(value, load), 60)
            self.assertGreater(settling_time(value - 0.01, load), 60)
        with self.assertRaises(ValueError):
            settling_time(0, 3)
        self.assertAlmostEqual(scope.PERIOD, math.log(2))
        self.assertAlmostEqual(scope.FIRST, 0.5 * math.log(3))
        a, b = scope.DETAIL
        self.assertEqual(
            [v for v in scope.traces(*scope.OVERVIEW) if a < v[0] < b], scope.traces(a, b)[1:-1]
        )

    def test_gallery_navigation(self):
        self.assertEqual(len(set(ALL)), len(ALL))
        self.assertEqual(set(ALL), set(BUILDERS) | {"pair", "sampler", "ota", "losses"})
        self.assertEqual(set(ALL), {p.stem for p in (ROOT / "examples").glob("*.pptx")})
        makefile = (ROOT / "Makefile").read_text(encoding="utf-8")
        self.assertEqual(makefile.split("EXAMPLES := ")[1].splitlines()[0].split(), ALL)
        for group, items in CATEGORIES.items():
            src = ROOT / "gallery" / (group + ".md")
            body = src.read_text(encoding="utf-8")
            for key in items:
                for suffix in ("pdf", "png", "pptx"):
                    self.assertIn(f"../examples/{key}.{suffix}", body)
