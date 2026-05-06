import unittest
import os
import sqlite3
import shutil
from src.main import ChatApp

class TestHardwareAwareChat(unittest.TestCase):
    def setUp(self):
        self.test_dir = "test_data_hw"
        os.makedirs(self.test_dir, exist_ok=True)
        # Mock environment for hardware detection
        os.environ["DETECTED_CORES"] = "12"
        os.environ["DETECTED_GPU"] = "false"

    def tearDown(self):
        shutil.rmtree(self.test_dir)
        if "DETECTED_CORES" in os.environ: del os.environ["DETECTED_CORES"]
        if "DETECTED_GPU" in os.environ: del os.environ["DETECTED_GPU"]

    def test_thread_calculation(self):
        app = ChatApp()
        # 12 cores * 0.8 = 9.6 -> 9 threads
        self.assertEqual(app.num_threads, 9)
        self.assertFalse(app.gpu_mode)

    def test_gpu_mode_detection(self):
        os.environ["DETECTED_GPU"] = "true"
        app = ChatApp()
        self.assertTrue(app.gpu_mode)

if __name__ == "__main__":
    unittest.main()
