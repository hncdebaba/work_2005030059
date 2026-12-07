#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 4.3 HelloWorld 节点
import rospy

if __name__ == '__main__':
    rospy.init_node('hello_ros')
    rospy.loginfo('Hello, ROS! (loginfo 输出)')
    print('hello_ros 节点已启动')
