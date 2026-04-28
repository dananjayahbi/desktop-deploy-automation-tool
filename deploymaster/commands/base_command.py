"""Abstract command class with metadata."""

from dataclasses import dataclass, field
from typing import Callable, Optional
from core.session import AppConfig


@dataclass
class CommandMeta:
    """Metadata for a command template."""
    name: str
    description: str
    category: str
    scenarios: list


class CommandTemplate:
    """Wrapper for a command function with metadata."""

    def __init__(self, meta: CommandMeta, func: Callable[[AppConfig], str]):
        self.meta = meta
        self.func = func

    def build(self, app_config: AppConfig) -> str:
        """Build the command string from the app config."""
        return self.func(app_config)


def command(meta: CommandMeta):
    """Decorator to mark a function as a command template."""
    def decorator(func):
        return CommandTemplate(meta=meta, func=func)
    return decorator