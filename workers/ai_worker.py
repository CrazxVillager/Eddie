import json

import requests
from PyQt6.QtCore import QThread, pyqtSignal

class AIWorker(QThread):
    """Background worker for AI API requests."""

    response_received = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, messages, api_key):
        super().__init__()
        self.messages = messages
        self.api_key = api_key

    def run(self):
        """Send request to AI API and emit response or error."""
        try:
            response = requests.post(
                url="https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "Eddie AI Chat",
                },
                data=json.dumps(
                    {
                        "model": "nvidia/nemotron-3-super-120b-a12b:free",
                        "messages": self.messages,
                    }
                ),
                timeout=60,
            )
            result = response.json()
            if response.status_code != 200:
                error_msg = result.get("error", {}).get("message", "Unknown API error")
                self.error_occurred.emit(f"API Error: {error_msg}")
                return
            ai_text = result["choices"][0]["message"]["content"]
            self.response_received.emit(ai_text)
        except Exception as e:
            self.error_occurred.emit(f"Error: {str(e)}")
