import tempfile
import unittest
from pathlib import Path
from studio import read_csv, Timeline, Renderer

class StudioTests(unittest.TestCase):
    def setUp(self):
        self.groups = read_csv(Path("examples/synthetic.csv"), 15)
        self.timeline = Timeline(self.groups, 10, 1, 1)

    def test_annual_observations_exact(self):
        for i, (y, rows) in enumerate(self.groups.items()):
            s = self.timeline.state(i * self.timeline.step)
            self.assertEqual([o.key for o in s.rows], [o.key for o in rows])
            self.assertEqual(s.values, {o.key: o.value for o in rows})

    def test_card_count_and_nonnegative_interpolation(self):
        for n in range(self.timeline.frames):
            s = self.timeline.state(n)
            self.assertEqual(len({o.key for o in s.rows}), 15)
            self.assertTrue(all(v >= 0 for v in s.values.values()))

    def test_membership_change(self):
        s = self.timeline.state(15)
        self.assertIn("IN", s.membership.values())
        self.assertEqual(len(s.rows), 15)

    def test_bad_rows_rejected(self):
        data = Path("examples/synthetic.csv").read_text().splitlines()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"bad.csv"
            path.write_text("\n".join(data[:-1]))
            with self.assertRaises(ValueError):
                read_csv(path, 15)

    def test_render_dimensions(self):
        renderer = Renderer(self.timeline, "Synthetic forwarding ranks", "tons",
                            "Synthetic demonstration", True)
        self.assertEqual(renderer.frame(0).size, (1080, 1350))
        self.assertEqual(renderer.frame(15).size, (1080, 1350))

if __name__ == "__main__":
    unittest.main()
