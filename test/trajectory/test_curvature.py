import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import build_trajectory_df

from pywib import curvature


class TestCurvature(unittest.TestCase):
    def test_direction_change_wraps_across_pi(self):
        """Input/context: two consecutive movement vectors straddling +pi/-pi.

        Expected output: the small wrapped turn is used, rather than a turn
        close to 2*pi, when computing average curvature.
        """
        df = build_trajectory_df([100, 99, 98], [0, 0.1, 0])

        first_direction = math.atan2(0.1, -1)
        second_direction = math.atan2(-0.1, -1)
        wrapped_change = math.atan2(
            math.sin(second_direction - first_direction),
            math.cos(second_direction - first_direction),
        )
        expected = abs(wrapped_change) / math.hypot(1, 0.1)

        result = curvature(df)

        self.assertAlmostEqual(result["SESSION_TEST"], expected)

    def test_repeated_positions_do_not_produce_infinite_curvature(self):
        """Input/context: two identical moving segments separated by a repeated
        position, which creates a zero-distance event.

        Expected output: zero curvature, since the non-zero movement segments
        have the same direction; the session result is finite.
        """
        df = build_trajectory_df([0, 1, 1, 2], [0, 1, 1, 2])

        result = curvature(df)

        self.assertTrue(np.isfinite(result["SESSION_TEST"]))
        self.assertAlmostEqual(result["SESSION_TEST"], 0)


if __name__ == "__main__":
    unittest.main()
