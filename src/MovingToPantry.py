#!/usr/bin/env python
import rospy
from smach_ros import SimpleActionState
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal

def moving_to_pantry():
    goal = MoveBaseGoal()
    goal.target_pose.header.frame_id = "map"
    goal.target_pose.header.stamp = rospy.Time.now()
    goal.target_pose.pose.position.x = 1.84
    goal.target_pose.pose.position.y = 8.53
    goal.target_pose.pose.orientation.w = 1.0

    return SimpleActionState(
        'move_base',
        MoveBaseAction,
        goal=goal
    )