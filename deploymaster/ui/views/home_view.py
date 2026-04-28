"""Scenario selection landing screen."""

import customtkinter as ctk
from typing import Callable, Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY,
    COLOR_ACCENT, FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG,
)
from ..components.scenario_card import ScenarioCard


class HomeView(ctk.CTkFrame):
    """Landing view with scenario selection cards and toolbar."""

    def __init__(self, master, on_scenario_select: Callable = None,
                 on_open_archive: Callable = None,
                 on_view_logs: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.on_scenario_select = on_scenario_select
        self.on_open_archive = on_open_archive
        self.on_view_logs = on_view_logs

        self._build_ui()

    def _build_ui(self) -> None:
        # Toolbar
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(fill="x", padx=PADDING_LG, pady=(PADDING_LG, 0))

        title = ctk.CTkLabel(
            toolbar,
            text="DeployMaster",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        title.pack(side="left")

        # Toolbar buttons
        archive_btn = ctk.CTkButton(
            toolbar,
            text="Open Archive Tool",
            font=FONT_SMALL,
            width=140,
            height=32,
            fg_color=COLOR_ACCENT,
            command=lambda: self.on_open_archive() if self.on_open_archive else None,
        )
        archive_btn.pack(side="right", padx=(PADDING_MD, 0))

        logs_btn = ctk.CTkButton(
            toolbar,
            text="View Logs",
            font=FONT_SMALL,
            width=100,
            height=32,
            fg_color=COLOR_ACCENT,
            command=lambda: self.on_view_logs() if self.on_view_logs else None,
        )
        logs_btn.pack(side="right")

        # Subtitle
        subtitle = ctk.CTkLabel(
            self,
            text="Select a deployment scenario to begin",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(pady=(PADDING_MD, PADDING_XL))

        # Scenario cards grid
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(expand=True, fill="both", padx=PADDING_XL)

        # Row 1
        row1 = ctk.CTkFrame(cards_frame, fg_color="transparent")
        row1.pack(fill="x", pady=(0, PADDING_LG))

        # Scenario 1: Fresh NextJS Deploy
        card1 = ScenarioCard(
            row1,
            scenario_id="nextjs_fresh",
            title="Fresh NextJS Deploy",
            description="Full server provisioning and deployment of a NextJS application from scratch",
            icon="⬡",
            command=self._on_card_click,
        )
        card1.pack(side="left", padx=(0, PADDING_LG))

        # Scenario 2: Fresh Django Deploy
        card2 = ScenarioCard(
            row1,
            scenario_id="django_fresh",
            title="Fresh Django Deploy",
            description="Full server provisioning and deployment of a Django application from scratch",
            icon="⬢",
            command=self._on_card_click,
        )
        card2.pack(side="left")

        # Row 2
        row2 = ctk.CTkFrame(cards_frame, fg_color="transparent")
        row2.pack(fill="x")

        # Scenario 3: NextJS App Update
        card3 = ScenarioCard(
            row2,
            scenario_id="nextjs_update",
            title="NextJS App Update",
            description="Stop PM2, replace application files, reinstall dependencies, and restart",
            icon="↻",
            command=self._on_card_click,
        )
        card3.pack(side="left", padx=(0, PADDING_LG))

        # Scenario 4: Django App Update
        card4 = ScenarioCard(
            row2,
            scenario_id="django_update",
            title="Django App Update",
            description="Stop Gunicorn, replace files, run migrations, and restart services",
            icon="↺",
            command=self._on_card_click,
        )
        card4.pack(side="left")

    def _on_card_click(self, scenario_id: str) -> None:
        """Handle scenario card click."""
        if self.on_scenario_select:
            self.on_scenario_select(scenario_id)