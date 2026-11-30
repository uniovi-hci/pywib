import math
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import TestData, process_csv

from pywib import ColumnNames, path, total_distance


class TestPathAndDistance(unittest.TestCase):
    def setUp(self):
        self.data = process_csv(TestData.dataFile)

    @staticmethod
    def _point_distance(actual, previous):
        dx = actual[0] - previous[0]
        dy = actual[1] - previous[1]
        return math.sqrt(dx**2 + dy**2)

    def test_path_dataframe(self):
        """Input/context: the window-resize CSV fixture, processed as one path.

        Expected output: the first row's distance is zero; each later row's
        distance is the Euclidean distance from the preceding (x, y) point.
        """
        path_values = path(self.data, per_traces=False)
        previous_point = None

        for _, entry in path_values.iterrows():
            actual_point = (entry[ColumnNames.X], entry[ColumnNames.Y])
            expected_distance = (
                0
                if previous_point is None
                else self._point_distance(actual_point, previous_point)
            )
            self.assertAlmostEqual(entry[ColumnNames.DISTANCE], expected_distance)
            previous_point = actual_point

    def test_path_per_trace(self):
        """Input/context: the window-resize fixture, segmented into traces.

        Expected output: each trace begins with distance zero and subsequent
        distances equal the Euclidean distance between consecutive points.
        """
        path_values = path(self.data, per_traces=True)

        for traces in path_values.values():
            for trace in traces:
                previous_point = None
                for _, entry in trace.iterrows():
                    actual_point = (entry[ColumnNames.X], entry[ColumnNames.Y])
                    expected_distance = (
                        0
                        if previous_point is None
                        else self._point_distance(actual_point, previous_point)
                    )
                    self.assertAlmostEqual(
                        entry[ColumnNames.DISTANCE], expected_distance
                    )
                    previous_point = actual_point

    def test_total_distance(self):
        """Input/context: the window-resize fixture, aggregated across all rows.

        Expected output: the total path length is 4778.86708428897.
        """
        total = total_distance(self.data, per_traces=False, per_user=False)
        self.assertAlmostEqual(total, TestData.totalDistance)

    def test_total_distance_per_trace(self):
        """Input/context: the window-resize fixture, aggregated per trace.

        Expected output: SESSION_A has length 2061.577310586391 and the other
        session (SESSION_B) has length 1600.
        """
        total = total_distance(self.data, per_traces=True, per_user=False)
        for session, value in total.items():
            if session == "SESSION_A":
                self.assertAlmostEqual(value, TestData.totalDistance_SESSIONA_trace)
            else:
                self.assertAlmostEqual(value, TestData.totalDistance_SESSIONB_trace)

    def test_total_distance_per_user(self):
        """Input/context: the window-resize fixture, aggregated per user.

        Expected output: SESSION_A has length 3070.066335225463 and SESSION_B
        has length 1800.
        """
        total = total_distance(self.data, per_traces=False, per_user=True)
        for session, value in total.items():
            if session == "SESSION_A":
                self.assertAlmostEqual(value, TestData.totalDistance_SESSIONA)
            else:
                self.assertAlmostEqual(value, TestData.totalDistance_SESSIONB)


if __name__ == "__main__":
    unittest.main()
