import unittest
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import TestData, process_csv

from pywib import (
    ColumnNames,
    angular_acceleration,
    angular_velocity,
)


class TestAngularDynamics(unittest.TestCase):
    def setUp(self):
        self.multiple_sessions = process_csv(TestData.dataFile_5)

    def test_angular_velocity_is_non_negative(self):
        """Input/context: both sessions in the trajectory fixture, per trace.

        Expected output: every angular-velocity value is non-negative.
        """
        angular_velocities = angular_velocity(
            self.multiple_sessions.copy(), per_traces=True
        )
        for traces in angular_velocities.values():
            for trace in traces:
                for value in trace[ColumnNames.ANGULAR_VELOCITY]:
                    self.assertGreaterEqual(value, 0)

    def test_angular_acceleration_matches_velocity_difference(self):
        """Input/context: both sessions in the trajectory fixture, per trace.

        Expected output: angular acceleration equals the first difference in
        angular velocity divided by dt, with zero used where dt is zero.
        """
        accelerations = angular_acceleration(
            self.multiple_sessions.copy(), per_traces=True
        )
        for traces in accelerations.values():
            for trace in traces:
                expected = (
                    trace[ColumnNames.ANGULAR_VELOCITY].diff().fillna(0)
                    / trace[ColumnNames.DT]
                )
                expected = expected.where(trace[ColumnNames.DT] != 0, 0)

                np.testing.assert_allclose(
                    trace[ColumnNames.ANGULAR_ACCELERATION],
                    expected,
                )


if __name__ == "__main__":
    unittest.main()
