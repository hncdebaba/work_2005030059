#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Week4 任务2：基于合法原配置生成两份错误副本（缺字段 / 越界）。"""
import copy
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "site_a"
TESTS = ROOT / "tests"


def main():
    site = yaml.safe_load(open(SRC / "site.yaml", encoding="utf-8"))
    wp = yaml.safe_load(open(SRC / "waypoints.yaml", encoding="utf-8"))

    # 清掉上一次运行留下的副本，避免目录里混入旧文件
    for d in (TESTS / "case_missing_field", TESTS / "case_out_of_bounds"):
        if d.exists():
            shutil.rmtree(d)

    # 副本 A：缺少必填字段 yaw
    # 子目录仍叫 site_a，保证“目录名 = map_id”这一项检查不会误报
    d1 = TESTS / "case_missing_field" / "site_a"
    d1.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / "site.yaml", d1 / "site.yaml")
    bad1 = copy.deepcopy(wp)
    bad1["points"][0].pop("yaw", None)
    with open(d1 / "waypoints.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(bad1, f, sort_keys=False, allow_unicode=True)

    # 副本 B：坐标越界（y=8.0 > ymax=6.0）
    d2 = TESTS / "case_out_of_bounds" / "site_a"
    d2.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SRC / "site.yaml", d2 / "site.yaml")
    bad2 = copy.deepcopy(wp)
    bad2["points"][0]["y"] = 8.0
    with open(d2 / "waypoints.yaml", "w", encoding="utf-8") as f:
        yaml.safe_dump(bad2, f, sort_keys=False, allow_unicode=True)

    print("已生成错误副本:")
    print("  %s  (waypoints.points[0] 缺少 yaw)" % d1)
    print("  %s  (waypoints.points[0].y = 8.0，超出 ymax=6.0)" % d2)


if __name__ == "__main__":
    main()
