import sys
from pathlib import Path

TEST_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = TEST_DIR.parent
if str(TEST_DIR) not in sys.path:
    sys.path.insert(0, str(TEST_DIR))

from utils import build_trajectory_df, import_pyModule, process_csv

import_pyModule()


class TestData:
    dataFile = REPO_ROOT / "test" / "test_data" / "test_window_resize_error.csv"
    dataFile_2 = REPO_ROOT / "test" / "test_data" / "test_auc.csv"
    dataFile_4 = REPO_ROOT / "test" / "test_data" / "test_trajectory_single.csv"
    dataFile_5 = REPO_ROOT / "test" / "test_data" / "test_trajectory.csv"

    totalDistance = 4778.86708428897
    totalDistance_SESSIONA = 3070.066335225463
    totalDistance_SESSIONB = 1800
    totalDistance_SESSIONA_trace = 2061.577310586391
    totalDistance_SESSIONB_trace = 1600
