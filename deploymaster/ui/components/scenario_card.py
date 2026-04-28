"""Clickable scenario selection card widget."""

import customtkinter as ctk
from ..theme import (
    COLOR_BG_SECONDARY, COLOR_BG_TERTIARY, COLOR_CARD_HOVER,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT,
    FONT_HEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, BORDER_RADIUS_LG, CARD_WIDTH, CARD_HEIGHT,
)


class ScenarioCard(ctk.CTkFrame):
    """A clickable card for scenario selection with hover effect."""

    def __init__(
        self,
        master,
        scenario_id: str,
        title: str,
        description: str,
        icon: str = "",
        command=None,
        width: int = CARD_WIDTH,
        height: int = CARD_HEIGHT,
        **kwargs,
    ):
        super().__init__(
            master,
            width=width,
            height=height,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
            border_width=1,
            border_color=COLOR_BG_TERTIARY,
            cursor="hand2",
            **kwargs,
        )

        self.scenario_id = scenario_id
        self._command = command

        # Prevent propagation issues by binding to the frame
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        # Icon
        self.icon_label = ctk.CTkLabel(
            self,
            text=icon,
            font=(FONT_HEADING[0], 32),
            text_color=COLOR_ACCENT,
        )
        self.icon_label.pack(pady=(PADDING_LG, PADDING_MD))
        self.icon_label.bind("<Button-1>", self._on_click)

        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text=title,
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        self.title_label.pack(padx=PADDING_MD)
        self.title_label.bind("<Button-1>", self._on_click)

        # Description
        self.desc_label = ctk.CTkLabel(
            self,
            text=description,
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
            wraplength=width - PADDING_MD * 2,
        )
        self.desc_label.pack(padx=PADDING_MD, pady=(PADDING_MD, PADDING_LG))
        self.desc_label.bind("<Button-1>", self._on_click)

    def _on_click(self, event=None) -> None:
        """Handle card click."""
        if self._command:
            self._command(self.scenario_id)

    def _on_enter(self, event=None) -> None:
        """Handle mouse enter - lighten background."""
        self.configure(fg_color=COLOR_CARD_HOVER, border_color=COLOR_ACCENT)

    def _on_leave(self, event=None) -> None:
        """Handle mouse leave - restore background."""
        self.configure(fg_color=COLOR_BG_SECONDARY, border_color=COLOR_BG_TERTIARY)