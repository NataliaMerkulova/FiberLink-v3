"""Regression checks on synthetic geometry. No downloads or AFV files needed."""
import unittest

import numpy as np

from benchmark import predict, report, score, windows


class ExteriorBenchmark(unittest.TestCase):
    def setUp(self):
        self.origin = np.zeros(3)
        self.z = 128
        # Neither hidden boundary is a source vertex. A reader that interpolates
        # across the mask would leak the interior into the nearest samples.
        self.trace = np.array([[128., 128., depth] for depth in (94, 102, 128, 154, 162)])

    def test_mask_independence(self):
        before = predict(windows([self.trace], self.z, self.origin))
        changed = self.trace.copy()
        changed[2, :2] += [401, -227]
        after = predict(windows([changed], self.z, self.origin))
        self.assertTrue(before[(0, 0)]["two_way"])
        self.assertEqual(before, after)
        first = report(score([self.trace], self.z, self.origin))
        second = report(score([changed], self.z, self.origin))
        for method in ("combined", "two_way", "shortlist"):
            self.assertEqual(first[method]["full"], 1)
            self.assertEqual(second[method]["position_miss"], 1)

    def test_fractional_vertex(self):
        # All integer XY samples match. One original vertex between levels fails.
        spike = np.array([[128., 128., 128.1], [150., 128., 128.5], [128., 128., 128.9]])
        curve = np.vstack([self.trace[:3], spike, self.trace[3:]])
        result = report(score([curve], self.z, self.origin))
        self.assertEqual(result["eligible"], 1)
        self.assertEqual(result["two_way"]["position_miss"], 1)
        self.assertEqual(result["two_way"]["full"], 0)

    def test_different_sources_are_separate(self):
        result = report(score([self.trace[:2], self.trace[-2:]], self.z, self.origin))
        self.assertEqual(result["eligible"], 0)
        self.assertEqual(result["two_way"]["different_id"], 1)
        self.assertEqual(result["two_way"]["full"], 0)

    def test_no_mate(self):
        result = report(score([self.trace[:2]], self.z, self.origin))
        self.assertEqual(result["empty_side"], 256)
        self.assertEqual(result["eligible"], 0)
        self.assertEqual(result["two_way"]["different_id"], 0)


if __name__ == "__main__":
    unittest.main()
