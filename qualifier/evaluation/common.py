"""Shared paths/helpers for the qualifier evaluation scripts (no third-party imports)."""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SUBMISSION = os.path.join(ROOT, "submission")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


def default_train_dir():
    """$ITH_TRAIN, else <project>/data/repo/train (legacy), else <project>/../data/train."""
    env = os.environ.get("ITH_TRAIN")
    if env:
        return env
    for c in (os.path.join(ROOT, "data", "repo", "train"),
              os.path.join(os.path.dirname(ROOT), "data", "train")):
        if os.path.isdir(c):
            return c
    return os.path.join(os.path.dirname(ROOT), "data", "train")


def train_files(train_dir=None, limit=None):
    files = sorted(glob.glob(os.path.join(train_dir or default_train_dir(), "set_*.json")))
    return files[:limit] if limit else files
