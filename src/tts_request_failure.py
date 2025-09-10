#!/usr/bin/env python
from smach import CBState
from std_msgs.msg import String
import rospy



def tts_request_failure_cb(userdata):
    tts_pub = rospy.Publisher('/tts/phrase', String, queue_size=10)
    rospy.sleep(1.0)  # ensure pub is connected
    msg = String()
    req = userdata.pending_request
    msg.data = f"Request failed. I could not deliver {req.request} to room {req.room}."
    tts_pub.publish(msg)
    rospy.sleep(2.0)  # allow TTS to finish
    return 'spoken'

def tts_request_fail():
    return CBState(
        tts_request_failure_cb,
        outcomes=['spoken'],
        input_keys=['pending_request']
    )
