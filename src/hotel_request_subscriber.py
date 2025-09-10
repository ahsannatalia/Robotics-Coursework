#!/usr/bin/env python
import rospy
from resit_coursework.msg import HotelRequest
from smach import State
from queue import Queue

requests = Queue()

class WaitingForRequest(State):
    def __init__(self):
        State.__init__(self, outcomes=['request_received'], output_keys=['pending_request'])
        rospy.Subscriber("/hotel_request", HotelRequest, self.callback)

    def callback(self, data):
        rospy.loginfo(rospy.get_caller_id() + " Request given: %s for room %s", data.request, data.room)
        requests.put(data)
        rospy.loginfo("Current queue in callback: %s", list(requests.queue))

    def execute(self, userdata):
        rate = rospy.Rate(10)  # 10Hz
        while not rospy.is_shutdown():
            if not requests.empty():
                userdata.pending_request = requests.get()
                rospy.loginfo("Current queue after execute: %s", list(requests.queue))
                return 'request_received'
            rate.sleep()
        return 'request_received'
