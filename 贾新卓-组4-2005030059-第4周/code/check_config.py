#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week4 任务2：用 yaml.safe_load 读取同一场地的两份配置并逐项校验。

用法:
    python3 code/check_config.py            # 默认检查 site_a
    python3 code/check_config.py <场地目录>  # 检查指定目录（原配置或错误副本）
"""
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check_dir(site_dir):
    results = []

    def add(item, ok, detail):
        results.append((item, ok, detail))

    site_path = site_dir / "site.yaml"
    wp_path = site_dir / "waypoints.yaml"

    # 1. 解析
    try:
        with open(site_path, encoding="utf-8") as f:
            site = yaml.safe_load(f)
        with open(wp_path, encoding="utf-8") as f:
            wp = yaml.safe_load(f)
        add("YAML 解析", True, "两份配置均能被 yaml.safe_load 解析")
    except Exception as e:
        add("YAML 解析", False, "解析失败: %s" % e)
        return results

    if not isinstance(site, dict) or not isinstance(wp, dict):
        add("顶层结构", False, "site.yaml / waypoints.yaml 顶层应为映射")
        return results
    add("顶层结构", True, "两份配置顶层均为映射")

    # 2. 地图标识
    map_id = site.get("map_id")
    ok = isinstance(map_id, str) and map_id.strip() != "" and map_id == site_dir.name
    add("地图标识", ok, "map_id=%r，目录名=%r" % (map_id, site_dir.name))

    # 3. 参考系
    frame = wp.get("frame")
    add("参考系", frame == "map", "frame=%r，要求为 'map'" % (frame,))

    # 4. 单点列表
    pts = wp.get("points")
    ok = isinstance(pts, list) and len(pts) == 1 and isinstance(pts[0], dict)
    add("单点列表", ok, "points 类型=%s，长度=%s" % (type(pts).__name__, len(pts) if isinstance(pts, list) else "N/A"))
    if not ok:
        return results
    p = pts[0]

    # 5. 必填字段
    need_point = ["name", "x", "y", "yaw"]
    miss = [k for k in need_point if k not in p]
    need_site = ["map_id", "bounds", "device"]
    miss_site = [k for k in need_site if k not in site]
    add("必填字段", not miss and not miss_site,
        "waypoints 缺: %s；site 缺: %s" % (miss or "无", miss_site or "无"))
    if miss:
        return results

    # 6. name 非空
    name = p.get("name")
    add("名称非空", isinstance(name, str) and name.strip() != "", "name=%r" % (name,))

    # 7. 有限数值
    bounds = site.get("bounds") if isinstance(site.get("bounds"), dict) else {}
    device = site.get("device") if isinstance(site.get("device"), dict) else {}
    vals = {"point.x": p.get("x"), "point.y": p.get("y"), "point.yaw": p.get("yaw"),
            "device.x": device.get("x"), "device.y": device.get("y")}
    for k in ("xmin", "xmax", "ymin", "ymax"):
        vals["bounds.%s" % k] = bounds.get(k)
    bad = [k for k, v in vals.items() if not is_num(v)]
    add("有限数值", not bad, "非有限或缺失: %s" % (bad or "无"))

    if "bounds" not in site or "device" not in site:
        return results

    # 8. 边界顺序
    b = bounds
    try:
        ok = b["xmin"] < b["xmax"] and b["ymin"] < b["ymax"]
        detail = "xmin=%s xmax=%s ymin=%s ymax=%s" % (b["xmin"], b["xmax"], b["ymin"], b["ymax"])
    except Exception as e:
        ok, detail = False, "读取边界失败: %s" % e
    add("边界顺序", ok, detail)

    # 9. 点位在闭区间
    try:
        x, y = float(p["x"]), float(p["y"])
        ok = b["xmin"] <= x <= b["xmax"] and b["ymin"] <= y <= b["ymax"]
        detail = "点 (%.2f, %.2f)，范围 x∈[%s,%s] y∈[%s,%s] -> %s" % (
            x, y, b["xmin"], b["xmax"], b["ymin"], b["ymax"], "在区间内" if ok else "越界")
    except Exception as e:
        ok, detail = False, "判定失败: %s" % e
    add("点位在闭区间", ok, detail)

    # 10. 设备在闭区间（附加）
    try:
        dx_, dy_ = float(device["x"]), float(device["y"])
        ok = b["xmin"] <= dx_ <= b["xmax"] and b["ymin"] <= dy_ <= b["ymax"]
        detail = "设备 (%.2f, %.2f) -> %s" % (dx_, dy_, "在区间内" if ok else "越界")
    except Exception as e:
        ok, detail = False, "判定失败: %s" % e
    add("设备在闭区间（附加）", ok, detail)
    return results


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "site_a")
    site_dir = Path(arg)
    if not site_dir.is_absolute():
        site_dir = (ROOT / site_dir) if (ROOT / site_dir).exists() else (Path.cwd() / site_dir)
    site_dir = site_dir.resolve()

    print("=" * 68)
    print("校验目录: %s" % site_dir)
    print("=" * 68)
    results = check_dir(site_dir)
    for i, (item, ok, detail) in enumerate(results, 1):
        print("[%s] %d. %s" % ("通过" if ok else "失败", i, item))
        print("       %s" % detail)
    failed = [r for r in results if not r[1]]
    print("-" * 68)
    if failed:
        print("结论: 不通过（%d 项未通过）" % len(failed))
        for item, _, _ in failed:
            print("  ✗ %s" % item)
        sys.exit(1)
    print("结论: 通过（%d 项全部通过）" % len(results))


if __name__ == "__main__":
    main()
