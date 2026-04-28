"""Default values for all configurable fields."""

# UI defaults
UI_DEFAULTS = {
    "appearance_mode": "dark",
    "window_width": 1100,
    "window_height": 700,
}

# SSH defaults
SSH_DEFAULTS = {
    "last_host": "",
    "last_port": 22,
    "last_username": "ubuntu",
    "last_ppk_path": "",
}

# Archive defaults
ARCHIVE_DEFAULTS = {
    "last_source_dir": "",
    "last_output_dir": "",
    "custom_exclusions_nextjs": [],
    "custom_exclusions_django": [],
}

# App profile defaults
APP_PROFILE_DEFAULTS = {
    "folder_name": "",
    "pm2_name": "",
    "server_ip": "",
    "wsgi_module": "",
    "gunicorn_workers": 3,
    "scenario": "",
}


def get_default_config() -> dict:
    """Return the complete default configuration dictionary."""
    return {
        "ui": dict(UI_DEFAULTS),
        "ssh": dict(SSH_DEFAULTS),
        "app_profiles": [],
        "archive": dict(ARCHIVE_DEFAULTS),
    }