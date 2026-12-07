#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 5.3 用 Python 控制小乌龟画圆
import rospy
from geometry_msgs.msg import Twist


def draw_circle():
    rospy.init_node('draw_circle', anonymous=True)
    pub = rospy.Publisher('/turtle1/cmd_vel', Twist, queue_size=10)
    rate = rospy.Rate(10)
    vel = Twist()
    vel.linear.x = 1.0   # 前进速度，非零
    vel.angular.z = 1.0  # 转向角速度，非零
    while not rospy.is_shutdown():
        pub.publish(vel)
        rate.sleep()


if __name__ == '__main__':
    try:
        draw_circle()
    except rospy.ROSInterruptException:
        pass
