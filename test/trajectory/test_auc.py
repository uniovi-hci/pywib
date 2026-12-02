import unittest
from unittest import mock
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from test.trajectory._support import TestData, build_trajectory_df, process_csv

from pywib import ColumnNames, auc
from pywib.utils.movement import trajectory as traj_mod


class TestAUC(unittest.TestCase):
    def setUp(self):
        self.data_auc = process_csv(TestData.dataFile_2)

    def test_auc(self):
        """Input/context: the AUC fixture, analyzed as one complete trajectory.

        Expected output: geometric and execution AUC values are both
        non-negative scalars.
        """
        auc_geom, auc_exec = auc(self.data_auc.copy(), per_traces=False)
        self.assertGreaterEqual(auc_geom, 0)
        self.assertGreaterEqual(auc_exec, 0)

    def test_auc_by_trace(self):
        """Input/context: the AUC fixture, grouped into individual traces.

        Expected output: each trace has non-negative geometric and execution
        AUC values.
        """
        values = auc(self.data_auc.copy(), per_traces=True)
        for session_values in values.values():
            for trace_values in session_values:
                self.assertGreaterEqual(trace_values[0], 0)
                self.assertGreaterEqual(trace_values[1], 0)

    def test_auc_geometric_tiny_chunk_matches_unchunked(self):
        """Input/context: a four-point path with alternating y coordinates.

        Expected output: limiting internal work to two elements per chunk
        produces the same geometric AUC as the unchunked computation.
        """
        df = build_trajectory_df([0, 100, 200, 300], [0, 50, 0, 50])
        reference = traj_mod._auc_geometric_deviation(df.copy())

        # A two-element budget forces one row per chunk across the optimal path.
        with mock.patch.object(traj_mod, "_AUC_CHUNK_MAX_ELEMS", 2):
            chunked = traj_mod._auc_geometric_deviation(df.copy())

        self.assertAlmostEqual(reference, chunked, places=12)

    def test_auc_geometric_matches_legacy_loop(self):
        """Input/context: a deterministic 40-point path with random coordinates.

        Expected output: the vectorized geometric AUC matches the legacy
        point-to-segment loop to 10 decimal places.
        """
        rng = np.random.default_rng(0)
        df = build_trajectory_df(rng.uniform(0, 500, 40), rng.uniform(0, 500, 40))

        new = traj_mod._auc_geometric_deviation(df.copy())

        df_opt = traj_mod.compute_optimal_path(df.copy())
        ux, uy = df[ColumnNames.X].values, df[ColumnNames.Y].values
        ox, oy = df_opt[ColumnNames.X].values, df_opt[ColumnNames.Y].values
        distances = [
            min(
                traj_mod.point_to_segment_distance(
                    px, py, ux[j], uy[j], ux[j + 1], uy[j + 1]
                )
                for j in range(len(ux) - 1)
            )
            for px, py in zip(ox, oy)
        ]
        distance_along_path = np.concatenate(
            ([0], np.cumsum(np.hypot(np.diff(ox), np.diff(oy))))
        )
        legacy = np.trapezoid(distances, distance_along_path) / distance_along_path[-1]

        self.assertAlmostEqual(new, legacy, places=10)

    def test_auc_geometric_repeated_points(self):
        """Input/context: a path containing repeated consecutive coordinates.

        Expected output: geometric AUC is finite despite zero-length segments.
        """
        df = build_trajectory_df([0, 0, 100, 100], [0, 0, 50, 50])
        self.assertTrue(np.isfinite(traj_mod._auc_geometric_deviation(df.copy())))


if __name__ == "__main__":
    unittest.main()
