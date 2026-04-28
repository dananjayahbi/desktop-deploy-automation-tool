"""Colored status indicator pill widget."""

import customtkinter as ctk
from ..theme import (
    COLOR_SUCCESS, COLOR_WARNING, COLOR_ERROR, COLOR_INFO,
    COLOR_TEXT_MUTED, COLOR_TEXT_PRIMARY, FONT_SMALL,
    PADDING_SM, BORDER_RADIUS_SM,
)


class StatusBadge(ctk.CTkLabel):
    """A small pill-shaped label widget with a colored background."""

    STATUS_COLORS = {
        "success": COLOR_SUCCESS,
        "warning": COLOR_WARNING,
        "error": COLOR_ERROR,
        "info": COLOR_INFO,
        "pending": COLOR_TEXT_MUTED,
        "running": COLOR_WARNING,
        "failed": COLOR_ERROR,
        "completed": COLOR_SUCCESS,
        "cancelled": COLOR_TEXT_MUTED,
    }

    def __init__(self, master, text: str = "", status: str = "pending", **kwargs):
        color = self.STATUS_COLORS.get(status, COLOR_TEXT_MUTED)
        super().__init__(
            master,
            text=text,
            font=FONT_SMALL,
            text_color=COLOR_TEXT_PRIMARY,
            fg_color=color,
            corner_radius=BORDER_RADIUS_SM,
            padx=PADDING_SM,
            pady=2,
            **kwargs,
        )

    def set_status(self, status: str) -> None:
        """Update the badge color based on status."""
        color = self.STATUS_COLORS.get(status, COLOR_TEXT_MUTED)
        self.configure(fg_color=color)