import json
import os


class SettingsManager:
    """Manages application settings persistence."""

    def __init__(self):
        home = os.path.expanduser("~")
        self.settings_file = os.path.join(home, ".edduai_settings.json")
        self.defaults = {
            "theme": "default",
            "api_key": "",
        }
        self.data = self._load()

    def _load(self):
        """Load settings from JSON file."""
        try:
            if os.path.exists(self.settings_file):
                with open(self.settings_file, "r") as f:
                    loaded = json.load(f)
                    return {**self.defaults, **loaded}
        except Exception:
            pass
        return self.defaults.copy()

    def _save(self):
        """Save settings to JSON file."""
        with open(self.settings_file, "w") as f:
            json.dump(self.data, f, indent=2)

    def get(self, key, default=None):
        """Get a setting value."""
        return self.data.get(key, default)

    def set(self, key, value):
        """Set a setting value and save."""
        self.data[key] = value
        self._save()
