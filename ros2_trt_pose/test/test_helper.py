import numpy as np

from ros2_trt_pose.helper import TRTPose


def test_image_np_to_image_msg_uses_tobytes():
    # Bypass __init__ so the test does not need a full rclpy context.
    node = object.__new__(TRTPose)

    image_np = np.zeros((480, 640, 3), dtype=np.uint8)
    msg = node.image_np_to_image_msg(image_np)

    assert msg.height == 480
    assert msg.width == 640
    assert msg.encoding == 'bgr8'
    assert msg.data == image_np.tobytes()
