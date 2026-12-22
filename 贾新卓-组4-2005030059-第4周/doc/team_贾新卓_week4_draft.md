# Week4 实验报告

> **姓名 / 队名**：贾新卓（第 4 组，学号 2005030059）
>
> **版本**：v1.0 初稿（2026-12-23 周三提交）
>
> **实验环境**：Ubuntu 20.04.6 LTS · Python 3.8.10 · PyYAML 5.3.1 · matplotlib 3.1.2
>
> **GitHub 仓库**：<https://github.com/hncdebaba/work_2005030059>

---

## 1. 本周任务

| 编号 | 任务 | 交付内容 |
|---|---|---|
| 1 | 计算朝向并编写配置 | 带尺寸俯视图、方向计算过程、`waypoints.yaml` & `site.yaml`、生成代码 |
| 2 | 检查格式和停车范围 | 校验程序、原配置、两份错误副本、逐项检查记录 |
| 3 | 输出并反查目标位姿 | 导出代码、`goal_preview.json`、读回图与方向对照 |

---

## 2. 实现过程

### 2.1 场地与选点（俯视图）

自己画了一张俯视图（单位：米），标出地图标识、原点、+x、+y、矩形停车区边界、区内一个停车点和一台设备：

| 项 | 取值 |
|---|---|
| 地图标识 `map_id` | `site_a` |
| 停车区矩形 | x∈[0, 10]，y∈[0, 6] |
| 设备位置 | (2.0, 1.5) |
| 巡检停车点 | (7.5, 4.5)，名称 `parking_a1` |

选点满足任务书要求：Δx = 7.5 − 2.0 = 5.5，Δy = 4.5 − 1.5 = 3.0，**两者都非零且绝对值不相等**。

> **图 1 俯视图（含尺寸标注）**
> ![俯视图](../imgs/01-map-topview.png)

### 2.2 任务 1：朝向计算与配置

0° 指向 +x、逆时针为正，相机朝车头安装，所以设备到停车点的方向就是车头方向：

```
Δx = 7.5 − 2.0 = 5.5
Δy = 4.5 − 1.5 = 3.0
yaw = atan2(3.0, 5.5) = 0.499347 rad = 28.61°
```

> **图 2 方向计算过程（Δx / Δy、角度弧、箭头）**
> ![方向计算](../imgs/02-heading.png)

生成的 `site_a/site.yaml`：

```yaml
map_id: site_a
bounds:
  xmin: 0.0
  xmax: 10.0
  ymin: 0.0
  ymax: 6.0
device:
  x: 2.0
  y: 1.5
```

生成的 `site_a/waypoints.yaml`（顶层 `frame` 为 `map`，`points` 只含一个点，`yaw` 用度记录）：

```yaml
frame: map
points:
- name: parking_a1
  x: 7.5
  y: 4.5
  yaw: 28.61
```

两份文件放在以地图标识命名的同一目录 `site_a/` 下，按所选场地读取。生成代码见 `code/generate.py`。

### 2.3 任务 2：格式与停车范围校验

校验程序 `code/check_config.py` 用 `yaml.safe_load` 读取同一场地的两份配置，逐项检查并把结果写进 `tests/check_records.txt`。范围一律从配置读取，不写死在代码里。

| 序号 | 检查项 | 判定规则 |
|---|---|---|
| 1 | YAML 解析 | 两份文件都能被 `yaml.safe_load` 解析 |
| 2 | 顶层结构 | 两份配置顶层都是映射 |
| 3 | 地图标识 | `map_id` 非空、字符串，且与目录名一致 |
| 4 | 参考系 | `frame == "map"` |
| 5 | 单点列表 | `points` 是列表且长度恰好为 1 |
| 6 | 必填字段 | 点位含 `name,x,y,yaw`；场地含 `map_id,bounds,device` |
| 7 | 名称非空 | `name` 为非空字符串 |
| 8 | 有限数值 | 坐标、yaw、边界、设备坐标均为有限数（排除 NaN/inf） |
| 9 | 边界顺序 | `xmin < xmax` 且 `ymin < ymax` |
| 10 | 点位在闭区间 | `xmin ≤ x ≤ xmax` 且 `ymin ≤ y ≤ ymax` |
| 11 | 设备在闭区间（附加） | 设备坐标同样落在边界内 |

**原配置校验结果**：11 项全部通过，退出码 0。

**两份错误副本**（由 `code/make_bad_cases.py` 从合法原配置复制后修改，放在 `tests/` 下，合法原件 `site_a/` 保留不动）：

| 副本 | 改了什么 | 校验结果 | 具体错误 | 修正办法 |
|---|---|---|---|---|
| `tests/case_missing_field/site_a/` | 删掉 `points[0].yaw` | 不通过：必填字段 1 项失败 | waypoints 缺少必填字段 `yaw` | 补回 `yaw: 28.61`，重新校准 |
| `tests/case_out_of_bounds/site_a/` | 把 `points[0].y` 从 4.5 改成 8.0 | 不通过：点位在闭区间 1 项失败 | 点 (7.5, 8.00) 超出 y 范围 [0, 6.0] | 把 y 改回区间内，如 4.5 |

两份副本都只触发**一项**预期错误，其余检查仍通过，说明校验项彼此独立、能准确定位问题。逐项输出见 `tests/check_records.txt`。

### 2.4 任务 3：目标位姿导出与读回

`code/export_goal.py` 读取通过校验的原配置，按 `name, frame_id, position, orientation` 输出 `goal_preview.json`（z=0，姿态用纯偏航四元数 `(0, 0, sin(θ/2), cos(θ/2))`）：

```json
{
  "name": "parking_a1",
  "frame_id": "map",
  "position": { "x": 7.5, "y": 4.5, "z": 0.0 },
  "orientation": { "x": 0.0, "y": 0.0, "z": 0.247084, "w": 0.968994 }
}
```

读回与反查（记录见 `tests/readback_records.txt`）：

- 位置读回：`(7.50, 4.50, 0.00)`，与配置一致；
- 朝向读回：`yaw = 2·atan2(z, w) = 2·atan2(0.247084, 0.968994) = 28.6101°`；
- 与配置的 `yaw = 28.61°` 相差 `0.00°`（按整圈折算到 [-180°, 180°)），与设备到点位的方向 `28.6105°` 也相差 `-0.00°`，**判定通过**（容差 2°）。

> **图 3 读回方向对照：绿色实线为读回的车头朝向，灰色虚线为设备→点位方向**
> ![读回对照](../imgs/03-goal-readback.png)

**错误朝向副本**：`tests/goal_wrong_yaw.json` 位置不变（仍在停车区内），把 yaw 改成 58.61°（+30°）。位置校验依然通过，但读回后与设备方向相差 `30.00° > 2°`，**复核判定不通过，能发现偏向**。

> **图 4 错误朝向副本复核（红色实线为错误朝向）**
> ![错误朝向复核](../imgs/04-wrong-yaw.png)

### 2.5 一处调整与复测结果

**调整理由**：最开始把停车点候选选在 (5.0, 4.5)，代入 `atan2` 后发现 Δx = Δy = 3.0，**绝对值相等**，不满足任务书“Δx、Δy 都非零且绝对值不相等”的要求（对应 yaw 恰好 45°，方向具有对称歧义）。因此改为 (7.5, 4.5)。

| | 初选 | 调整后 |
|---|---|---|
| 停车点 | (5.0, 4.5) | (7.5, 4.5) |
| Δx / Δy | 3.0 / 3.0 | 5.5 / 3.0 |
| 规则检查 | 不通过（\|Δx\|=\|Δy\|） | 通过 |
| yaw | 45.00° | 28.61° |
| 四元数 (z, w) | (0.382683, 0.923880) | (0.247084, 0.968994) |
| 读回角差 | −0.00° | 0.00° |

复测记录由 `code/design_recheck.py` 生成，见 `tests/adjustment_record.txt`。

### 2.6 运行方法

在项目根目录执行：

```bash
python3 code/generate.py                        # 生成 site_a/ 两份配置 + 图 1、图 2
python3 code/make_bad_cases.py                  # 生成两份错误副本
python3 code/check_config.py site_a             # 校验原配置，期望通过（退出码 0）
python3 code/check_config.py tests/case_missing_field/site_a   # 期望必填字段失败
python3 code/check_config.py tests/case_out_of_bounds/site_a   # 期望越界失败
python3 code/export_goal.py                     # 生成 goal_preview.json + 图 3、图 4 + 读回记录
python3 code/design_recheck.py                  # 选点调整与复测记录
```

图表用 matplotlib 生成，中文用系统里的 `Noto Sans CJK JP` 字体。

---

## 3. 结果展示

| 图 / 文件 | 内容 |
|---|---|
| 图 1 `imgs/01-map-topview.png` | 场地俯视图：原点、+x/+y、10×6 m 停车区、设备、停车点 |
| 图 2 `imgs/02-heading.png` | 朝向计算：Δx/Δy 辅助线、atan2 结果、角度弧与箭头 |
| 图 3 `imgs/03-goal-readback.png` | 读回 yaw 与设备方向对照，角差 0.00° |
| 图 4 `imgs/04-wrong-yaw.png` | 朝向北偏 30° 的副本被检出 |
| `site_a/site.yaml`、`site_a/waypoints.yaml` | 合法原配置 |
| `tests/check_records.txt` | 原配置 + 两份副本的逐项检查记录 |
| `tests/readback_records.txt` | 两个目标文件的读回与角差记录 |
| `tests/adjustment_record.txt` | 选点调整与复测前后结果 |
| `goal_preview.json` | 最终保留的正确目标 |

**与预期的差距**：本任务只要求平面运动，位置取 x、y、z=0，姿态只保留纯偏航；实际车载传感器安装和地图更复杂时，还需要在车上复测。任务书也要求“下周使用同一目标，上车前重新实测”，最终目标以 `goal_preview.json` 为准。

---

## 4. 感悟心得

这周最关键的体会是“**范围和规则都要从配置里读**”。校验脚本一开始把边界写死也能跑，但对另一个场地就失效了；改成从 `site.yaml` 读 bounds 之后，错误副本只改一个 y 值就能触发越界，检查项也干净。

第二个体会是 `atan2` 的象限问题。直接用 `atan(slope)` 只能得到 −90°~90° 的范围，换成 `atan2(Δy, Δx)` 才能覆盖四个象限，后面做导航时朝向判断才不会错一半。

第三，四元数和偏航的来回换算是这次的重点：写的时候按 `(0,0,sin(θ/2),cos(θ/2))` 生成，读的时候用 `2·atan2(z,w)` 还原，两者能对上才算闭环。错误朝向副本“位置合法但朝向错 30°”能被发现，说明反查这一步确实有必要。
