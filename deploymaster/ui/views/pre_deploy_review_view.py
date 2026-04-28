"""Pre-deployment summary review view."""

import customtkinter as ctk
from typing import Callable, Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT,
    FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG,
)
from core.session import DeploymentSession


class PreDeployReviewView(ctk.CTkFrame):
    """Read-only summary panel before deployment begins."""

    def __init__(self, master, session: DeploymentSession = None,
                 on_back: Callable = None,
                 on_begin: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.session = session
        self.on_back = on_back
        self.on_begin = on_begin

        self._build_ui()

    def _build_ui(self) -> None:
        # Header
        header = ctk.CTkLabel(
            self,
            text="Review Configuration",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(pady=(PADDING_XL, PADDING_MD))

        subtitle = ctk.CTkLabel(
            self,
            text="Please review all settings before starting the deployment",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(pady=(0, PADDING_LG))

        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
        )
        scroll_frame.pack(padx=PADDING_XL, fill="both", expand=True)

        if not self.session:
            return

        # Scenario info
        self._add_section(scroll_frame, "Deployment Scenario", [
            ("Scenario", self.session.scenario_name),
            ("Scenario ID", self.session.scenario_id),
        ])

        # SSH Credentials
        creds = self.session.credentials
        self._add_section(scroll_frame, "SSH Credentials", [
            ("Server Host", creds.host),
            ("Port", str(creds.port)),
            ("Username", creds.username),
            ("Key File", creds.ppk_path),
            ("Password Set", "Yes" if creds.password else "No"),
        ])

        # App Configuration
        app = self.session.app_config
        items = [
            ("Folder Name", app.folder_name),
            ("App Name", app.app_name),
            ("Server IP / Domain", app.server_ip),
        ]
        if app.pm2_name:
            items.append(("PM2 Name", app.pm2_name))
        if app.wsgi_module:
            items.append(("WSGI Module", app.wsgi_module))
        if app.gunicorn_workers:
            items.append(("Gunicorn Workers", str(app.gunicorn_workers)))
        if app.tar_gz_local_path:
            items.append(("Archive Path", app.tar_gz_local_path))

        self._add_section(scroll_frame, "Application Configuration", items)

        # Steps overview
        if self.session.steps:
            self._add_section(scroll_frame, "Deployment Steps", [
                (f"Step {i + 1}", step.name)
                for i, step in enumerate(self.session.steps)
            ])

        # Navigation buttons
        nav_frame = ctk.CTkFrame(self, fg_color="transparent")
        nav_frame.pack(padx=PADDING_XL, pady=PADDING_LG, fill="x")

        back_btn = ctk.CTkButton(
            nav_frame,
            text="Back",
            font=FONT_BODY,
            width=100,
            fg_color=COLOR_BG_SECONDARY,
            command=lambda: self.on_back() if self.on_back else None,
        )
        back_btn.pack(side="left")

        begin_btn = ctk.CTkButton(
            nav_frame,
            text="Begin Deployment",
            font=FONT_BODY,
            width=180,
            command=lambda: self.on_begin() if self.on_begin else None,
        )
        begin_btn.pack(side="right")

    def _add_section(self, parent, title: str, items: list) -> None:
        """Add a review section with title and key-value pairs."""
        section = ctk.CTkFrame(
            parent,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
        )
        section.pack(fill="x", pady=(0, PADDING_MD))

        section_title = ctk.CTkLabel(
            section,
            text=title,
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        section_title.pack(padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD), anchor="w")

        for label, value in items:
            row = ctk.CTkFrame(section, fg_color="transparent")
            row.pack(fill="x", padx=PADDING_LG, pady=2)

            label_w = ctk.CTkLabel(
                row,
                text=label,
                font=FONT_SMALL,
                text_color=COLOR_TEXT_SECONDARY,
                width=180,
                anchor="w",
            )
            label_w.pack(side="left")

            value_w = ctk.CTkLabel(
                row,
                text=value,
                font=FONT_BODY,
                text_color=COLOR_TEXT_PRIMARY,
                anchor="w",
            )
            value_w.pack(side="left", fill="x", expand=True)

        # Bottom padding
        spacer = ctk.CTkFrame(section, fg_color="transparent", height=PADDING_MD)
        spacer.pack(fill="x")