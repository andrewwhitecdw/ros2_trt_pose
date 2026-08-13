import json
import os
import shutil
import tempfile
import unittest

from ros2_trt_pose.utils import load_params, load_model


class TestUtils(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        pose = {
            "keypoints": ["nose", "left_eye", "right_eye"],
            "skeleton": [[0, 1], [1, 2]],
        }
        self.pose_path = os.path.join(self.tmpdir, "human_pose.json")
        with open(self.pose_path, "w") as f:
            json.dump(pose, f)

    def tearDown(self):
        shutil.rmtree(self.tmpdir)

    def test_load_params_resnet18(self):
        num_parts, num_links, model_weights, _, _ = load_params(
            self.tmpdir, "human_pose.json", "resnet18"
        )
        self.assertEqual(num_parts, 3)
        self.assertEqual(num_links, 2)
        self.assertTrue(
            model_weights.endswith("resnet18_baseline_att_224x224_A_epoch_249.pth")
        )

    def test_load_params_densenet121(self):
        _, _, model_weights, _, _ = load_params(
            self.tmpdir, "human_pose.json", "densenet121"
        )
        self.assertTrue(
            model_weights.endswith("densenet121_baseline_att_256x256_B_epoch_160.pth")
        )

    def test_load_params_invalid_model(self):
        with self.assertRaises(ValueError) as cm:
            load_params(self.tmpdir, "human_pose.json", "unknown_model")
        self.assertIn("Unsupported model_name", str(cm.exception))

    def test_load_model_invalid_model(self):
        with self.assertRaises(ValueError) as cm:
            load_model(self.tmpdir, "unknown_model", 3, 2, "dummy.pth")
        self.assertIn("Unsupported model_name", str(cm.exception))


if __name__ == "__main__":
