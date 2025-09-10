#!/usr/bin/env python
import math
import rospy
from smach import State
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from geometry_msgs.msg import PoseWithCovarianceStamped
from move_base_msgs.msg import MoveBaseGoal
from sensor_msgs.msg import Image
from resit_coursework.srv import YOLOLastFrame, YOLOLastFrameResponse
from cv_bridge import CvBridge
from yolov4 import Detector
import cv2

class FindingItem(State):
    def __init__(self):
        State.__init__(self, outcomes=['item_found', 'not_found'], input_keys=['pending_request'])
        rospy.loginfo("Finding Item Started")
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        self.client.wait_for_server(rospy.Duration(5.0))
        # Setup YOLO
        self.detector = Detector(
            gpu_id=0,
            config_path='/opt/darknet/cfg/yolov4.cfg',
            weights_path='/opt/darknet/yolov4.weights',
            lib_darknet_path='/opt/darknet/libdarknet.so',
            meta_path='/home/k23080184/ros_ws2/src/resit_coursework/cfg/coco.data'
        )
        self.bridge = CvBridge()
        self.latest_image = None
        self.cam_subs = rospy.Subscriber("/camera/image", Image, self.img_callback)

        self.target_object = None
        self.current_pose = None
        self.pose_sub = rospy.Subscriber('/amcl_pose', PoseWithCovarianceStamped, self.pose_callback)


    def pose_callback(self, msg):
        """Store current robot pose"""
        self.current_pose = msg.pose.pose

    def img_callback(self, msg):
        try:
            self.latest_image = self.bridge.imgmsg_to_cv2(msg, desired_encoding='rgb8')
        except Exception as e:
            rospy.logwarn(f"Image conversion failed: {e}")

    def detect_in_latest_image(self):
        if self.latest_image is not None:
            img_arr = cv2.resize(self.latest_image, (self.detector.network_width(), self.detector.network_height()))
            detections = self.detector.perform_detect(image_path_or_buf=img_arr, show_image=False)
            return detections
        return []

    def check_for_target(self, target_object):
        detections = self.detect_in_latest_image()
        for detection in detections:
            rospy.loginfo(detection)
            if detection.class_name.lower() == target_object:
                return True
        return False

    def execute(self, userdata):
        rospy.loginfo("Going to pantry to find item...")
        rospy.loginfo(userdata.pending_request)
        self.target_object = userdata.pending_request.request.lower()
        rospy.loginfo(f"Searching for: {self.target_object}")

        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        room1 = ([
            [0.85, 7.39],
            [1.04, 9.72],
            [3.17, 8.94]
        ])

        for x, y in room1:
            goal = MoveBaseGoal()
            goal.target_pose.header.frame_id = "map"
            goal.target_pose.pose.position.x = x
            goal.target_pose.pose.position.y = y
            goal.target_pose.pose.orientation.w = 1.0

            rospy.loginfo(f"Moving to: X:{x:.2f}, Y:{y:.2f}")

            rospy.loginfo("Sending search goal to pantry...")
            self.client.send_goal(goal)
            rate = rospy.Rate(5)
            timeout = rospy.Duration(60)
            start_time = rospy.Time.now()

            while not rospy.is_shutdown() and (rospy.Time.now() - start_time) < timeout:
                if self.check_for_target(self.target_object):
                    rospy.loginfo("Target detected while moving!")
                    self.client.cancel_goal()
                    return 'item_found'


                # Check if close enough to waypoint
                if self.current_pose:
                    dist = math.hypot(self.current_pose.position.x - x,
                                      self.current_pose.position.y - y)
                    if dist <= 1.0:  # Within 1m is good enough
                        rospy.loginfo(f"Within range of waypoint (Distance: {dist:.2f}m)")
                        self.client.cancel_goal()
                        break

                rate.sleep()

            if self.check_for_target(self.target_object):
                return 'item_found'

        rospy.logwarn("All search points failed!")
        return 'not_found'

