# Week3 实验报告

> **姓名 / 队名**：贾新卓（第 4 组，学号 2005030059）
>
> **版本**：v1.0 初稿（2026-12-16 周三提交）
>
> **实验环境**：Windows 11 · Oracle VirtualBox 7.2.22 · Ubuntu 20.04.6 LTS · ROS Noetic · Python 3.8.10
>
> **GitHub 仓库**：<https://github.com/hncdebaba/work_2005030059>

---

## 1. 本周任务

| 编号 | 任务 | 交付要求 |
|---|---|---|
| 1 | 编写 Python 服务端和客户端 | `srv/AddTwoInts.srv`、服务端/客户端脚本、修改后的 `package.xml` 与 `CMakeLists.txt` |
| 2 | 构建车体与传感器的三维 TF 树 | `pose_to_tf.py`、静态 TF 启动方式、`frames.pdf` |
| 3 | 在 RViz 中对比参考系 | 两种 `Fixed Frame` 设置下的对比图 |
| 4 | 构建四轮仿真车并录制、回放运动 | 车模 URDF/Xacro、world、`.bag`、Gazebo 截图、RViz 回放截图 |

目标：掌握 ROS 服务调用机制；理解 TF 树的父子关系与动/静态变换；会用 RViz 观察坐标系；会用 Gazebo 建模并用 rosbag 录制、回放数据。

---

## 2. 实现过程

### 2.1 环境与工具检查

沿用 Week2 的 Ubuntu 20.04 + ROS Noetic + catkin 工作空间与 `beginner_tutorials` 功能包。

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
rosversion -d                  # noetic
rospack find beginner_tutorials
```

按任务书检查并补装了缺少的工具：

```bash
sudo apt-get install -y ros-noetic-tf2-tools ros-noetic-teleop-twist-keyboard graphviz
```

已验证：`rviz`、`gazebo_ros`、`gazebo_plugins`、`xacro` 均存在；`dot` 命令可用；Gazebo 空世界能正常启动（约 60 FPS）。

### 2.2 任务 1：编写 Python 服务端和客户端

**服务定义** `srv/AddTwoInts.srv`：

```
int64 a
int64 b
---
int64 sum
```

**修改包依赖与构建配置**：

- `package.xml` 增加 `<build_depend>message_generation</build_depend>` 和 `<exec_depend>message_runtime</exec_depend>`；
- `CMakeLists.txt` 的 `find_package` 加入 `message_generation`，并添加：

```cmake
add_service_files(
  FILES
  AddTwoInts.srv
)
generate_messages(
  DEPENDENCIES
  std_msgs
)
catkin_package(
  CATKIN_DEPENDS message_runtime rospy std_msgs
)
```

**服务端** `scripts/add_two_ints_server.py`：注册 `/add_two_ints` 服务，收到请求后返回 `a + b`，`rospy.spin()` 保持运行。

**客户端** `scripts/add_two_ints_client.py`：`rospy.wait_for_service('add_two_ints')` 等待服务可用，用 `rospy.ServiceProxy` 发送两个整数，打印 `sum`。

**运行结果**：

```
请求: 3 + 5
结果: 3 + 5 = 8

请求: 10 + -4
结果: 10 + -4 = 6
```

> **请求由客户端（add_two_ints_client.py）发出，计算由服务端（add_two_ints_server.py）完成并返回**。
> 服务名：`/add_two_ints`；服务类型：`beginner_tutorials/AddTwoInts`；`rosservice list` 中可见 `/add_two_ints`。

> **截图 1**：服务端、客户端与 roscore 的运行情况
> ![截图1](../imgs/01-task1-service.png)

### 2.3 任务 2：构建车体与传感器的三维 TF 树

**结构**：

```
odom
└── base_link
    ├── laser
    ├── imu_link
    └── camera_link
        └── camera_optical_frame
```

**动态 TF** `scripts/pose_to_tf.py`：订阅 `/turtle1/pose`，以第一帧位姿的 X、Y 作为平移原点，按当前 ROS 时间戳发布 `odom → base_link`（z=0，旋转只取偏航角 θ）。

**静态 TF** 用 `tf2_ros/static_transform_publisher` 启动，参数（x y z yaw pitch roll）：

| 父坐标系 | 子坐标系 | x | y | z | rpy |
|---|---|---|---|---|---|
| base_link | laser | 0.15 | 0 | 0.25 | 0 0 0 |
| base_link | imu_link | 0 | 0 | 0.10 | 0 0 0 |
| base_link | camera_link | 0.20 | 0 | 0.30 | 0 0 0 |
| camera_link | camera_optical_frame | 0 | 0 | 0 | -1.5708 0 -1.5708 |

按 REP 103：`camera_link` 的 x 向前、y 向左、z 向上；光学坐标系 `camera_optical_frame` 为 **x 向右、y 向下、z 向前**，因此相对 `camera_link` 旋转 yaw=-90°、roll=-90°。

**核对结果**（移动小乌龟后 `tf_echo`）：

```
$ rosrun tf tf_echo odom base_link
- Translation: [-1.821, 2.845, 0.000]
- Rotation: in RPY (degree) [0.000, 0.000, -115.232]

$ rosrun tf tf_echo base_link camera_optical_frame
- Translation: [0.200, 0.000, 0.300]
- Rotation: in RPY (degree) [-90.000, -0.000, -90.000]
```

`view_frames.py` 生成的 `frames.pdf` 显示：每个子坐标系只有一个父坐标系，三条分支均连通。

> **截图 2**：两个 `tf_echo` 的输出与 `frames.pdf` 生成
> ![截图2](../imgs/02-task2-tf-echo.png)
>
> **截图 3**：`frames.pdf` 中的 TF 树
> ![截图3](../imgs/03-task2-tf-tree.png)

**从 odom 到 camera_optical_frame 经过的坐标系**：`odom → base_link → camera_link → camera_optical_frame`。
车体（base_link）运动时，`odom → base_link` 这一条动态变换随位姿变化；而 `base_link → camera_link` 与 `camera_link → camera_optical_frame` 是静态安装关系，不随运动改变，所以相机相对车体的位姿保持恒定。

### 2.4 任务 3：在 RViz 中对比参考系

使用 `rviz/odom.rviz` 与 `rviz/base_link.rviz` 两份配置，均加载 TF 显示与参考系 Axes，只在 `Global Options → Fixed Frame` 上不同：

- **Fixed Frame = odom**：`odom` 固定在视野原点，车体（base_link）与相机随着小乌龟移动、转动；可以看到 `camera_link` 的坐标轴整体跟着走。
- **Fixed Frame = base_link**：车体固定在原点，相机坐标轴相对于车体保持不动，反而是 `odom` 在动。

> **截图 4**：Fixed Frame = odom
> ![截图4](../imgs/04-task3-rviz-odom.png)
>
> **截图 5**：Fixed Frame = base_link
> ![截图5](../imgs/05-task3-rviz-base-link.png)

两种设置观察的是**同一棵树**，只是观察基准不同：固定 `odom` 时看到的是"运动"，固定 `base_link` 时看到的是"相对车体的安装关系"。相机相对车体的安装关系不变，是因为它是 `static_transform_publisher` 发布的静态变换。

### 2.5 任务 4：构建四轮仿真车并录制、回放运动

**世界文件** `worlds/week3.world`：`ground_plane` + `sun`，ODE 物理步长 0.001。

**车模** `urdf/four_wheel_car.xacro`：车体长方体 0.40×0.30×0.12，四个轮子用 continuous 关节（左右各两个），轮径 0.10、轮距 0.40。驱动插件配置为 `libgazebo_ros_skid_steer_drive.so`：

```xml
<leftFrontJoint>wheel_lf_joint</leftFrontJoint>
<rightFrontJoint>wheel_rf_joint</rightFrontJoint>
<leftRearJoint>wheel_lr_joint</leftRearJoint>
<rightRearJoint>wheel_rr_joint</rightRearJoint>
<wheelSeparation>0.40</wheelSeparation>
<wheelDiameter>0.10</wheelDiameter>
<commandTopic>cmd_vel</commandTopic>
<odometryTopic>odom</odometryTopic>
<broadcastTF>true</broadcastTF>
<odometrySource>1</odometrySource>
```

**启动** `launch/week3_gazebo.launch`：加载 `week3.world`，用 `xacro` 生成 `robot_description`，`robot_state_publisher` 发布 TF，`spawn_model` 生成 `four_wheel_car`。

**键盘控制**：`rosrun teleop_twist_keyboard teleop_twist_keyboard.py`，按 `i` 前进、`j`/`l` 转向、`k` 停车，速度经 `/cmd_vel` 送给插件；插件根据四轮关节计算 `odom` 并发布 `/odom`、`/tf`。

**录制**：

```bash
rosbag record -O bags/week3_motion.bag /cmd_vel /odom /tf /tf_static
```

`rosbag info` 结果：时长 21.4 s，4269 条消息，`/cmd_vel` 28 条、`/odom` 2120 条、`/tf` 2120 条、`/tf_static` 1 条。

**关闭 Gazebo 后回放**：停止 Gazebo/键盘控制，保留 ROS Master；设置 `rosparam set /use_sim_time true`；RViz 中 Fixed Frame 设为 `odom`，添加 TF 和订阅 `/odom` 的 Odometry 显示（Keep 500），再执行 `rosbag play --clock bags/week3_motion.bag`。回放时车体坐标系沿录制轨迹移动，历史里程计形成一条直线加弧线的轨迹。

**三类数据分别保存的信息**：

| 话题 | 保存的信息 | 回放时的作用 |
|---|---|---|
| `/cmd_vel` | 控制指令（Twist：线速度、角速度） | 重现当时的控制输入 |
| `/odom` | 里程计位姿与速度（nav_msgs/Odometry） | 画轨迹、给 RViz 显示 |
| `/tf` | 动态坐标变换（odom→base_link 等） | 还原车体坐标系的运动 |
| `/tf_static` | 静态安装关系（轮子关节等固定变换） | 保证坐标树完整 |

**回放时仿真时钟来自**：bag 里记录的 `/clock` 消息。`rosbag play --clock` 会把记录的时间发布到 `/clock`，配合 `/use_sim_time=true`，RViz 与 TF 按录制时间轴同步。

> **截图 6**：Gazebo 中的四轮车模
> ![截图6](../imgs/06-task4-gazebo-car.png)
>
> **截图 7**：关闭 Gazebo 后在 RViz 中回放的轨迹
> ![截图7](../imgs/07-task4-rviz-playback.png)

### 2.6 遇到的问题与处理

1. **`add_message_files` 用错**：`.srv` 文件应使用 `add_service_files`，否则报 `add_message_files() directory not found: .../msg`。改用 `add_service_files` 并重新 `catkin_make` 后生成 `beginner_tutorials/srv/_AddTwoInts.py`。
2. **package.xml 依赖判断被注释干扰**：注释里已有 `message_runtime` 字样，脚本判断"已存在"导致真实依赖没加上，`catkin_package` 报 `message_runtime must therefore be listed as a run dependency`。重写为干净的 `package.xml` 后通过。
3. **Gazebo 在虚拟机里启动慢**：软件渲染，首次启动约 40 秒，实时因子 0.6–1.0；界面会警告 ROS 1 已 EOL，功能不受影响。
4. **RViz 里 Odometry 协方差巨大**：`/odom` 的协方差矩阵有 1e12 的未用项，默认显示会在视野里画出巨大的椭圆；在 RViz 配置中关闭 Odometry 的 Covariance 显示后正常。
5. **RViz 配置文件格式问题**：手改 `.rviz` 时引入 BOM 或缩进错误会导致配置加载异常，重写完整的 YAML 配置后恢复。
6. **截图时虚拟机自动锁屏**：长时间操作后桌面锁定，解锁（密码 0）后重新启动 RViz 继续截图。

---

## 3. 结果展示

| 截图 | 内容 | 说明 |
|---|---|---|
| 01 | 服务端/客户端/roscore | 3+5=8、10+(-4)=6 |
| 02 | tf_echo 两个查询与 frames.pdf | odom→base_link 随运动变化 |
| 03 | frames.pdf TF 树 | 各分支连通、每子坐标系只有一个父节点 |
| 04 | RViz Fixed Frame = odom | 车体/相机随乌龟运动 |
| 05 | RViz Fixed Frame = base_link | 相机相对车体不变，odom 在动 |
| 06 | Gazebo 四轮车 | 世界 + 车模加载成功 |
| 07 | RViz 回放 | 21.4 s 录制轨迹，直线+弧线 |

**与预期的差距**：

1. 虚拟机无 GPU，Gazebo 采用软件渲染，实时因子低于 1，仿真速度比真实时间慢；
2. 车模外观在 Gazebo 中显示为灰色（URDF 材质未映射到 Gazebo 材质），不影响功能；
3. 键盘控制录到的 `/cmd_vel` 消息数量不多（28 条），但覆盖了直行、转向和停车三种状态；
4. `rqt_plot` 的速度曲线未单独截图（任务书未强制要求）。

---

## 4. 感悟心得

这周第一次把 ROS 的"服务"和"坐标变换"真正用起来。

服务这一块，最容易踩的坑是**构建系统**而不是业务代码：`.srv` 必须用 `add_service_files`，`package.xml` 的依赖少一个，CMake 就报错。跑通之后回看，客户端和服务端各自只做一件事——客户端发请求、服务端算结果，职责很清楚。

TF 部分最有意思的是"参照系"的理解。同一棵树，换一个 Fixed Frame，看起来就是完全不同的画面：固定 `odom` 时看到的是车在动，固定 `base_link` 时看到的是相机不动、`odom` 在动。实验做完才明白，所谓"静态安装关系"就是不随运动变化的变换，这也解释了为什么相机相对车体总是保持不变。

Gazebo 加上 rosbag 之后，体会到了"录制—回放"这套流程的价值：关掉仿真，只靠 rosbag 和 RViz 就能复现整段运动。这为后面做小车定位和导航时排查问题提供了很好的工具——出了问题可以回放现场数据，不用每次重新仿真。
