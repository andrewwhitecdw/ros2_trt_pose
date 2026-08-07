import sys
from unittest.mock import MagicMock


class _DummyNode:
    def __init__(self, *args, **kwargs):
        self._logger = MagicMock()

    def declare_parameter(self, *args, **kwargs):
        pass

    def get_parameter(self, name):
        class _Param:
            _value = '/tmp'
        return _Param()

    def create_subscription(self, *args, **kwargs):
        return MagicMock()

    def create_publisher(self, *args, **kwargs):
        return MagicMock()

    def get_logger(self):
        return self._logger

    def get_clock(self):
        class _Clock:
            def now(self):
                return MagicMock()
        return _Clock()


class _DummyDuration:
    def __init__(self, *args, **kwargs):
        pass

    def to_msg(self):
        return MagicMock()


class _MockArray:
    def __init__(self, values):
        self._values = values

    def __getitem__(self, key):
        v = self._values
        if isinstance(key, tuple):
            for k in key[:-1]:
                v = v[k]
            if key[-1] == slice(None):
                return v
            return v[key[-1]]
        return v[key]


class _RaisingMockArray:
    def __getitem__(self, key):
        raise IndexError('mocked index error')


# Stub out heavy ROS / ML dependencies before importing the node.
sys.modules['rclpy'] = MagicMock()
sys.modules['rclpy.node'] = MagicMock()
sys.modules['rclpy.node'].Node = _DummyNode
sys.modules['rclpy.duration'] = MagicMock()
sys.modules['rclpy.duration'].Duration = _DummyDuration
sys.modules['sensor_msgs.msg'] = MagicMock()
sys.modules['sensor_msgs.msg'].Image = MagicMock()
sys.modules['visualization_msgs.msg'] = MagicMock()
sys.modules['visualization_msgs.msg'].Marker = MagicMock()
sys.modules['geometry_msgs.msg'] = MagicMock()
sys.modules['geometry_msgs.msg'].Point = MagicMock()
sys.modules['pose_msgs.msg'] = MagicMock()
sys.modules['pose_msgs.msg'].BodypartDetection = MagicMock()
sys.modules['pose_msgs.msg'].PersonDetection = MagicMock()
sys.modules['cv2'] = MagicMock()
sys.modules['numpy'] = MagicMock()
sys.modules['math'] = __import__('math')
sys.modules['os'] = __import__('os')

_utils_mock = MagicMock()
_utils_mock.load_params.return_value = (18, 17, '', MagicMock(), MagicMock())
_utils_mock.load_model.return_value = (MagicMock(), 224, 224)
sys.modules['ros2_trt_pose.utils'] = _utils_mock

from ros2_trt_pose.helper import TRTPose


def test_parse_k_publishes_once_per_person():
    node = TRTPose()
    node.counts = [1]
    node.objects = _MockArray([[[0] * 18]])
    node.peaks = _MockArray([[[[0.1, 0.2]]] * 18])
    node.width = 224
    node.height = 224
    node.point_range = 10

    node.parse_k()

    assert node.publish_pose.publish.call_count == 1
    assert node.body_skeleton_pub.publish.call_count == 1
    assert node.body_joints_pub.publish.call_count == 1


def test_parse_k_logs_errors():
    node = TRTPose()
    node.counts = [1]
    node.objects = _RaisingMockArray()
    node.peaks = _MockArray([[[[0.1, 0.2]]] * 18])
    node.width = 224
    node.height = 224
    node.point_range = 10

    node.parse_k()

    assert node.get_logger().error.call_count >= 1
