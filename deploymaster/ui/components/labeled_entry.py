"""Label + Entry field combo widget."""

import customtkinter as ctk
from ..theme import (
    COLOR_BG_TERTIARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_TEXT_MUTED, COLOR_ERROR, COLOR_BORDER, FONT_BODY, FONT_SMALL,
    PADDING_SM, PADDING_MD, BORDER_RADIUS_SM, INPUT_HEIGHT,
)


class LabeledEntry(ctk.CTkFrame):
    """A compound widget with a label above and an input field below."""

    def __init__(
        self,
        master,
        label_text: str = "",
        placeholder_text: str = "",
        default_value: str = "",
        required: bool = False,
        show: str = "",
        width: int = 300,
        **kwargs,
    ):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.required = required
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

        # Entry
        self.entry = ctk.CTkEntry(
            self,
            placeholder_text=placeholder_text,
            width=width,
            height=INPUT_HEIGHT,
            show=show,
            font=FONT_BODY,
        )
        self.entry.pack(fill="x")
        self.entry.insert(0, default_value)

        # Validation label (hidden by default)
        self.error_label = ctk.CTkLabel(
            self,
            text="",
            font=FONT_SMALL,
            text_color=COLOR_ERROR,
            anchor="w",
        )

    def get(self) -> str:
        """Get the current value of the entry field."""
        return self.entry.get().strip()

    def set(self, value: str) -> None:
        """Set the value of the entry field."""
        self.entry.delete(0, "end")
        self.entry.insert(0, value)

    def validate(self) -> bool:
        """Validate the entry. Returns True if valid."""
        if self.required and not self.get():
            self._show_error("This field is required")
            return False
        self._clear_error()
        return True

    def _show_error(self, message: str) -> None:
        """Show validation error."""
        self.entry.configure(border_color=COLOR_ERROR)
        self.error_label.configure(text=message)
        self.error_label.pack(fill="x", padx=2, pady=(2, 0))
        self._valid = False

    def _clear_error(self) -> None:
        """Clear validation error."""
        self.entry.configure(border_color=COLOR_BORDER)
        self.error_label.configure(text="")
        self.error_label.pack_forget()
        self._valid = True

    @property
    def is_valid(self) -> bool:
        return self._valid

    def configure_entry(self, **kwargs):
        """Configure the underlying entry widget."""
        self.entry.configure(**kwargs)