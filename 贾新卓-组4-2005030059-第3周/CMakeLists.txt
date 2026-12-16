cmake_minimum_required(VERSION 3.0.2)
project(beginner_tutorials)

## 依赖：rospy/std_msgs + 服务/消息生成
find_package(catkin REQUIRED COMPONENTS
  rospy
  std_msgs
  message_generation
)

## 任务1：声明 AddTwoInts 服务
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

## Python 脚本随包安装
catkin_install_python(PROGRAMS
  scripts/hello_ros.py
  scripts/talker.py
  scripts/listener.py
  scripts/draw_circle.py
  scripts/add_two_ints_server.py
  scripts/add_two_ints_client.py
  DESTINATION ${CATKIN_PACKAGE_BIN_DESTINATION}
)

include_directories(
  ${catkin_INCLUDE_DIRS}
)

