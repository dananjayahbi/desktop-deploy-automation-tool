"""Label + Entry + Browse button widget for file/directory selection."""

import os
import customtkinter as ctk
from tkinter import filedialog
from ..theme import (
    COLOR_BG_TERTIARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_ERROR, COLOR_BORDER, COLOR_ACCENT, FONT_BODY, FONT_SMALL,
    PADDING_SM, PADDING_MD, BORDER_RADIUS_SM, INPUT_HEIGHT,
)


class FilePicker(ctk.CTkFrame):
    """A row with a label, a read-only entry, and a Browse button."""

    def __init__(
        self,
        master,
        label_text: str = "",
        required: bool = False,
        file_types: list = None,
        directory_mode: bool = False,
        default_value: str = "",
        width: int = 400,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.required = required
        self.file_types = file_types or [("All Files", "*.*")]
        self.directory_mode = directory_mode
        self._valid = True

        # Label
        label_text_display = f"{label_text} *" if required else label_text
        self.label = ctk.CTkLabel(
            self,
            text=label_text_display,
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
            anchor="w",
        )
        self.label.pack(fill="x", padx=2, pady=(0, 2))

        # Entry row
        entry_frame = ctk.CTkFrame(self, fg_color="transparent")
        entry_frame.pack(fill="x")

        self.entry = ctk.CTkEntry(
            entry_frame,
            width=width,
            height=INPUT_HEIGHT,
            font=FONT_BODY,
            state="normal",
        )
        self.entry.insert(0, default_value)
        self.entry.pack(side="left", fill="x", expand=True)

        self.browse_button = ctk.CTkButton(
            entry_frame,
            text="Browse",
            width=80,
            height=INPUT_HEIGHT,
            font=FONT_BODY,
            command=self._browse,
        )
        self.browse_button.pack(side="right", padx=(PADDING_SM, 0))

        # Error label
        self.error_label = ctk.CTkLabel(
            self,
            text="",
            font=FONT_SMALL,
            text_color=COLOR_ERROR,
            anchor="w",
        )

    def _browse(self) -> None:
        """Open file/directory browser dialog."""
        if self.directory_mode:
            path = filedialog.askdirectory(title="Select Directory")
        else:
            path = filedialog.askopenfilename(
                title="Select File",
                filetypes=self.file_types,
            )
        if path:
            self.set(path)

    def get(self) -> str:
        """Get the selected path."""
        return self.entry.get().strip()

    def set(self, value: str) -> None:
        """Set the path value."""
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def validate(self) -> bool:
        """Validate the picker. Returns True if valid."""
        if self.required and not self.get():
            self._show_error("This field is required")
            return False
        if self.get() and not os.path.exists(self.get()):
            self._show_error("Path does not exist")
            return False
        self._clear_error()
        return True

    def _show_error(self, message: str) -> None:
        self.entry.configure(border_color=COLOR_ERROR)
        self.error_label.configure(text=message)
        self.error_label.pack(fill="x", padx=2, pady=(2, 0))
        self._valid = False

    def _clear_error(self) -> None:
        self.entry.configure(border_color=COLOR_BORDER)
        self.error_label.configure(text="")
        self.error_label.pack_forget()
        self._valid = True

    @property
    def is_valid(self) -> bool:
        return self._valid