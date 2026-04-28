"""Scrollable terminal-style log panel widget."""

import customtkinter as ctk
from ..theme import (
    COLOR_BG_TERTIARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_ERROR, COLOR_INFO,
    FONT_MONO, PADDING_MD, BORDER_RADIUS_SM,
)


class TerminalOutput(ctk.CTkTextbox):
    """A scrollable terminal-style output panel with color-coded lines."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            font=FONT_MONO,
            fg_color=COLOR_BG_TERTIARY,
            text_color=COLOR_TEXT_PRIMARY,
            corner_radius=BORDER_RADIUS_SM,
            wrap="word",
            **kwargs,
        )

        self.configure(state="disabled")

        # Configure tags for different message types
        self._configure_tags()

    def _configure_tags(self) -> None:
        """Configure text color tags."""
        self.tag_config("default", foreground=COLOR_TEXT_PRIMARY)
        self.tag_config("output", foreground=COLOR_TEXT_PRIMARY)
        self.tag_config("info", foreground=COLOR_INFO)
        self.tag_config("success", foreground=COLOR_SUCCESS)
        self.tag_config("warning", foreground=COLOR_WARNING)
        self.tag_config("error", foreground=COLOR_ERROR)
        self.tag_config("command", foreground=COLOR_INFO)
        self.tag_config("dim", foreground=COLOR_TEXT_SECONDARY)

    def append(self, text: str, tag: str = "default") -> None:
        """
        Append text to the terminal output with the given color tag.
        Tags: default, output, info, success, warning, error, command, dim
        """
        self.configure(state="normal")
        self.insert("end", text + "\n", tag)
        self.configure(state="disabled")
        self.see("end")

    def append_output(self, text: str) -> None:
        """Append plain command output."""
        self.append(text, "output")

    def append_info(self, text: str) -> None:
        """Append an informational message."""
        self.append(text, "info")

    def append_success(self, text: str) -> None:
        """Append a success message."""
        self.append(text, "success")

    def append_warning(self, text: str) -> None:
        """Append a warning message."""
        self.append(text, "warning")

    def append_error(self, text: str) -> None:
        """Append an error message."""
        self.append(text, "error")

    def append_command(self, text: str) -> None:
        """Append a command being executed."""
        self.append(text, "command")

    def clear(self) -> None:
        """Clear all content."""
        self.configure(state="normal")
        self.delete("1.0", "end")
        self.configure(state="disabled")