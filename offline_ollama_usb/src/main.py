import ollama
import sqlite3
import os
import sys

# --- Configuration ---
MODEL_NAME = "mistral-nemo"
CONTEXT_WINDOW = 4096
NUM_THREADS = 8  # Optimized for 12 core system
DB_PATH = "data/chat_history.db"

def init_db():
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

def save_message(conn, role, content):
    cursor = conn.cursor()
    cursor.execute('INSERT INTO messages (role, content) VALUES (?, ?)', (role, content))
    conn.commit()

def load_history(conn, limit=20):
    cursor = conn.cursor()
    # Loading last 'limit' messages to stay within context window
    cursor.execute('SELECT role, content FROM messages ORDER BY id DESC LIMIT ?', (limit,))
    rows = cursor.fetchall()
    return [{"role": r, "content": c} for r, c in reversed(rows)]

def read_file_content(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading file: {e}"

def main():
    print(f"--- Offline Ollama Chat ({MODEL_NAME}) ---")
    print("Commands: /file <path> - load a file, /exit - quit, /clear - clear history")

    conn = init_db()

    # Check if Ollama is responsive
    try:
        ollama.list()
    except Exception as e:
        print(f"Error: Could not connect to Ollama. {e}")
        sys.exit(1)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except EOFError:
            break

        if not user_input:
            continue

        if user_input.lower() == "/exit":
            break

        if user_input.lower() == "/clear":
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages")
            conn.commit()
            print("History cleared.")
            continue

        if user_input.startswith("/file "):
            filepath = user_input[6:].strip()
            if os.path.exists(filepath):
                content = read_file_content(filepath)
                user_input = f"Content of file {filepath}:\n\n{content}\n\nUser Question: Please summarize or discuss this file."
                print(f"Loaded file: {filepath}")
            else:
                print(f"File not found: {filepath}")
                continue

        # Save user message
        save_message(conn, "user", user_input)

        # Prepare context
        history = load_history(conn)

        print(f"\n{MODEL_NAME}: ", end="", flush=True)

        full_response = ""
        try:
            # Call Ollama with performance options
            response = ollama.chat(
                model=MODEL_NAME,
                messages=history,
                stream=True,
                options={
                    "num_ctx": CONTEXT_WINDOW,
                    "num_thread": NUM_THREADS,
                }
            )

            for chunk in response:
                content = chunk['message']['content']
                print(content, end="", flush=True)
                full_response += content
            print()

            # Save assistant message
            save_message(conn, "assistant", full_response)

        except Exception as e:
            print(f"\nError during chat: {e}")

if __name__ == "__main__":
    main()
