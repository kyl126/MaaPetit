"""先标定：探测鼠标计数 → 浮漂位移的关系，生成标定表。

独立模块，便于单测；接入方式见 docs/experiments/aim-calibrate.md。
"""

from __future__ import annotations

import json
from pathlib import Path

PROBE_COUNTS = (100, 200, 400, 600, 800)
DIRECTIONS = ("up", "down", "left", "right")


def counts_to_px(points: list[tuple[int, float]], counts: int) -> float:
    """在标定点列上做分段线性插值；超出范围按最近两点外推。"""
    pts = sorted(points)
    if not pts:
        return 0.0
    if counts <= pts[0][0]:
        return pts[0][1] * (counts / pts[0][0]) if pts[0][0] else 0.0
    if counts >= pts[-1][0]:
        return pts[-1][1]
    for (c0, p0), (c1, p1) in zip(pts, pts[1:]):
        if c0 <= counts <= c1:
            if c1 == c0:
                return p1
            return p0 + (p1 - p0) * (counts - c0) / (c1 - c0)
    return pts[-1][1]


def px_to_counts(points: list[tuple[int, float]], px: float) -> int:
    """反查：要走 px 像素需要多少鼠标计数。"""
    px = abs(px)
    pts = sorted(points)
    if not pts:
        return 0
    prev_c, prev_p = 0, 0.0
    for c, p in pts:
        if p >= px:
            if p == prev_p:
                return c
            return int(round(prev_c + (c - prev_c) * (px - prev_p) / (p - prev_p)))
        prev_c, prev_p = c, p
    if len(pts) >= 2:
        (c0, p0), (c1, p1) = pts[-2], pts[-1]
        if p1 > p0:
            return int(round(c1 + (px - p1) * (c1 - c0) / (p1 - p0)))
    return pts[-1][0]


class AimCalibration:
    """按方向保存 counts→px 标定点列，并存盘。"""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._data: dict[str, list[list[float]]] = {}
        if path is not None and path.is_file():
            try:
                self._data = json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                self._data = {}

    def add_point(self, direction: str, counts: int, px: float) -> None:
        self._data.setdefault(direction, []).append([int(counts), float(px)])

    def counts_for(self, direction: str, px: float) -> int:
        points = [(int(c), float(p)) for c, p in self._data.get(direction, [])]
        return px_to_counts(points, px)

    def save(self) -> None:
        if self._path is None:
            return
        try:
            self._path.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
