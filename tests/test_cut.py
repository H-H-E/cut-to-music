import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"skills/cut-to-music/scripts"))
import cut
from cadence_guard import review


class Timeline(unittest.TestCase):
    def setUp(self):
        self.shot = {"file": "a.mp4", "in": 10, "out": 100, "frames": 24}

    def test_contact_on_second_shot(self):
        second = dict(self.shot, contact=50, hit=30)
        self.assertEqual(cut.plan({"shots": [self.shot, second]})[2][1],
                         (24, 44, 24, "a.mp4"))

    def test_refuse_short_handles(self):
        with self.assertRaisesRegex(ValueError, "cutaway"):
            cut.plan({"shots": [dict(self.shot, contact=10, hit=12)]})

    def test_invalid_manifest(self):
        for fields in (dict(hit=10), dict(frames=0), dict(speed=1.1),
                       dict(contact=20, hit=24), dict(frames=2.3)):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                cut.plan({"shots": [dict(self.shot, **fields)]})

    def test_local_spike_at_normal_average(self):
        result = review([0, .02, .1], 20)
        self.assertAlmostEqual(result.signed_mean, 1)
        self.assertFalse(result.approved)

    def test_silence_preserves_bed(self):
        bed = np.full((48000, 2), .1, dtype=np.float32)
        with patch.object(cut, "audio", return_value=bed):
            result = cut.mix({"bed": __file__}, Path.cwd(), len(bed))
        np.testing.assert_allclose(result, bed)

    def test_lead_ducks_and_recovers(self):
        def fixture(path, start, size):
            x = np.zeros((size, 2), dtype=np.float32)
            x[:, int(size < 96000)] = .1
            return x
        project = {"bed": __file__, "lead": __file__,
                   "dialogue": [{"file": __file__, "duration": .5, "at": .7}]}
        with patch.object(cut, "audio", side_effect=fixture):
            result = cut.mix(project, Path.cwd(), 96000)
        self.assertLess(result[48000, 0], .1)
        self.assertGreater(result[48000, 0], .05)
        self.assertAlmostEqual(result[-1, 0], .2, places=5)

    def test_past_end(self):
        with patch.object(cut, "audio", return_value=np.zeros((100, 2))):
            with self.assertRaisesRegex(ValueError, "outside"):
                cut.mix({"bed": __file__, "dialogue": [{"at": 4, "duration": 1}]},
                        Path.cwd(), 100)
