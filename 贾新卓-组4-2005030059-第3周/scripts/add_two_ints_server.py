#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 任务1：加法服务端
import rospy
from beginner_tutorials.srv import AddTwoInts, AddTwoIntsResponse


def handle(req):
    rospy.loginfo("收到请求: %d + %d" % (req.a, req.b))
    return AddTwoIntsResponse(req.a + req.b)


if __name__ == '__main__':
    rospy.init_node('add_two_ints_server')
    s = rospy.Service('add_two_ints', AddTwoInts, handle)
    rospy.loginfo("服务已就绪: /add_two_ints")
    rospy.spin()
