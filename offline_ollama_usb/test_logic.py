import unittest
import os
import sqlite3
import shutil
from src.main import ChatApp

class TestOfflineChat(unittest.TestCase):
    def setUp(self):
        # Create a temp directory for testing
        self.test_dir = "test_data"
        os.makedirs(self.test_dir, exist_ok=True)
        # Mock environment
        os.environ["DETECTED_CORES"] = "8"
        os.environ["DETECTED_GPU"] = "false"
        self.app = ChatApp()
        # Override DB path for test
        self.app.db_path = os.path.join(self.test_dir, "test_chat.db")
        self.conn = sqlite3.connect(self.app.db_path)
        cursor = self.conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        self.conn.commit()
        self.app.conn = self.conn

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.test_dir)

    def test_db_operations(self):
        self.app.save_message("user", "Hello world")
        self.app.save_message("assistant", "Hi there")

        history = self.app.load_history()
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[1]["role"], "assistant")

    def test_file_reading(self):
        test_file = os.path.join(self.test_dir, "test.txt")
        with open(test_file, "w") as f:
            f.write("test content")

        content = self.app.read_file_content(test_file)
        self.assertEqual(content, "test content")

if __name__ == "__main__":
    unittest.main()
