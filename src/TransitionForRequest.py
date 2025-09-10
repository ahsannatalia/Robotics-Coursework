#!/usr/bin/env python
from smach import CBState
import rospy
from hotel_request_subscriber import requests


def check_for_new_request_cb(userdata):
    if requests.qsize() >= 1:
        with requests.mutex:
            queue_contents = list(requests.queue)
        rospy.loginfo(f"Queue contents: {queue_contents}")
        rospy.loginfo(f"Completed: {userdata.pending_request}")
        return 'new_request'
    else:
        return 'no_new_request'


def transition_for_request():
    return CBState(
        check_for_new_request_cb,
        outcomes=['new_request', 'no_new_request'],
        input_keys=['pending_request']
    )
