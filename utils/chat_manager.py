import json
import os
import uuid
from datetime import datetime


class ChatManager:
    """Manages chat storage and persistence."""

    def __init__(self):
        home = os.path.expanduser("~")
        self.chats_file = os.path.join(home, ".edduai_chats.json")
        self.data = self._load()

    def _load(self):
        """Load chats from JSON file."""
        try:
            if os.path.exists(self.chats_file):
                with open(self.chats_file, "r") as f:
                    return json.load(f)
        except Exception:
            pass
        return {"chats": []}

    def _save(self):
        """Save chats to JSON file."""
        with open(self.chats_file, "w") as f:
            json.dump(self.data, f, indent=2)

    def create_chat(self):
        """Create a new chat and return it."""
        chat_id = str(uuid.uuid4())[:8]
        chat = {
            "id": chat_id,
            "title": "New Chat",
            "created_at": datetime.now().isoformat(),
            "messages": [],
        }
        self.data["chats"].insert(0, chat)
        self._save()
        return chat

    def save_message(self, chat_id, role, content):
        """Save a message to a chat."""
        for chat in self.data["chats"]:
            if chat["id"] == chat_id:
                chat["messages"].append({"role": role, "content": content})
                if len(chat["messages"]) == 1 and role == "user":
                    chat["title"] = content[:50] + ("..." if len(content) > 50 else "")
                self._save()
                return

    def get_chat(self, chat_id):
        """Get a chat by ID."""
        for chat in self.data["chats"]:
            if chat["id"] == chat_id:
                return chat
        return None

    def delete_chat(self, chat_id):
        """Delete a chat by ID."""
        self.data["chats"] = [c for c in self.data["chats"] if c["id"] != chat_id]
        self._save()

    def rename_chat(self, chat_id, new_title):
        """Rename a chat by ID."""
        for chat in self.data["chats"]:
            if chat["id"] == chat_id:
                chat["title"] = new_title
                self._save()
                return

    def list_chats(self):
        """Return all chats."""
        return self.data["chats"]

    def export_to_txt(self, chat_id, file_path):
        """Export a chat to a .txt file."""
        chat = self.get_chat(chat_id)
        if not chat:
            return False
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(f"Chat: {chat['title']}\n")
                f.write(f"Created: {chat['created_at']}\n")
                f.write("=" * 50 + "\n\n")
                for msg in chat["messages"]:
                    role = "You" if msg["role"] == "user" else "Eddie AI"
                    f.write(f"{role}:\n{msg['content']}\n\n")
            return True
        except Exception:
            return False
