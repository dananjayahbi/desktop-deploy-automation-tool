"""Visual step progress tracker widget."""

import customtkinter as ctk
from typing import List, Optional
from ..theme import (
    COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_ERROR, COLOR_ACCENT,
    FONT_SMALL, FONT_BODY, PADDING_SM, PADDING_MD, BORDER_RADIUS_SM,
)
from core.result import StepStatus


class StepIndicator(ctk.CTkScrollableFrame):
    """A vertical list of step rows with status icons."""

    def __init__(self, master, width: int = 250, **kwargs):
        super().__init__(
            master,
            width=width,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_SM,
            **kwargs,
        )

        self._step_widgets: List[dict] = []
        self._title_label = ctk.CTkLabel(
            self,
            text="Deployment Steps",
            font=FONT_BODY,
            text_color=COLOR_TEXT_PRIMARY,
        )
        self._title_label.pack(padx=PADDING_MD, pady=PADDING_MD, anchor="w")

    def set_steps(self, steps: list) -> None:
        """Set the list of steps and create their UI representations."""
        # Clear existing
        for widget_dict in self._step_widgets:
            for widget in widget_dict.values():
                widget.destroy()
        self._step_widgets.clear()

        for i, step in enumerate(steps):
            frame = ctk.CTkFrame(self, fg_color="transparent")
            frame.pack(fill="x", padx=PADDING_MD, pady=2)

            # Status icon
            icon = ctk.CTkLabel(
                frame,
                text="○",
                width=24,
                font=FONT_BODY,
                text_color=COLOR_TEXT_MUTED,
            )
            icon.pack(side="left", padx=(0, PADDING_SM))

            # Step name
            name_label = ctk.CTkLabel(
                frame,
                text=step.name,
                font=FONT_SMALL,
                text_color=COLOR_TEXT_SECONDARY,
                anchor="w",
            )
            name_label.pack(side="left", fill="x", expand=True)

            self._step_widgets.append({
                "frame": frame,
                "icon": icon,
                "name": name_label,
            })

    def update_step(self, index: int, step) -> None:
        """Update the UI for a specific step."""
        if index < 0 or index >= len(self._step_widgets):
            return

        widgets = self._step_widgets[index]
        icon = widgets["icon"]
        name = widgets["name"]

        # Update icon and colors based on status
        if step.status == StepStatus.PENDING:
            icon.configure(text="○", text_color=COLOR_TEXT_MUTED)
            name.configure(text_color=COLOR_TEXT_SECONDARY)
        elif step.status == StepStatus.RUNNING:
            icon.configure(text="◌", text_color=COLOR_WARNING)
            name.configure(text_color=COLOR_WARNING)
        elif step.status == StepStatus.SUCCESS:
            icon.configure(text="✓", text_color=COLOR_SUCCESS)
            name.configure(text_color=COLOR_TEXT_MUTED)
        elif step.status == StepStatus.FAILED:
            icon.configure(text="✗", text_color=COLOR_ERROR)
            name.configure(text_color=COLOR_ERROR)
        elif step.status == StepStatus.RETRYING:
            icon.configure(text="↻", text_color=COLOR_WARNING)
            name.configure(text_color=COLOR_WARNING)
        elif step.status == StepStatus.PERMANENTLY_FAILED:
            icon.configure(text="✗", text_color=COLOR_ERROR)
            name.configure(text_color=COLOR_ERROR)
        elif step.status == StepStatus.SKIPPED:
            icon.configure(text="—", text_color=COLOR_TEXT_MUTED)
            name.configure(text_color=COLOR_TEXT_MUTED)

        # Scroll to current step
        if step.status == StepStatus.RUNNING or step.status == StepStatus.RETRYING:
            widgets["frame"].see()