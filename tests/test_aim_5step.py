"""离线单测：aim_5step。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from maapetit.agent.experiments import aim_5step as m


def test_import():
    assert m is not None
