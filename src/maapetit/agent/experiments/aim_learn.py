"""自主学习落点偏移量：把每竿的（落点 - 目标）误差反向补偿到下一竿。

独立模块，便于单测；接入方式见 docs/experiments/aim-learn-offset.md。
"""

from __future__ import annotations

import json
from pathlib import Path

EMA = 0.2
MAX_SAMPLES = 60
MIN_N = 3
MAX_ERR_PX = 80.0
MAX_OFFSET_PX = 120.0


class AimOffsetLearner:
    """按海的方向（ocean_side）分别学习落点系统偏差。"""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._data: dict[str, dict[str, float]] = {}
        if path is not None and path.is_file():
            try:
                self._data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                self._data = {}

    def offset(self, side: str) -> tuple[float, float]:
        st = self._data.get(str(side)) or {}
        n = float(st.get("n", 0))
        if n < MIN_N:
            return 0.0, 0.0
        ox = max(-MAX_OFFSET_PX, min(MAX_OFFSET_PX, float(st.get("ox", 0.0))))
        oy = max(-MAX_OFFSET_PX, min(MAX_OFFSET_PX, float(st.get("oy", 0.0))))
        return ox, oy

    def update(self, side: str, err_x: float, err_y: float) -> dict:
        if abs(err_x) > MAX_ERR_PX or abs(err_y) > MAX_ERR_PX:
            return {}
        key = str(side)
        st = self._data.setdefault(key, {"ox": 0.0, "oy": 0.0, "n": 0.0})
        n = min(float(st.get("n", 0)), MAX_SAMPLES - 1) + 1
        # 补偿方向与误差相反
        st["ox"] = float(st.get("ox", 0.0)) * (1 - EMA) + (-err_x) * EMA
        st["oy"] = float(st.get("oy", 0.0)) * (1 - EMA) + (-err_y) * EMA
        st["n"] = n
        self._save()
        return st

    def _save(self) -> None:
        if self._path is None:
            return
        try:
            self._path.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
