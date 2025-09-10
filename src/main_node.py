#!/usr/bin/env python
import rospy
from resit_coursework.msg import HotelRequest
from hotel_request_subscriber import WaitingForRequest
from TransitionForRequest import transition_for_request
import smach
from tts_request_success import tts_request_success
from MovingToPantry import moving_to_pantry
from FindingItem import FindingItem
from MovingToRequestedRoom import move_to_requested_room
from NoHumanFound import move_to_front_desk
from tts_request_failure import tts_request_fail
from NoNewRequest import no_new_requests
from DeliveringItem import DeliveringItem
from tts_found_item import tts_found_item


def main():
    rospy.init_node("main", anonymous=True)
    sm = smach.StateMachine(outcomes=['finished'])

    with sm:
        smach.StateMachine.add('WAITING_FOR_REQUEST', WaitingForRequest(),
                               transitions={'request_received': 'GO_TO_PANTRY'},
                                remapping = {
                                    'pending_request': 'pending_request'
                                })
        smach.StateMachine.add('GO_TO_PANTRY', moving_to_pantry(),
                               transitions={'succeeded': 'START_LOOKING', 'aborted': 'GO_TO_PANTRY', 'preempted': 'GO_TO_PANTRY'})
        smach.StateMachine.add('START_LOOKING', FindingItem(),
                               transitions={'item_found' : 'TTS_FOUND_ITEM', 'not_found': 'START_LOOKING'},
                                remapping = {
                                    'pending_request': 'pending_request'
                                })
        smach.StateMachine.add('TTS_FOUND_ITEM', tts_found_item(),
                               transitions={'spoken': 'GO_TO_ROOM'},
                               remapping={
                                   'pending_request': 'pending_request'
                               })
        smach.StateMachine.add('GO_TO_ROOM', move_to_requested_room(),
                               transitions={'succeeded': 'DELIVER_ITEM', 'aborted': 'GO_TO_ROOM', 'preempted': 'GO_TO_ROOM'},
                                remapping = {
                                    'pending_request': 'pending_request'
                                })
        smach.StateMachine.add('DELIVER_ITEM', DeliveringItem(),
                               transitions={'human_found': 'TTS_REQUEST_SUCCESS', 'human_not_found': 'RETURN_TO_FRONT_DESK'},
                                remapping = {
                                    'pending_request': 'pending_request'
                                })
        smach.StateMachine.add('TTS_REQUEST_SUCCESS', tts_request_success(),
                               transitions={'spoken': 'NEW_REQUEST'},
                               remapping={
                                   'pending_request': 'pending_request'
                               })
        smach.StateMachine.add('RETURN_TO_FRONT_DESK', move_to_front_desk(),
                               transitions={'succeeded': 'TTS_REQUEST_FAIL', 'aborted': 'RETURN_TO_FRONT_DESK', 'preempted': 'RETURN_TO_FRONT_DESK'})
        smach.StateMachine.add('TTS_REQUEST_FAIL', tts_request_fail(),
                               transitions={'spoken': 'NEW_REQUEST'},
                               remapping={
                                   'pending_request': 'pending_request'
                               })
        smach.StateMachine.add('NEW_REQUEST', transition_for_request(),
                               transitions={'new_request': 'WAITING_FOR_REQUEST', 'no_new_request' : 'GO_TO_LOBBY'},
                                remapping = {
                                    'pending_request': 'pending_request'
                                })
        smach.StateMachine.add('GO_TO_LOBBY', no_new_requests(),
                               transitions={'succeeded': 'WAITING_FOR_REQUEST', 'aborted': 'GO_TO_LOBBY', 'preempted': 'GO_TO_LOBBY'})

        outcome = sm.execute()

if __name__ == '__main__':
    main()
