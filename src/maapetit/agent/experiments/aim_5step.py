"""五步定位：把瞄准误差按固定 5 步逐次收敛。

独立模块，便于单测；接入方式见 docs/experiments/aim-5step.md。
"""

from __future__ import annotations

STEP_SCHEDULE = (1.0, 0.55, 0.30, 0.15, 0.08)
MAX_ROUNDS = 3
MIN_COUNTS = 12
DONE_PX = 12.0


def five_step_counts(
    ex: float,
    ey: float,
    gain_x: float,
    gain_y: float,
    step_index: int,
    *,
    max_dx: int = 460,
    max_dy: int = 260,
) -> tuple[int, int, bool]:
    """按第 step_index 步（0 起）计算本步应发送的鼠标计数。

    返回 (dx, dy, done)。done=True 表示误差已够小，无需再走。
    """
    if abs(ex) <= DONE_PX and abs(ey) <= DONE_PX:
        return 0, 0, True
    frac = STEP_SCHEDULE[min(step_index, len(STEP_SCHEDULE) - 1)]
    dx = int(round(ex * frac * gain_x))
    dy = int(round(ey * frac * gain_y))
    if dx == 0 and abs(ex) > DONE_PX:
        dx = MIN_COUNTS if ex > 0 else -MIN_COUNTS
    if dy == 0 and abs(ey) > DONE_PX:
        dy = MIN_COUNTS if ey > 0 else -MIN_COUNTS
    dx = max(-max_dx, min(max_dx, dx))
    dy = max(-max_dy, min(max_dy, dy))
    return dx, dy, False
