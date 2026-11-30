 
import unittest
import numpy as np
import pandas as pd
import sys
import os
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from utils import process_csv, import_pyModule

import_pyModule()

from pywib import ColumnNames, EventTypes, to_pywib_df, velocity, velocity_metrics



class TestEyeTrackingCsv(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        csv_path =  "test/test_data/test_eye_tracking.csv"
        df = pd.read_csv(
            csv_path,
            usecols=["sessionId", "eventType", "timeStamp", "x", "y"],
            low_memory=False,  # Avoid pandas' mixed-type chunk concatenation bug.
        )
        # This export already has Unix timestamps in milliseconds.
        df = df.loc[
            df["eventType"].isna(), ["sessionId", "timeStamp", "x", "y"]
        ].dropna().copy()
        df["Event"] = EventTypes.EVENT_GAZE
        cls.data = to_pywib_df(
            df=df,
            colSessionId="sessionId",
            colX="x",
            colY="y",
            colTimeStamp="timeStamp",
            colEventType="Event",
        )

    def test_velocity_from_csv(self):
        self.assertGreater(len(self.data), 1)
        result = velocity(df=self.data.copy(), per_traces=False)

        dt = result[ColumnNames.TIME_STAMP].diff().to_numpy()
        dx = result[ColumnNames.X].diff().to_numpy()
        dy = result[ColumnNames.Y].diff().to_numpy()
        expected = np.zeros(len(result))
        np.divide(np.hypot(dx, dy), dt, out=expected, where=(dt != 0) & ~np.isnan(dt))
        np.testing.assert_allclose(result[ColumnNames.VELOCITY], expected)
        self.assertTrue((result[ColumnNames.VELOCITY] > 0).any())

    def test_velocity_traces_from_csv(self):
        traces = velocity(df=self.data.copy(), per_traces=True)
        self.assertEqual(set(traces), set(self.data[ColumnNames.SESSION_ID]))
        for session_traces in traces.values():
            self.assertEqual(len(session_traces), 1)
            trace = session_traces[0]
            valid = (self.data[ColumnNames.X] > -1) & (self.data[ColumnNames.Y] > -1)
            self.assertEqual(len(trace), valid.sum())
            self.assertTrue((trace[ColumnNames.EVENT_TYPE] == EventTypes.EVENT_GAZE).all())
            self.assertTrue((trace[ColumnNames.VELOCITY] > 0).any())

    def test_velocity_metrics_from_csv_traces(self):
        traces = velocity(df=self.data.copy(), per_traces=True)
        metrics = velocity_metrics(traces=traces)
        self.assertEqual(set(metrics), set(traces))
        for session_id, session_traces in traces.items():
            values = session_traces[0][ColumnNames.VELOCITY]
            values = values[values > 0]
            self.assertFalse(values.empty)
            self.assertAlmostEqual(metrics[session_id]["mean"], values.mean())
            self.assertAlmostEqual(metrics[session_id]["max"], values.max())
            self.assertAlmostEqual(metrics[session_id]["min"], values.min())

    def test_velocity(self):
        # Synthetic SDK system timestamps and gaze positions in screen pixels.
        df = pd.DataFrame({
            "Participant": ["s1"] * 3,
            "Gaze Point X": [100.0, 110.0, 120.0],
            "Gaze Point Y": [200.0, 205.0, 210.0],
            "system_time_stamp": [10_000_000, 10_010_000, 10_020_000],
        })

        reference_system_us = 10_000_000
        reference_unix_us = 1_700_000_000_000_000
        df["unix_ms"] = (
            reference_unix_us + df["system_time_stamp"] - reference_system_us
        ) / 1000

        df["Event"] = EventTypes.EVENT_GAZE
        df = to_pywib_df(
            df=df,
            colSessionId="Participant",
            colX="Gaze Point X",
            colY="Gaze Point Y",
            colTimeStamp="unix_ms",
            colEventType="Event",
        )
        df = velocity(df=df, per_traces=False)
        self.assertTrue(df[ColumnNames.VELOCITY].count() > 0)