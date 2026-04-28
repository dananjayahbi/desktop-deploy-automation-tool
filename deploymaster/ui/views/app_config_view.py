"""App-specific settings form view."""

import customtkinter as ctk
from typing import Callable, Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_ACCENT, FONT_HEADING, FONT_SUBHEADING,
    FONT_BODY, FONT_SMALL, PADDING_MD, PADDING_LG, PADDING_XL,
    BORDER_RADIUS_LG,
)
from ..components.labeled_entry import LabeledEntry
from ..components.file_picker import FilePicker
from core.session import AppConfig


class AppConfigView(ctk.CTkFrame):
    """Application-specific configuration form."""

    def __init__(self, master, scenario_id: str = "",
                 on_back: Callable = None,
                 on_continue: Callable = None,
                 last_profiles: list = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.scenario_id = scenario_id
        self.on_back = on_back
        self.on_continue = on_continue
        self.last_profiles = last_profiles or []

        self._build_ui()

    def _build_ui(self) -> None:
        is_nextjs = "nextjs" in self.scenario_id
        is_update = "update" in self.scenario_id

        # Header
        header = ctk.CTkLabel(
            self,
            text="Application Configuration",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(pady=(PADDING_XL, PADDING_MD))

        scenario_name = {
            "nextjs_fresh": "Fresh NextJS Deploy",
            "django_fresh": "Fresh Django Deploy",
            "nextjs_update": "NextJS App Update",
            "django_update": "Django App Update",
        }.get(self.scenario_id, "Deploy")

        subtitle = ctk.CTkLabel(
            self,
            text=f"Configure settings for: {scenario_name}",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(pady=(0, PADDING_LG))

        # Scrollable form
        scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
        )
        scroll_frame.pack(padx=PADDING_XL, fill="both", expand=True)

        form_frame = ctk.CTkFrame(
            scroll_frame,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
        )
        form_frame.pack(fill="x")

        # Application Folder Name
        self.folder_entry = LabeledEntry(
            form_frame,
            label_text="Application Folder Name",
            placeholder_text="e.g., myapp",
            required=True,
            width=400,
        )
        self.folder_entry.pack(padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD), fill="x")

        # Application Name (for display)
        self.app_name_entry = LabeledEntry(
            form_frame,
            label_text="Application Name",
            placeholder_text="e.g., My App",
            required=True,
            width=400,
        )
        self.app_name_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # PM2 Name (NextJS only)
        if is_nextjs:
            self.pm2_name_entry = LabeledEntry(
                form_frame,
                label_text="PM2 Process Name",
                placeholder_text="e.g., myapp",
                required=True,
                width=400,
            )
            self.pm2_name_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # Server IP / Domain for Nginx
        self.server_ip_entry = LabeledEntry(
            form_frame,
            label_text="Server IP / Domain (for Nginx server_name)",
            placeholder_text="e.g., example.com or 192.168.1.100",
            required=True,
            width=400,
        )
        self.server_ip_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # WSGI Module (Django only)
        if "django" in self.scenario_id:
            self.wsgi_entry = LabeledEntry(
                form_frame,
                label_text="WSGI Module Path",
                placeholder_text="e.g., myproject.wsgi:application",
                required=True,
                width=400,
            )
            self.wsgi_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

            self.workers_entry = LabeledEntry(
                form_frame,
                label_text="Gunicorn Workers",
                placeholder_text="3",
                default_value="3",
                required=False,
                width=100,
            )
            self.workers_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), anchor="w")

        # Upload Archive (Fresh Deploy only)
        if not is_update:
            self.archive_picker = FilePicker(
                form_frame,
                label_text="Application Archive (.tar.gz)",
                required=True,
                file_types=[("Tar GZip", "*.tar.gz"), ("All Files", "*.*")],
                width=400,
            )
            self.archive_picker.pack(padx=PADDING_LG, pady=(0, PADDING_LG), fill="x")
        else:
            self.archive_picker = FilePicker(
                form_frame,
                label_text="Application Archive (.tar.gz)",
                required=True,
                file_types=[("Tar GZip", "*.tar.gz"), ("All Files", "*.*")],
                width=400,
            )
            self.archive_picker.pack(padx=PADDING_LG, pady=(0, PADDING_LG), fill="x")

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

        continue_btn = ctk.CTkButton(
            nav_frame,
            text="Review & Deploy",
            font=FONT_BODY,
            width=150,
            command=self._on_continue,
        )
        continue_btn.pack(side="right")

    def _validate_form(self) -> bool:
        """Validate all form fields."""
        valid = True
        valid &= self.folder_entry.validate()
        valid &= self.app_name_entry.validate()
        valid &= self.server_ip_entry.validate()

        if hasattr(self, 'pm2_name_entry'):
            valid &= self.pm2_name_entry.validate()

        if hasattr(self, 'wsgi_entry'):
            valid &= self.wsgi_entry.validate()

        valid &= self.archive_picker.validate()
        return valid

    def _get_config(self) -> AppConfig:
        """Build AppConfig from form fields."""
        config = AppConfig(
            folder_name=self.folder_entry.get(),
            app_name=self.app_name_entry.get(),
            server_ip=self.server_ip_entry.get(),
            tar_gz_local_path=self.archive_picker.get(),
        )

        if hasattr(self, 'pm2_name_entry'):
            config.pm2_name = self.pm2_name_entry.get()

        if hasattr(self, 'wsgi_entry'):
            config.wsgi_module = self.wsgi_entry.get()

        if hasattr(self, 'workers_entry'):
            try:
                config.gunicorn_workers = int(self.workers_entry.get())
            except (ValueError, TypeError):
                config.gunicorn_workers = 3

        return config

    def _on_continue(self) -> None:
        """Validate and proceed to review."""
        if not self._validate_form():
            return

        config = self._get_config()
        if self.on_continue:
            self.on_continue(config)