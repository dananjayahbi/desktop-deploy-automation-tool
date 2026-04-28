"""Reusable modal confirmation dialog."""

import customtkinter as ctk
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_ACCENT, COLOR_ACCENT_HOVER,
    FONT_HEADING, FONT_BODY, PADDING_LG, PADDING_MD, BORDER_RADIUS_LG,
)


class ConfirmDialog(ctk.CTkToplevel):
    """A modal confirmation dialog with Confirm/Cancel buttons."""

    def __init__(self, master, title: str = "Confirm", message: str = "",
                 confirm_text: str = "Confirm", cancel_text: str = "Cancel",
                 width: int = 400, height: int = 200):
        super().__init__(master)

        self._result = False

        # Window setup
        self.title(title)
        self.geometry(f"{width}x{height}")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_PRIMARY)

        # Make modal
        self.transient(master)
        self.grab_set()

        # Center on parent
        if master:
            x = master.winfo_x() + (master.winfo_width() - width) // 2
            y = master.winfo_y() + (master.winfo_height() - height) // 2
            self.geometry(f"+{x}+{y}")

        # Message
        msg_label = ctk.CTkLabel(
            self,
            text=message,
            font=FONT_BODY,
            text_color=COLOR_TEXT_SECONDARY,
            wraplength=width - PADDING_LG * 2,
        )
        msg_label.pack(padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD), fill="both", expand=True)

        # Buttons
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(padx=PADDING_LG, pady=(0, PADDING_LG), fill="x")

        cancel_btn = ctk.CTkButton(
            button_frame,
            text=cancel_text,
            font=FONT_BODY,
            fg_color=COLOR_BG_SECONDARY,
            hover_color=COLOR_ACCENT_HOVER,
            command=self._cancel,
        )
        cancel_btn.pack(side="right", padx=(PADDING_MD, 0))

        confirm_btn = ctk.CTkButton(
            button_frame,
            text=confirm_text,
            font=FONT_BODY,
            fg_color=COLOR_ACCENT,
            hover_color=COLOR_ACCENT_HOVER,
            command=self._confirm,
        )
        confirm_btn.pack(side="right")

        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._cancel)

        # Wait for result
        self.wait_window()

    def _confirm(self) -> None:
        self._result = True
        self.destroy()

    def _cancel(self) -> None:
        self._result = False
        self.destroy()

    @property
    def result(self) -> bool:
        return self._result