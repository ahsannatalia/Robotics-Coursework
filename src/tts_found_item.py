#!/usr/bin/env python
import rospy
from smach import CBState
from std_msgs.msg import String

def tts_found_item_cb(userdata):
    pub = rospy.Publisher('/tts/phrase', String, queue_size=10)
    msg = String()
    msg.data = f"I found the {userdata.pending_request.request}!"
    rospy.sleep(1.0)  # Small delay to let publisher connect
    pub.publish(msg)
    return 'spoken'

def tts_found_item():
    return CBState(
        tts_found_item_cb,
        outcomes=['spoken'],
        input_keys=['pending_request']
    )