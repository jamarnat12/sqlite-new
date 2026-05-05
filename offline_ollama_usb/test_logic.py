import unittest
import os
import sqlite3
import shutil
from src.main import init_db, save_message, load_history, read_file_content

class TestOfflineChat(unittest.TestCase):
    def setUp(self):
        # Create a temp directory for testing
        self.test_dir = "test_data"
        os.makedirs(self.test_dir, exist_ok=True)
        # Monkeypatch the DB path in main.py logic (manually for this test)
        self.db_path = os.path.join(self.test_dir, "test_chat.db")

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_db_operations(self):
        # We need to manually point to the test db for the functions
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

        save_message(conn, "user", "Hello world")
        save_message(conn, "assistant", "Hi there")

        history = load_history(conn)
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["role"], "user")
        self.assertEqual(history[1]["role"], "assistant")
        conn.close()

    def test_file_reading(self):
        test_file = os.path.join(self.test_dir, "test.txt")
        with open(test_file, "w") as f:
            f.write("test content")

        content = read_file_content(test_file)
        self.assertEqual(content, "test content")

if __name__ == "__main__":
    unittest.main()
