import json
import os

MEMORY_FILE = "data/memory.json"


def load_memory():

    if not os.path.exists(MEMORY_FILE):
        return {}

    with open(MEMORY_FILE, "r") as f:

        try:
            return json.load(f)

        except:
            return {}


def save_memory(memory):

    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)


def add_message(chat_id, role, text):

    memory = load_memory()

    chat_id = str(chat_id)

    if chat_id not in memory:
        memory[chat_id] = []

    memory[chat_id].append({
        "role": role,
        "text": text
    })

    # keep last 20 messages
    memory[chat_id] = memory[chat_id][-20:]

    save_memory(memory)


def get_conversation(chat_id):

    memory = load_memory()

    chat_id = str(chat_id)

    if chat_id not in memory:
        return []

    return memory[chat_id]