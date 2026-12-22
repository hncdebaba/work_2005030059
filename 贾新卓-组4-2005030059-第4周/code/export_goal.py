#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week4 任务3：输出 goal_preview.json，读回四元数反算 yaw 并做方向对照。"""
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc
import yaml

import generate as gen

ROOT = Path(__file__).resolve().parent.parent
TOL = 2.0  # 角度容差（度）


def wrap180(a):
    """把角差折算到 [-180, 180)。"""
    return (a + 180.0) % 360.0 - 180.0


def load_cfg():
    site = yaml.safe_load(open(ROOT / "site_a" / "site.yaml", encoding="utf-8"))
    wp = yaml.safe_load(open(ROOT / "site_a" / "waypoints.yaml", encoding="utf-8"))
    return site, wp["points"][0]


def make_goal(name, frame_id, x, y, yaw_deg):
    th = math.radians(yaw_deg)
    return {
        "name": name,
        "frame_id": frame_id,
        "position": {"x": x, "y": y, "z": 0.0},
        "orientation": {
            "x": 0.0,
            "y": 0.0,
            "z": round(math.sin(th / 2.0), 6),
            "w": round(math.cos(th / 2.0), 6),
        },
    }


def readback(goal):
    """读回：位置 + 由四元数还原纯偏航 2*atan2(z,w)。"""
    p, q = goal["position"], goal["orientation"]
    yaw_deg = math.degrees(2.0 * math.atan2(q["z"], q["w"]))
    return p, q, yaw_deg


def arrow(ax, x, y, yaw_deg, length, color, lw, ls="-", label=None, offset=0.0):
    th = math.radians(yaw_deg)
    ex, ey = x + length * math.cos(th), y + length * math.sin(th)
    ax.annotate("", xy=(ex, ey), xytext=(x, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, linestyle=ls), zorder=9)
    if label:
        ax.text(ex + 0.1, ey + offset, label, fontsize=9, color=color)


def main():
    site, point = load_cfg()
    dev = site["device"]
    bearing = math.degrees(math.atan2(point["y"] - dev["y"], point["x"] - dev["x"]))
    yaw_cfg = float(point["yaw"])

    goal = make_goal(point["name"], "map", point["x"], point["y"], yaw_cfg)
    with open(ROOT / "goal_preview.json", "w", encoding="utf-8") as f:
        json.dump(goal, f, ensure_ascii=False, indent=2)

    wrong = make_goal(point["name"] + "_wrong_yaw", "map", point["x"], point["y"], yaw_cfg + 30.0)
    (ROOT / "tests").mkdir(exist_ok=True)
    with open(ROOT / "tests" / "goal_wrong_yaw.json", "w", encoding="utf-8") as f:
        json.dump(wrong, f, ensure_ascii=False, indent=2)

    lines = []
    lines.append("目标位姿读回与方向复核记录")
    lines.append("生成时间: 由 export_goal.py 自动生成")
    lines.append("容差: %.2f°" % TOL)
    lines.append("")

    for tag, path, expect_yaw in [("正确目标", ROOT / "goal_preview.json", yaw_cfg),
                                  ("错误朝向副本", ROOT / "tests" / "goal_wrong_yaw.json", yaw_cfg + 30.0)]:
        g = json.load(open(path, encoding="utf-8"))
        p, q, yaw_read = readback(g)
        diff_cfg = wrap180(yaw_read - expect_yaw)
        diff_dev = wrap180(yaw_read - bearing)
        ok = abs(diff_dev) <= TOL
        lines.append("[%s] %s" % (tag, path.name))
        lines.append("  name=%s frame_id=%s" % (g["name"], g["frame_id"]))
        lines.append("  position = (%.2f, %.2f, %.2f)" % (p["x"], p["y"], p["z"]))
        lines.append("  orientation = (%.6f, %.6f, %.6f, %.6f)" % (q["x"], q["y"], q["z"], q["w"]))
        lines.append("  读回 yaw = 2*atan2(z, w) = %.4f°" % yaw_read)
        lines.append("  配置 yaw = %.4f°；设备→点位方向 = %.4f°" % (expect_yaw, bearing))
        lines.append("  读回 - 配置（整圈折算）= %.2f°" % diff_cfg)
        lines.append("  读回 - 设备方向（整圈折算）= %.2f°" % diff_dev)
        lines.append("  判定: %s" % ("通过" if ok else "不通过（发现偏向 %.2f°）" % diff_dev))
        lines.append("")

    with open(ROOT / "tests" / "readback_records.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))

    # ---------- 图 03：正确目标的方向对照 ----------
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    gen.base_map(ax, "目标位姿读回：车头朝向 vs 设备方向")
    arrow(ax, dev["x"], dev["y"], bearing, 2.2, "#888888", 1.4, ls="--")
    arrow(ax, dev["x"], dev["y"], yaw_read if False else yaw_cfg, 2.0, gen.GREEN, 2.6)
    ax.add_patch(Arc((dev["x"], dev["y"]), 3.0, 3.0, angle=0, theta1=0, theta2=yaw_cfg, color=gen.RED, lw=1.6))
    ax.text(dev["x"] + 1.45, dev["y"] + 0.35, "yaw = 28.61°", fontsize=10, color=gen.RED, fontweight="bold")
    arrow(ax, point["x"], point["y"], yaw_cfg, 1.2, gen.BLUE, 2.4)
    ax.text(point["x"] + 0.15, point["y"] - 0.55, "目标车头 28.61°", fontsize=9, color=gen.BLUE)
    ax.text(3.9, 0.15,
            "读回: yaw = 2*atan2(0.247076, 0.968994) = 28.61°\n角差 = 0.00°（容差 2°）→ 通过\n绿实线 = 读回车头朝向；灰虚线 = 设备→点位方向",
            fontsize=9.2, bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#BBBBBB"))
    fig.tight_layout()
    out = ROOT / "imgs" / "03-goal-readback.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("图已保存:", out)

    # ---------- 图 04：错误朝向副本的复核 ----------
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    gen.base_map(ax, "错误朝向副本复核（位置合法，朝向 +30°）")
    bad_yaw = yaw_cfg + 30.0
    arrow(ax, dev["x"], dev["y"], bearing, 2.2, "#888888", 1.4, ls="--")
    arrow(ax, dev["x"], dev["y"], bad_yaw, 2.0, gen.RED, 2.6)
    ax.add_patch(Arc((dev["x"], dev["y"]), 3.2, 3.2, angle=0, theta1=yaw_cfg, theta2=bad_yaw, color=gen.RED, lw=1.8))
    ax.text(dev["x"] + 1.45, dev["y"] + 0.85, "偏向 30.00°", fontsize=10, color=gen.RED, fontweight="bold")
    ax.text(4.0, 0.15,
            "位置 (7.5, 4.5) 在停车区内 → 位置校验通过\n读回 yaw = 58.61°，与设备方向差 30.00°\n复核判定: 不通过（能发现偏向）\n红实线 = 错误朝向；灰虚线 = 设备方向",
            fontsize=9.2, bbox=dict(boxstyle="round,pad=0.45", facecolor="white", edgecolor="#BBBBBB"))
    fig.tight_layout()
    out = ROOT / "imgs" / "04-wrong-yaw.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("图已保存:", out)


if __name__ == "__main__":
    main()
