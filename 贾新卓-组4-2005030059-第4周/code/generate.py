#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week4 任务1：计算车头朝向，生成 site.yaml / waypoints.yaml，并画出俯视图与方向图。"""
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc
import yaml

ROOT = Path(__file__).resolve().parent.parent
MAP_ID = "site_a"
BOUNDS = {"xmin": 0.0, "xmax": 10.0, "ymin": 0.0, "ymax": 6.0}
DEVICE = {"x": 2.0, "y": 1.5}
POINT = {"name": "parking_a1", "x": 7.5, "y": 4.5}

NAVY = "#1F3B57"
BLUE = "#2E75B6"
RED = "#C0392B"
GREEN = "#2E7D32"

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def heading_deg(dx, dy):
    """0° 指向 +x，逆时针为正。"""
    return math.degrees(math.atan2(dy, dx))


def design_check(dx, dy):
    """任务书要求：Δx、Δy 均非零且绝对值不相等。"""
    ok = dx != 0 and dy != 0 and abs(dx) != abs(dy)
    print("方向分量检查: Δx=%.1f, Δy=%.1f, 均非零且 |Δx|≠|Δy| -> %s" % (dx, dy, "通过" if ok else "不通过"))
    if not ok:
        raise SystemExit("选点不符合要求")
    return ok


def write_configs():
    site_dir = ROOT / MAP_ID
    site_dir.mkdir(exist_ok=True)
    site = {"map_id": MAP_ID, "bounds": BOUNDS, "device": DEVICE}
    with open(site_dir / "site.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(site, f, sort_keys=False, allow_unicode=True, default_flow_style=False)

    dx = POINT["x"] - DEVICE["x"]
    dy = POINT["y"] - DEVICE["y"]
    design_check(dx, dy)
    yaw = heading_deg(dx, dy)
    wp = {"frame": "map", "points": [{"name": POINT["name"], "x": POINT["x"], "y": POINT["y"], "yaw": round(yaw, 2)}]}
    with open(site_dir / "waypoints.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(wp, f, sort_keys=False, allow_unicode=True, default_flow_style=False)

    print("Δx = %.1f - %.1f = %.1f" % (POINT["x"], DEVICE["x"], dx))
    print("Δy = %.1f - %.1f = %.1f" % (POINT["y"], DEVICE["y"], dy))
    print("yaw = atan2(%.1f, %.1f) = %.6f rad = %.4f°" % (dy, dx, math.atan2(dy, dx), yaw))
    return yaw


def base_map(ax, title):
    b = BOUNDS
    ax.add_patch(Rectangle((b["xmin"], b["ymin"]), b["xmax"] - b["xmin"], b["ymax"] - b["ymin"],
                           fill=True, facecolor="#F4F8FC", edgecolor=NAVY, linewidth=2.0, zorder=1))
    ax.set_xlim(b["xmin"] - 1.8, b["xmax"] + 1.4)
    ax.set_ylim(b["ymin"] - 1.5, b["ymax"] + 1.3)
    ax.set_aspect("equal")
    ax.set_xticks(range(int(b["xmin"]), int(b["xmax"]) + 1))
    ax.set_yticks(range(int(b["ymin"]), int(b["ymax"]) + 1))
    ax.grid(True, linestyle=":", color="#BFC9D4", linewidth=0.7, zorder=0)
    ax.set_xlabel("x / m", fontsize=10)
    ax.set_ylabel("y / m", fontsize=10)
    ax.set_title(title, fontsize=13, color=NAVY, pad=12)

    # 原点 +x / +y
    ax.plot([0], [0], marker="o", color="black", markersize=6, zorder=6)
    ax.annotate("", xy=(1.4, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="black", lw=1.6), zorder=6)
    ax.annotate("", xy=(0, 1.4), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color="black", lw=1.6), zorder=6)
    ax.text(1.45, 0.15, "+x（0°）", fontsize=9)
    ax.text(0.1, 1.42, "+y", fontsize=9)
    ax.text(-0.15, -0.5, "原点 (0, 0)", fontsize=8.5, ha="center")

    # 尺寸标注
    ax.annotate("", xy=(10, -0.8), xytext=(0, -0.8), arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.2))
    ax.text(5, -1.12, "宽 10.0 m（xmin=0, xmax=10）", ha="center", fontsize=9, color="#333333")
    ax.annotate("", xy=(-1.0, 6), xytext=(-1.0, 0), arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.2))
    ax.text(-1.35, 3, "高 6.0 m（ymin=0, ymax=6）", va="center", rotation=90, fontsize=9, color="#333333")

    # 设备与停车点
    ax.plot([DEVICE["x"]], [DEVICE["y"]], marker="^", color=RED, markersize=11, zorder=7, label="设备 (2.0, 1.5)")
    ax.plot([POINT["x"]], [POINT["y"]], marker="*", color=GREEN, markersize=15, zorder=7, label="停车点 parking_a1 (7.5, 4.5)")
    ax.annotate("设备 (2.0, 1.5)", xy=(DEVICE["x"], DEVICE["y"]), xytext=(DEVICE["x"] + 0.25, DEVICE["y"] - 0.55),
                fontsize=9, color=RED)
    ax.annotate("停车点 parking_a1\n(7.5, 4.5)", xy=(POINT["x"], POINT["y"]), xytext=(POINT["x"] - 1.9, POINT["y"] + 0.35),
                fontsize=9, color=GREEN)
    ax.legend(loc="lower right", fontsize=8, framealpha=0.95)
    ax.text(0.15, 5.72, "地图标识: %s" % MAP_ID, fontsize=10, color=NAVY, fontweight="bold")


def draw_topview():
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    base_map(ax, "Week4 巡检场地俯视图（单位：米）")
    fig.tight_layout()
    out = ROOT / "imgs" / "01-map-topview.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("图已保存:", out)


def draw_heading(yaw):
    fig, ax = plt.subplots(figsize=(9.5, 6.2))
    base_map(ax, "车头朝向计算：atan2(Δy, Δx)")
    dx = POINT["x"] - DEVICE["x"]
    dy = POINT["y"] - DEVICE["y"]

    # Δx / Δy 辅助线
    ax.plot([DEVICE["x"], POINT["x"]], [DEVICE["y"], DEVICE["y"]], linestyle="--", color="#888888", lw=1.2)
    ax.plot([POINT["x"], POINT["x"]], [DEVICE["y"], POINT["y"]], linestyle="--", color="#888888", lw=1.2)
    ax.text((DEVICE["x"] + POINT["x"]) / 2, DEVICE["y"] - 0.22, "Δx = 5.5 m", fontsize=9, color="#333333")
    ax.text(POINT["x"] + 0.15, (DEVICE["y"] + POINT["y"]) / 2, "Δy = 3.0 m", fontsize=9, color="#333333", rotation=90, va="center")

    # 设备 -> 停车点 方向箭头
    ax.annotate("", xy=(POINT["x"], POINT["y"]), xytext=(DEVICE["x"], DEVICE["y"]),
                arrowprops=dict(arrowstyle="-|>", color=BLUE, lw=2.6, shrinkA=6, shrinkB=8), zorder=8)

    # +x 参考箭头与角度弧
    ax.annotate("", xy=(DEVICE["x"] + 1.4, DEVICE["y"]), xytext=(DEVICE["x"], DEVICE["y"]),
                arrowprops=dict(arrowstyle="->", color="black", lw=1.4), zorder=8)
    ax.add_patch(Arc((DEVICE["x"], DEVICE["y"]), 2.4, 2.4, angle=0, theta1=0, theta2=yaw, color=RED, lw=1.8, zorder=9))
    ax.text(DEVICE["x"] + 1.25, DEVICE["y"] + 0.28, "yaw = 28.61°", fontsize=10, color=RED, fontweight="bold")

    ax.text(0.2, 3.45,
            "Δx = 7.5 − 2.0 = 5.5\nyaw = atan2(3.0, 5.5)\n      = 0.4993 rad = 28.61°",
            fontsize=9.5, color="#222222", family="DejaVu Sans",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="white", edgecolor="#BBBBBB"))
    fig.tight_layout()
    out = ROOT / "imgs" / "02-heading.png"
    fig.savefig(out, dpi=150)
    plt.close(fig)
    print("图已保存:", out)


if __name__ == "__main__":
    yaw = write_configs()
    draw_topview()
    draw_heading(yaw)
