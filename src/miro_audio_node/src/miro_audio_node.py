#!/usr/bin/env python3
import ctypes
import os
import queue
import sys
import time
import threading

import librosa

import numpy as np

import rospy

from std_msgs.msg import Int16MultiArray, UInt16MultiArray
from audio_common_msgs.msg import AudioData, AudioInfo


TOPIC_BASE_NAME = "miro"
BUFFER_STUFF_BYTES = 4000
MAX_STREAM_MSG_SIZE = 4096 - 48

GLOBAL_LOCK = threading.Lock()
BUFFER_STATUS = {
    "buffer_space": 0,
    "buffer_total": 0,
}


def get_buffer_status():
    GLOBAL_LOCK.acquire()
    try:
        return (BUFFER_STATUS["buffer_space"], BUFFER_STATUS["buffer_total"])
    finally:
        GLOBAL_LOCK.release()


def stream_callback(msg):
    GLOBAL_LOCK.acquire()
    try:
        BUFFER_STATUS["buffer_space"] = msg.data[0]
        BUFFER_STATUS["buffer_total"] = msg.data[1]
    finally:
        GLOBAL_LOCK.release()


def miro_publisher_thread(queue: queue.Queue, publisher):
    while True:
        data = queue.get()
        data = np.ctypeslib.as_array(data).astype(float)
        data = librosa.resample(data, orig_sr=16000, target_sr=8000)
        data = data.astype(np.int16).tolist()
        counter = 0
        while True:

            buf_s = get_buffer_status()
            if buf_s[1] == 0:
                time.sleep(0.1)
                continue

            buffer_rem = buf_s[1] - buf_s[0]
            n_bytes = BUFFER_STUFF_BYTES - buffer_rem
            n_bytes = max(n_bytes, 0)
            n_bytes = min(n_bytes, MAX_STREAM_MSG_SIZE)

            if n_bytes > 0:
                to_send = data[counter : counter + n_bytes]
                a = Int16MultiArray()
                a.data = to_send
                publisher.publish(a)
                counter += n_bytes
            time.sleep(0.2)

            if counter >= len(data):
                break


def main():
    rospy.init_node(
        "miro_audio_node",
        anonymous=False,
    )

    stream_pub = rospy.Publisher("/miro/control/stream", Int16MultiArray, queue_size=10)

    rospy.Subscriber("/miro/sensors/stream", UInt16MultiArray, stream_callback)

    pub_queue = queue.Queue()
    pub_thread = threading.Thread(
        target=miro_publisher_thread, args=(pub_queue, stream_pub)
    )
    pub_thread.start()

    def audio_callback(msg):
        buf = np.frombuffer(msg.data, dtype=np.int16)
        pub_queue.put(buf)

    rospy.Subscriber("/audio", AudioData, audio_callback)

    rospy.spin()


if __name__ == "__main__":
    try:
        main()
    except rospy.ROSInterruptException:
        pass
