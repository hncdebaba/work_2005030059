#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 任务1：加法客户端，命令行传入两个整数
import sys
import rospy
from beginner_tutorials.srv import AddTwoInts


def add_two_ints_client(x, y):
    rospy.wait_for_service('add_two_ints')
    try:
        add_two_ints = rospy.ServiceProxy('add_two_ints', AddTwoInts)
        resp = add_two_ints(x, y)
        return resp.sum
    except rospy.ServiceException as e:
        print("Service call failed: %s" % e)


if __name__ == '__main__':
    if len(sys.argv) == 3:
        x = int(sys.argv[1])
        y = int(sys.argv[2])
    else:
        print("用法: add_two_ints_client.py X Y")
        sys.exit(1)
    print("请求: %d + %d" % (x, y))
    print("结果: %d + %d = %d" % (x, y, add_two_ints_client(x, y)))
