#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 任务2：订阅 /turtle1/pose，发布 odom -> base_link 动态变换
# 以第一帧的 X、Y 作为平移原点
import rospy
import tf2_ros
from geometry_msgs.msg import TransformStamped
from turtlesim.msg import Pose
from tf.transformations import quaternion_from_euler

origin = None
broadcaster = None


def pose_callback(msg):
    global origin
    if origin is None:
        origin = (msg.x, msg.y)
        rospy.loginfo("原点已锁定: x=%.3f y=%.3f" % origin)
    t = TransformStamped()
    t.header.stamp = rospy.Time.now()
    t.header.frame_id = "odom"
    t.child_frame_id = "base_link"
    t.transform.translation.x = msg.x - origin[0]
    t.transform.translation.y = msg.y - origin[1]
    t.transform.translation.z = 0.0
    q = quaternion_from_euler(0.0, 0.0, msg.theta)
    t.transform.rotation.x = q[0]
    t.transform.rotation.y = q[1]
    t.transform.rotation.z = q[2]
    t.transform.rotation.w = q[3]
    broadcaster.sendTransform(t)


if __name__ == '__main__':
    rospy.init_node('pose_to_tf')
    broadcaster = tf2_ros.TransformBroadcaster()
    rospy.Subscriber('/turtle1/pose', Pose, pose_callback)
    rospy.loginfo("pose_to_tf 已启动: odom -> base_link")
    rospy.spin()
