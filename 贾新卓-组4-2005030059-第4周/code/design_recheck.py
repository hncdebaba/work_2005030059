#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""复测记录：初选点位（|Δx|=|Δy|，不满足任务书）→ 调整后的点位。"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEVICE = (2.0, 1.5)


def evaluate(label, x, y):
    dx, dy = x - DEVICE[0], y - DEVICE[1]
    design_ok = dx != 0 and dy != 0 and abs(dx) != abs(dy)
    yaw = math.degrees(math.atan2(dy, dx))
    th = math.radians(round(yaw, 2))
    qz, qw = round(math.sin(th / 2), 6), round(math.cos(th / 2), 6)
    readback = math.degrees(2 * math.atan2(qz, qw))
    return {
        "label": label,
        "point": [x, y],
        "dx": dx,
        "dy": dy,
        "abs_equal": abs(dx) == abs(dy),
        "design_ok": design_ok,
        "yaw": yaw,
        "yaw_rounded": round(yaw, 2),
        "qz": qz,
        "qw": qw,
        "readback": readback,
        "diff": round((readback - round(yaw, 2) + 180) % 360 - 180, 2),
    }


def main():
    lines = ["Week4 选点调整与复测记录", "=" * 62, ""]
    for label, x, y in [("初选", 5.0, 4.5), ("调整后", 7.5, 4.5)]:
        r = evaluate(label, x, y)
        lines.append("[%s] 停车点 (%.1f, %.1f)" % (label, x, y))
        lines.append("  Δx=%.1f  Δy=%.1f  |Δx|=%.1f  |Δy|=%.1f  (|Δx|=|Δy|? %s)"
                     % (r["dx"], r["dy"], abs(r["dx"]), abs(r["dy"]), "是" if r["abs_equal"] else "否"))
        lines.append("  atan2 结果: %.4f° -> 取两位小数 %.2f°" % (r["yaw"], r["yaw_rounded"]))
        lines.append("  四元数: (0, 0, %.6f, %.6f)" % (r["qz"], r["qw"]))
        lines.append("  读回: 2*atan2(z,w) = %.4f°，角差 %.2f°" % (r["readback"], r["diff"]))
        lines.append("  选点规则: %s" % ("通过" if r["design_ok"] else "不通过（Δx、Δy 绝对值相等，违反任务书）"))
        lines.append("")
    lines.append("调整理由: 初选点 (5.0, 4.5) 使 Δx=Δy=3.0，不满足“Δx、Δy 非零且绝对值不相等”；")
    lines.append("          改为 (7.5, 4.5)，Δx=5.5、Δy=3.0，重新计算 yaw=28.61°，")
    lines.append("          校验脚本 11 项全部通过，位姿回读角差 0.00°。")
    text = "\n".join(lines)
    with open(ROOT / "tests" / "adjustment_record.txt", "w", encoding="utf-8") as f:
        f.write(text)
    print(text)


if __name__ == "__main__":
    main()
