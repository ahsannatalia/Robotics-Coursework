#!/usr/bin/env python
import rospy
from smach_ros import SimpleActionState
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal

def no_new_requests():
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "map"
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.pose.position.x = 6.06
    goal.target_pose.pose.position.y = 2.86
    goal.target_pose.pose.orientation.w = 1.0

    return SimpleActionState(
        'move_base',
        MoveBaseAction,
        goal=goal
    )