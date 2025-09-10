#!/usr/bin/env python
from smach_ros import SimpleActionState
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
import rospy

def move_to_front_desk():
    def goal_cb(userdata, goal):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = 1.66
        goal.target_pose.pose.position.y = 3.05
        goal.target_pose.pose.orientation.w = 1.0
        return goal

    return SimpleActionState(
        'move_base',
        MoveBaseAction,
        goal_cb=goal_cb
    )
