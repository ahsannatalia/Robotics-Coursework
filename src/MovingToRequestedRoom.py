#!/usr/bin/env python
import rospy
from smach_ros import SimpleActionState
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal

def move_to_requested_room():
    def room_goal(userdata, goal):
        room = userdata.pending_request.room.upper()
        guest_rooms = {
            'B': [6.02, 8.55],
            'C': [10.62, 8.4],
            'F': [10.65, 2.39]
        }

        if room in guest_rooms:
            x, y = guest_rooms[room]
            goal = MoveBaseGoal()
            goal.target_pose.header.frame_id = "map"
            goal.target_pose.header.stamp = rospy.Time.now()
            goal.target_pose.pose.position.x = x
            goal.target_pose.pose.position.y = y
            goal.target_pose.pose.orientation.w = 1.0
            return goal
        else:
            rospy.logwarn("Unknown room requested!")
            return None

    return SimpleActionState(
        'move_base',
        MoveBaseAction,
        goal_cb=room_goal,
        input_keys=['pending_request']
    )
