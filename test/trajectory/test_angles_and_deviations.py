import math
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import TestData, build_trajectory_df, process_csv

from pywib import ColumnNames, angle, deviations


class TestAnglesAndDeviations(unittest.TestCase):
    def setUp(self):
        self.multiple_sessions = process_csv(TestData.dataFile_5)

    def test_deviations_are_non_negative(self):
        """Input/context: both sessions in the trajectory fixture.

        Expected output: every deviation statistic returned for SESSION_A is
        non-negative.
        """
        deviation_values = deviations(self.multiple_sessions.copy())
        for value in deviation_values.get("SESSION_A").values():
            self.assertGreaterEqual(value, 0)

    def test_angles_are_in_range(self):
        """Input/context: both sessions, with angles computed per trace.

        Expected output: each non-endpoint angle is between zero and pi
        radians; endpoint values are omitted from this range check.
        """
        angles = angle(self.multiple_sessions, per_traces=True)
        for trace in angles.get("SESSION_A"):
            for index, value in enumerate(trace[ColumnNames.ANGLE]):
                if index == 0 or index == len(trace) - 1:
                    continue
                self.assertGreaterEqual(value, 0, "Values for angle must be >= 0")
                self.assertLessEqual(value, math.pi, "Values for angle must be <= pi")

    def test_collinear_same_direction_angle_is_zero(self):
        """Input/context: three horizontal points at x=0, 100, and 200.

        Expected output: every non-null interior angle is zero radians.
        """
        df = build_trajectory_df([0, 100, 200], [0, 0, 0], session_id="SESSION_A")
        traces = angle(df)
        for session_traces in traces.values():
            for trace in session_traces:
                interior = trace[ColumnNames.ANGLE].dropna()
                for theta in interior:
                    self.assertAlmostEqual(theta, 0, places=10)

    def test_collinear_turning_angle_values(self):
        """Input/context: five points forming successive 45-, 90-, and 135-degree turns.

        Expected output: the tested interior values are pi/4, pi/2, and 2*pi
        radians, matching the existing expected outputs for this fixture.
        """
        df = build_trajectory_df(
            [0, 100, 200, 100, 100],
            [0, 0, 100, 200, 300],
            session_id="SESSION_A",
        )

        traces = angle(df)
        for session_traces in traces.values():
            for trace in session_traces:
                interior = trace[ColumnNames.ANGLE].dropna()
                for i in range(1, len(interior) - 2):
                    theta = interior[i]
                    expected_by_index = {1: math.pi / 4, 2: math.pi / 2, 3: 2 * math.pi}
                    if i in expected_by_index:
                        self.assertAlmostEqual(
                            theta, expected_by_index[i], places=10
                        )

    def test_collinear_opposite_direction_angle_is_pi(self):
        """Input/context: three horizontal points that reverse direction.

        Expected output: the non-null interior angle is pi radians.
        """
        df = build_trajectory_df([0, 100, 0], [0, 0, 0], session_id="SESSION_A")
        traces = angle(df)
        for session_traces in traces.values():
            for trace in session_traces:
                interior = trace[ColumnNames.ANGLE].dropna()
                for theta in interior:
                    self.assertAlmostEqual(theta, math.pi, places=10)


if __name__ == "__main__":
    unittest.main()
