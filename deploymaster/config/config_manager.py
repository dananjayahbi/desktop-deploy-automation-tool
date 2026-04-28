"""Read/write config.json for application settings persistence."""

import os
import json
from typing import Any, Optional, List
from .defaults import get_default_config


class ConfigManager:
    """Manages reading and writing of application configuration."""

    def __init__(self, config_path: str = None):
        if config_path is None:
            # Default to deploymaster/config.json relative to this file
            self.config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "config.json",
            )
        else:
            self.config_path = config_path

        self._config = self._load()

    def _load(self) -> dict:
        """Load configuration from file, falling back to defaults."""
        try:
            if os.path.isfile(self.config_path):
                with open(self.config_path, "r") as f:
                    return {**get_default_config(), **json.load(f)}
        except (json.JSONDecodeError, IOError):
            pass
        return get_default_config()

    def _save(self) -> None:
        """Save current configuration to file."""
        try:
            with open(self.config_path, "w") as f:
                json.dump(self._config, f, indent=2)
        except IOError as e:
            raise IOError(f"Failed to save config: {str(e)}")

    def get(self, key: str, default: Any = None) -> Any:
        """Get a config value by dot-separated key."""
        keys = key.split(".")
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        return value if value is not None else default

    def set(self, key: str, value: Any) -> None:
        """Set a config value by dot-separated key and persist."""
        keys = key.split(".")
        target = self._config
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value
        self._save()

    def get_last_credentials(self) -> dict:
        """Return last-used SSH credential fields."""
        return {
            "host": self.get("ssh.last_host", ""),
            "port": self.get("ssh.last_port", 22),
            "username": self.get("ssh.last_username", "ubuntu"),
            "ppk_path": self.get("ssh.last_ppk_path", ""),
        }

    def save_last_credentials(self, host: str, port: int, username: str, ppk_path: str) -> None:
        """Persist non-sensitive credential fields."""
        self.set("ssh.last_host", host)
        self.set("ssh.last_port", port)
        self.set("ssh.last_username", username)
        self.set("ssh.last_ppk_path", ppk_path)

    def get_app_profiles(self) -> list:
        """Return list of previously used AppConfig profiles."""
        return self.get("app_profiles", [])

    def save_app_profile(self, profile: dict) -> None:
        """Save/update an app profile."""
        profiles = self.get_app_profiles()
        # Update existing or append new
        for i, p in enumerate(profiles):
            if p.get("folder_name") == profile.get("folder_name"):
                profiles[i] = profile
                break
        else:
            profiles.append(profile)
        self.set("app_profiles", profiles)

    def get_ui_settings(self) -> dict:
        """Return UI settings."""
        return {
            "appearance_mode": self.get("ui.appearance_mode", "dark"),
            "window_width": self.get("ui.window_width", 1100),
            "window_height": self.get("ui.window_height", 700),
        }

    def save_ui_settings(self, appearance_mode: str, width: int, height: int) -> None:
        """Persist UI settings."""
        self.set("ui.appearance_mode", appearance_mode)
        self.set("ui.window_width", width)
        self.set("ui.window_height", height)

    def reset_to_defaults(self) -> None:
        """Reset all configuration to defaults."""
        self._config = get_default_config()
        self._save()