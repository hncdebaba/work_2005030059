# Week2 实验报告

> **姓名 / 队名**：贾新卓（第 4 组，学号 2005030059）
>
> **版本**：v1.0 初版（2026-12-09 周三提交）
>
> **实验环境**：Windows 11 宿主机 · Oracle VirtualBox 7.2.22 · Ubuntu 20.04.6 LTS（4 核 / 16 GB / 150 GB）
>
> **软件版本**：Python 3.8.10 · ROS Noetic（ros-noetic-desktop-full）
>
> **GitHub 仓库**：<https://github.com/hncdebaba/work_2005030059>

---

## 1. 本周任务

| 编号 | 任务 | 交付要求 |
|---|---|---|
| 1 | Linux 基础命令练习 | 创建/移动/删除文件、`grep -rn`、apt 安装、`ps`/`kill` 截图 |
| 2 | Python 基础编程 | `hello.py`、`sum.py`，两组输入输出截图 |
| 3 | ROS1 Noetic 安装验证 | `roscore`、`rosnode list`、环境变量截图 |
| 4 | CATKIN 工作空间与功能包 | 工作空间、`beginner_tutorials`、HelloWorld 节点、talker/listener、`rqt_graph` |
| 5 | Turtlesim 小乌龟 | 键盘控制、`rostopic` 控制、Python 画圆 |
| 附加（选做） | 多乌龟 launch | 两个实例 + 命名空间 + `rqt_graph` |

目标：掌握 Linux 常用命令与 Python 脚本运行方式，完成 ROS Noetic 环境搭建，理解话题通信机制并能用话题控制仿真节点。

---

## 2. 实现过程

### 2.1 环境确认与 ROS 安装

沿用 Week1 的 Ubuntu 20.04 虚拟机，先确认基础环境：

```bash
python3 --version        # Python 3.8.10
df -h /                  # 147G，可用 125G
```

ROS Noetic 安装（使用清华镜像加速）：

```bash
sudo sh -c 'echo "deb http://mirrors.tuna.tsinghua.edu.cn/ros/ubuntu/ focal main" > /etc/apt/sources.list.d/ros-latest.list'
curl -sSL "https://raw.githubusercontent.com/ros/rosdistro/master/ros.asc" | sudo apt-key add -
sudo apt-get update
sudo apt-get install -y ros-noetic-desktop-full
```

安装完成后写入环境变量并验证：

```bash
echo "source /opt/ros/noetic/setup.bash" >> ~/.bashrc
source /opt/ros/noetic/setup.bash
rosversion -d            # noetic
```

### 2.2 任务 1：Linux 基础命令

在 `~/Week2/demo` 下依次练习文件管理、内容检索、软件安装与进程管理。

**文件创建 / 移动 / 删除**：

```bash
mkdir -p linux_demo/sub
echo "hello world" > linux_demo/a.txt
echo "ros noetic" > linux_demo/sub/b.txt
mv linux_demo/a.txt linux_demo/sub/a.txt
ls -lR linux_demo
rm linux_demo/sub/c.txt
```

**`grep -rn` 检索关键字**：

```bash
grep -rn "ros" linux_demo      # 输出：linux_demo/sub/b.txt:1:ros noetic
grep -r  "ros" linux_demo      # 输出：linux_demo/sub/b.txt:ros noetic
```

两行输出对比可以看出：`-r` 表示**递归**子目录搜索，`-n` 表示在结果前显示**行号**。

**apt 安装软件并用 dpkg 验证**：

```bash
sudo apt-get install -y cowsay
dpkg -l | grep cowsay          # ii  cowsay  3.03+dfsg2-7  all  configurable talking cow
cowsay "Hello ROS Noetic"
```

**ps / kill 进程管理**：

```bash
sleep 300 &
ps aux | grep "[s]leep"        # 找到 PID
kill <PID>
ps aux | grep "[s]leep"        # 已无输出，进程已终止
```

> **截图 1**：文件操作与 `grep -rn`
> ![截图1](../imgs/01-task1-file-grep.png)
>
> **截图 2**：`ps` / `kill` 进程管理
> ![截图2](../imgs/02-task1-ps-kill.png)
>
> **截图 3**：`apt` 安装与 `dpkg -l | grep` 验证
> ![截图3](../imgs/03-task1-apt-install.png)

### 2.3 任务 2：Python 基础编程

在 `~/Week2/code/task2` 下新建两个脚本。

`hello.py`：

```python
# -*- coding: utf-8 -*-
print("Hello, Python!")
```

`sum.py`：

```python
# -*- coding: utf-8 -*-
a = int(input("请输入第一个整数："))
b = int(input("请输入第二个整数："))
print("两数之和为：", a + b)
```

运行结果（两组输入）：

| 输入 | 输出 |
|---|---|
| 2、3 | `两数之和为： 5` |
| -2、5 | `两数之和为： 3` |

> **截图 4**：两个脚本的运行命令与输出（含两组输入）
> ![截图4](../imgs/04-task2-python.png)

说明：`input()` 读入的是字符串，必须用 `int()` 转换后才能参与整数加法，否则会变成字符串拼接。

### 2.4 任务 3：ROS 安装验证

```bash
roscore
```

输出中可见 master 启动、`ROS_MASTER_URI=http://localhost:11311`、`started core service [/rosout]`。

另开终端：

```bash
rosnode list        # /rosout
printenv | grep ROS # ROS_DISTRO=noetic, ROS_VERSION=1, ROS_PACKAGE_PATH=..., ROS_ROOT=...
```

> **截图 5**：左 `roscore` 启动，右 `rosnode list` 与环境变量
> ![截图5](../imgs/05-task3-roscore-env.png)

### 2.5 任务 4：CATKIN 工作空间与功能包

**创建工作空间并编译**：

```bash
mkdir -p ~/catkin_ws/src
cd ~/catkin_ws && catkin_make
```

**创建功能包**：

```bash
cd ~/catkin_ws/src
catkin_create_pkg beginner_tutorials rospy std_msgs
```

包内结构：`CMakeLists.txt`、`package.xml`、`scripts/`、`src/`、`launch/`。

**CMakeLists.txt 末尾新增**（让 Python 脚本随包安装）：

```cmake
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)
```

> **截图 6**：工作空间、功能包结构与 `catkin_make` 编译
> ![截图6](../imgs/06-task4-catkin-build.png)

**4.3 HelloWorld 节点** `scripts/hello_ros.py`：

```python
#!/usr/bin/env python3
import rospy

if __name__ == '__main__':
    rospy.init_node('hello_ros')
    rospy.loginfo('Hello, ROS! (loginfo 输出)')
    print('hello_ros 节点已启动')
```

运行：`rosrun beginner_tutorials hello_ros.py`，输出 `[INFO] ... Hello, ROS!`。

> **截图 7**：CMakeLists 新增部分与 HelloWorld 节点运行
> ![截图7](../imgs/07-task4-hello-node.png)

**4.4 发布者与订阅者**：

- `talker.py`：`rospy.Publisher('chatter', String, queue_size=10)` → `rospy.init_node('talker', anonymous=True)` → `rospy.Rate(10)` 循环 `publish`
- `listener.py`：`rospy.Subscriber('chatter', String, callback)` + `rospy.spin()`

三个终端分别运行 `roscore`、`talker.py`、`listener.py`，listener 持续打印 `I heard hello world ...`；`rqt_graph` 中可见 `talker → /chatter → listener`。

> **截图 8**：talker / listener 运行日志与 rqt_graph 通信图
> ![截图8](../imgs/08-task4-talker-listener-rqt.png)

**`anonymous=True` 的作用实验**：把 listener 的 `anonymous=True` 改成 `False`（节点名固定为 `/listener`），先启动第一个，再启动第二个。结果第一个 listener 的日志立刻出现：

```
shutdown request: [/listener] Reason: new node registered with same name
```

即**同名节点注册时，ROS 会强制关闭先启动的那个**；使用 `anonymous=True` 时节点名后会自动加随机后缀，多个 listener 才能共存。

### 2.6 任务 5：Turtlesim 小乌龟

**5.1 键盘控制**：`rosrun turtlesim turtlesim_node` + `rosrun turtlesim turtle_teleop_key`，方向键控制乌龟移动并留下轨迹。

> **截图 9**：键盘控制与 Turtlesim 窗口
> ![截图9](../imgs/09-task5-keyboard.png)

**5.2 查看话题并从终端控制**：

```bash
rostopic list | grep turtle
# /turtle1/cmd_vel   /turtle1/color_sensor   /turtle1/pose
rostopic info /turtle1/cmd_vel
# Type: geometry_msgs/Twist
# Subscribers: /turtlesim
```

发送速度指令：

```bash
rostopic pub -r 2 /turtle1/cmd_vel geometry_msgs/Twist \
  '{linear: {x: 1.0, y: 0.0, z: 0.0}, angular: {x: 0.0, y: 0.0, z: 0.0}}'
```

速度话题完整名称：**`/turtle1/cmd_vel`**，消息类型：**`geometry_msgs/Twist`**。

> **截图 10**：`rostopic list` 与 `rostopic info`
> ![截图10](../imgs/10-task5-topics.png)
>
> **截图 11**：`rostopic pub` 发送前进速度后小乌龟的直线轨迹
> ![截图11](../imgs/11-task5-pub-trajectory.png)

**5.3 Python 控制画圆** `draw_circle.py`：

```python
#!/usr/bin/env python3
import rospy
from geometry_msgs.msg import Twist

def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)
    vel = Twist()
    vel.linear.x = 1.0    # 前进
    vel.angular.z = 1.0   # 转向
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()

if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
```

`linear.x` 与 `angular.z` 同时非零，乌龟一边前进一边转向，轨迹为半径 `r = v/ω = 1` 的圆。

> **截图 12**：Python 节点画出的圆形轨迹
> ![截图12](../imgs/12-task5-circle.png)

### 2.7 附加题：多乌龟 launch 与命名空间

`launch/two_turtles.launch`：

```xml
<launch>
  <group ns="sim1">
    <node pkg="turtlesim" type="turtlesim_node" name="turtlesim" output="screen"/>
  </group>
  <group ns="sim2">
    <node pkg="turtlesim" type="turtlesim_node" name="turtlesim" output="screen"/>
  </group>
</launch>
```

运行 `roslaunch beginner_tutorials two_turtles.launch` 后，`rostopic list` 中可见两套速度话题：

```
/sim1/turtle1/cmd_vel
/sim2/turtle1/cmd_vel
```

分别向 `/sim1/turtle1/cmd_vel` 或 `/sim2/turtle1/cmd_vel` 发布速度，只有对应命名空间下的乌龟移动，说明两个实例彼此独立、可被单独控制。

> **截图 13**：两个实例的命名空间与速度话题
> ![截图13](../imgs/13-bonus-two-turtles.png)

---

## 3. 结果展示

| 截图 | 内容 | 说明 |
|---|---|---|
| 01 | 文件操作 + `grep -rn` | 体现 `-r` 递归与 `-n` 行号 |
| 02 | `ps` / `kill` | 后台进程查杀前后对比 |
| 03 | `apt install` + `dpkg -l` | 软链接证明安装成功 |
| 04 | Python 两个脚本 | `Hello, Python!`、5 与 3 两组结果 |
| 05 | `roscore` + `rosnode list` + 环境变量 | 验证 ROS 安装 |
| 06 | `catkin_make` + 功能包结构 | 工作空间编译成功 |
| 07 | CMakeLists 新增 + HelloWorld 节点 | `catkin_install_python` 生效 |
| 08 | talker / listener / rqt_graph | 话题通信链路可见 |
| 09 | 键盘控制 | 方向键驱动乌龟 |
| 10 | `rostopic list` / `info` | 话题与消息类型确认 |
| 11 | `rostopic pub` 轨迹 | 直线运动 |
| 12 | Python 画圆 | 圆形轨迹 |
| 13 | 双乌龟命名空间 | `/sim1`、`/sim2` 独立控制 |

**与预期的差距**：

1. `rosdep init/update` 依赖 `raw.githubusercontent.com`，在国内网络下不稳定，本次先用系统自带依赖完成（turtlesim 与教程包均为 apt 预装），未影响任务 1–5。
2. 虚拟机无 GPU 直通，`rqt_graph`、Turtlesim 等 Qt 界面能正常显示，但帧率一般，不影响功能验证。
3. 附加题只做到"双实例 + 独立话题控制 + `rqt_graph`"，`rqt_plot` 曲线未单独截图。

---

## 4. 感悟心得

这一周最大的变化是**从"敲命令"到"理解进程与话题"**。任务 1 里 `kill` 之后 `ps` 查不到进程，才真正理解 Linux 里"进程号"的意义；`grep -rn` 的 `-r` 和 `-n` 以前只是记住参数，这次通过两次输出对比才记牢。

ROS 部分最有收获的是 `anonymous=True` 的实验：把参数删掉后再开第二个 listener，第一个立刻收到 `shutdown request ... new node registered with same name` 并退出。这个现象比看文档直观得多——ROS 里**节点名是唯一标识**，同名会被顶掉，匿名后缀才允许多实例共存。同理，`/turtle1/cmd_vel` 这种带命名空间的话题，让多乌龟可以互不干扰地接受控制。

另外也踩了几个坑：rosdep 源在国内不好用、`tmux` 里启动 Qt 程序要显式 `export DISPLAY=:0`、`rostopic pub` 的 YAML 参数引号不能省。这些细节在文档里往往一笔带过，实际动手才会遇到。

下一周计划：把 `rqt_plot` 的曲线补上，并尝试把 talker/listener 改造成自定义消息类型，为后面的自动驾驶项目打基础。


