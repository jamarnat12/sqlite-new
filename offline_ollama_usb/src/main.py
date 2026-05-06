import ollama
import sqlite3
import os
import sys

# --- Configuration ---
MODEL_NAME = "mistral-nemo"
CONTEXT_WINDOW = 4096

# Get the directory of the script to ensure paths are always relative to it (USB drive)
SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(SCRIPT_DIR, "data", "chat_history.db")

class ChatApp:
    def __init__(self):
        self.gpu_mode = os.environ.get("DETECTED_GPU") == "true"
        self.num_threads = self._calculate_default_threads()
        self.conn = self.init_db()

    def _calculate_default_threads(self):
        cores = int(os.environ.get("DETECTED_CORES", 8))
        if self.gpu_mode:
            return cores # GPU mode might not use this much but let's keep it available
        return max(1, int(cores * 0.8))

    def init_db(self):
        os.makedirs("data", exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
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
        return conn

    def save_message(self, role, content):
        cursor = self.conn.cursor()
        cursor.execute('INSERT INTO messages (role, content) VALUES (?, ?)', (role, content))
        self.conn.commit()

    def load_history(self, limit=20):
        cursor = self.conn.cursor()
        cursor.execute('SELECT role, content FROM messages ORDER BY id DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        return [{"role": r, "content": c} for r, c in reversed(rows)]

    def read_file_content(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            return f"Error reading file: {e}"

    def run(self):
        print(f"--- Offline Ollama Chat ({MODEL_NAME}) ---")
        mode = "GPU (Intel Arc)" if self.gpu_mode else f"CPU ({self.num_threads} threads)"
        print(f"Mode: {mode}")
        print("Commands: /file <path>, /threads <n>, /clear, /exit")

        try:
            ollama.list()
        except Exception as e:
            print(f"Error: Could not connect to Ollama. {e}")
            sys.exit(1)

        while True:
            try:
                user_input = input(f"\nYou [{self.num_threads} thr]: ").strip()
            except EOFError:
                break

            if not user_input:
                continue

            if user_input.lower() == "/exit":
                break

            if user_input.lower() == "/clear":
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM messages")
                self.conn.commit()
                print("History cleared.")
                continue

            if user_input.startswith("/threads "):
                try:
                    new_threads = int(user_input.split()[1])
                    self.num_threads = new_threads
                    print(f"Thread count updated to {self.num_threads}")
                except (IndexError, ValueError):
                    print("Usage: /threads <number>")
                continue

            if user_input.startswith("/file "):
                parts = user_input[6:].strip().split(maxsplit=1)
                if not parts:
                    print("Usage: /file <path> [optional question]")
                    continue

                filepath = parts[0]
                question = parts[1] if len(parts) > 1 else ""

                if os.path.exists(filepath):
                    content = self.read_file_content(filepath)
                    if question:
                        user_input = f"Context from file {filepath}:\n\n{content}\n\nQuestion: {question}"
                    else:
                        # Just load it as context for the next interaction
                        user_input = f"I am loading the content of {filepath} into our conversation context.\n\n{content}\n\n(File loaded. How would you like me to use this information?)"
                    print(f"Loaded file: {filepath}")
                else:
                    print(f"File not found: {filepath}")
                    continue

            # Chat Logic
            self.save_message("user", user_input)
            history = self.load_history()

            print(f"\n{MODEL_NAME}: ", end="", flush=True)
            full_response = ""
            try:
                response = ollama.chat(
                    model=MODEL_NAME,
                    messages=history,
                    stream=True,
                    options={
                        "num_ctx": CONTEXT_WINDOW,
                        "num_thread": self.num_threads,
                    }
                )

                for chunk in response:
                    content = chunk['message']['content']
                    print(content, end="", flush=True)
                    full_response += content
                print()
                self.save_message("assistant", full_response)

            except Exception as e:
                print(f"\nError during chat: {e}")

if __name__ == "__main__":
    app = ChatApp()
    app.run()
