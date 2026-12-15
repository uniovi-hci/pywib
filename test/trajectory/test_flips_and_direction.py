import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import TestData, process_csv

from pywib import direction_changes, extract_traces_by_session, x_flips, y_flips


class TestFlipsAndDirection(unittest.TestCase):
    def setUp(self):
        self.single_session = process_csv(TestData.dataFile_4)
        self.multiple_sessions = process_csv(TestData.dataFile_5)

    def test_x_flips_dataframe(self):
        """Input/context: one session from the single-trajectory CSV fixture.

        Expected output: the trajectory has exactly eight horizontal
        direction flips.
        """
        flips = x_flips(self.single_session.copy())
        self.assertGreaterEqual(flips, 0)
        self.assertEqual(flips, 8)

    def test_y_flips_dataframe(self):
        """Input/context: one session from the single-trajectory CSV fixture.

        Expected output: the trajectory has exactly six vertical direction
        flips.
        """
        flips = y_flips(self.single_session.copy())
        self.assertGreaterEqual(flips, 0)
        self.assertEqual(flips, 6)

    def test_x_flips_per_user(self):
        """Input/context: the single-session fixture, aggregated per user.

        Expected output: SESSION_A has eight horizontal direction flips.
        """
        flips = x_flips(self.single_session.copy(), per_traces=False, per_user=True)
        self.assertGreaterEqual(flips.get("SESSION_A"), 0)
        self.assertEqual(flips.get("SESSION_A"), 8)

    def test_y_flips_per_user(self):
        """Input/context: the single-session fixture, aggregated per user.

        Expected output: SESSION_A has six vertical direction flips.
        """
        flips = y_flips(self.single_session.copy(), per_traces=False, per_user=True)
        self.assertGreaterEqual(flips.get("SESSION_A"), 0)
        self.assertEqual(flips.get("SESSION_A"), 6)

    def test_x_flips_by_trace(self):
        """Input/context: both sessions in the trajectory fixture, segmented.

        Expected output: SESSION_A and SESSION_B each have eight horizontal
        direction flips.
        """
        traces = extract_traces_by_session(self.multiple_sessions.copy())
        flips = x_flips(None, traces, per_traces=True)
        self.assertGreaterEqual(flips.get("SESSION_A"), 0)
        self.assertEqual(flips.get("SESSION_A"), 8)
        self.assertGreaterEqual(flips.get("SESSION_B"), 0)
        self.assertEqual(flips.get("SESSION_B"), 8)

    def test_y_flips_by_trace(self):
        """Input/context: both sessions in the trajectory fixture, segmented.

        Expected output: SESSION_A and SESSION_B each have six vertical
        direction flips.
        """
        traces = extract_traces_by_session(self.multiple_sessions.copy())
        flips = y_flips(None, traces, per_traces=True)
        self.assertGreaterEqual(flips.get("SESSION_A"), 0)
        self.assertEqual(flips.get("SESSION_A"), 6)
        self.assertGreaterEqual(flips.get("SESSION_B"), 0)
        self.assertEqual(flips.get("SESSION_B"), 6)

    def test_direction_changes_per_traces(self):
        """Input/context: the single-session fixture, evaluated per trace.

        Expected output: the trace-level direction-change values sum to 12.
        """
        changes = direction_changes(self.single_session.copy(), None, True)
        for values in changes.values():
            self.assertEqual(sum(values), 12)

    def test_direction_changes_per_user(self):
        """Input/context: the single-session fixture, evaluated per user.

        Expected output: the user's direction-change values sum to 14.
        """
        changes = direction_changes(self.single_session.copy(), None, True, True)
        for values in changes.values():
            self.assertEqual(sum(values), 14)

    def test_direction_changes(self):
        """Input/context: the single-session fixture, without trace splitting.

        Expected output: the scalar direction-change count is 14.
        """
        changes = direction_changes(self.single_session.copy(), None, False)
        self.assertEqual(changes, 14)


if __name__ == "__main__":
    unittest.main()
