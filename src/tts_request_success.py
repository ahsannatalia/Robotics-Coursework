#!/usr/bin/env python
import rospy
from smach import CBState
from std_msgs.msg import String

def tts_request_complete_cb(userdata):
    pub = rospy.Publisher('/tts/phrase', String, queue_size=10)
    msg = String()
    msg.data = f"Request Completed: person has received {userdata.pending_request.request}!"
    rospy.sleep(1.0)  # Small delay to let publisher connect
    pub.publish(msg)
    return 'spoken'

def tts_request_success():
    return CBState(
        tts_request_complete_cb,
        outcomes=['spoken'],
        input_keys=['pending_request']
    )
