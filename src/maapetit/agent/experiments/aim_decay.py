"""大步→中步→小步衰减：过冲感知的自适应步长。

独立模块，便于单测；接入方式见 docs/experiments/aim-decay.md。
"""

from __future__ import annotations

DAMP = 0.5
OVERSHOOT_PX = 8.0
MIN_COUNTS = 12


def decay_counts(
    ex: float,
    ey: float,
    gain_x: float,
    gain_y: float,
    *,
    prev_sign_x: int | None = None,
    prev_sign_y: int | None = None,
    overshoot_streak_x: int = 0,
    overshoot_streak_y: int = 0,
    max_dx: int = 600,
    max_dy: int = 300,
) -> tuple[int, int, int, int]:
    """计算本步计数。

    返回 (dx, dy, sign_x, sign_y)；调用方把 sign_* 存下来传给下一次调用。
    overshoot_streak_* 为连续过冲次数（0 表示未过冲）。
    """
    sx = 1 if ex >= 0 else -1
    sy = 1 if ey >= 0 else -1

    def _damp(prev: int | None, cur: int, streak: int) -> float:
        if prev is None or prev == cur or abs(ex) < OVERSHOOT_PX:
            return 1.0
        return DAMP ** max(1, streak + 1)

    fx = _damp(prev_sign_x, sx, overshoot_streak_x)
    fy = _damp(prev_sign_y, sy, overshoot_streak_y)
    dx = int(round(ex * gain_x * fx))
    dy = int(round(ey * gain_y * fy))
    if dx == 0 and abs(ex) > OVERSHOOT_PX:
        dx = MIN_COUNTS if ex > 0 else -MIN_COUNTS
    if dy == 0 and abs(ey) > OVERSHOOT_PX:
        dy = MIN_COUNTS if ey > 0 else -MIN_COUNTS
    dx = max(-max_dx, min(max_dx, dx))
    dy = max(-max_dy, min(max_dy, dy))
    return dx, dy, sx, sy
