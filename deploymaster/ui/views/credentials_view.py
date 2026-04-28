"""SSH credential input form view."""

import customtkinter as ctk
from typing import Callable, Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY, COLOR_ACCENT, COLOR_SUCCESS, COLOR_ERROR,
    FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG,
)
from ..components.labeled_entry import LabeledEntry
from ..components.file_picker import FilePicker
from core.session import Credentials
from ssh.ssh_client import SSHClient


class CredentialsView(ctk.CTkFrame):
    """SSH credential input form with test connection."""

    def __init__(self, master, on_back: Callable = None,
                 on_continue: Callable = None,
                 last_credentials: dict = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.on_back = on_back
        self.on_continue = on_continue
        self.last_creds = last_credentials or {}
        self.ssh_client = SSHClient()

        self._build_ui()

    def _build_ui(self) -> None:
        # Header
        header = ctk.CTkLabel(
            self,
            text="SSH Credentials",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(pady=(PADDING_XL, PADDING_MD))

        subtitle = ctk.CTkLabel(
            self,
            text="Enter the server connection details",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(pady=(0, PADDING_LG))

        # Form container
        form_frame = ctk.CTkFrame(
            self,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
        )
        form_frame.pack(padx=PADDING_XL, fill="x")

        # Host
        self.host_entry = LabeledEntry(
            form_frame,
            label_text="Server Host / IP Address",
            placeholder_text="e.g., 192.168.1.100 or example.com",
            default_value=self.last_creds.get("host", ""),
            required=True,
            width=400,
        )
        self.host_entry.pack(padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD), fill="x")

        # Port
        self.port_entry = LabeledEntry(
            form_frame,
            label_text="SSH Port",
            placeholder_text="22",
            default_value=str(self.last_creds.get("port", 22)),
            required=False,
            width=150,
        )
        self.port_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), anchor="w")

        # Username
        self.username_entry = LabeledEntry(
            form_frame,
            label_text="Server Username",
            placeholder_text="ubuntu",
            default_value=self.last_creds.get("username", "ubuntu"),
            required=True,
            width=300,
        )
        self.username_entry.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # PPK File
        self.ppk_picker = FilePicker(
            form_frame,
            label_text="Private Key File (.ppk)",
            required=True,
            file_types=[("PuTTY Private Key", "*.ppk"), ("All Files", "*.*")],
            default_value=self.last_creds.get("ppk_path", ""),
            width=400,
        )
        self.ppk_picker.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # Password (optional)
        self.password_entry = LabeledEntry(
            form_frame,
            label_text="Password (optional - for sudo commands)",
            placeholder_text="Enter sudo password if required",
            show="*",
            width=400,
        )
        self.password_entry.pack(padx=PADDING_LG, pady=(0, PADDING_LG), fill="x")

        # Connection test area
        test_frame = ctk.CTkFrame(self, fg_color="transparent")
        test_frame.pack(padx=PADDING_XL, pady=PADDING_MD, fill="x")

        self.test_button = ctk.CTkButton(
            test_frame,
            text="Test Connection",
            font=FONT_BODY,
            width=150,
            command=self._test_connection,
        )
        self.test_button.pack(side="left")

        self.test_result_label = ctk.CTkLabel(
            test_frame,
            text="",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.test_result_label.pack(side="left", padx=(PADDING_MD, 0))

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
            text="Continue",
            font=FONT_BODY,
            width=150,
            command=self._on_continue,
        )
        continue_btn.pack(side="right")

    def _test_connection(self) -> None:
        """Test SSH connection with current credentials."""
        if not self._validate_form():
            return

        self.test_button.configure(state="disabled", text="Testing...")
        self.test_result_label.configure(text="Connecting...", text_color=COLOR_TEXT_SECONDARY)
        self.update()

        creds = self._get_credentials()
        success, message = self.ssh_client.test_connection(creds)

        self.test_button.configure(state="normal", text="Test Connection")

        if success:
            self.test_result_label.configure(
                text="✓ Connection successful",
                text_color=COLOR_SUCCESS,
            )
        else:
            self.test_result_label.configure(
                text=f"✗ {message}",
                text_color=COLOR_ERROR,
            )

    def _validate_form(self) -> bool:
        """Validate all form fields."""
        valid = True
        valid &= self.host_entry.validate()
        valid &= self.username_entry.validate()
        valid &= self.ppk_picker.validate()
        return valid

    def _get_credentials(self) -> Credentials:
        """Build Credentials object from form fields."""
        return Credentials(
            host=self.host_entry.get(),
            port=int(self.port_entry.get()) if self.port_entry.get() else 22,
            username=self.username_entry.get(),
            ppk_path=self.ppk_picker.get(),
            password=self.password_entry.get(),
        )

    def _on_continue(self) -> None:
        """Validate and proceed to next view."""
        if not self._validate_form():
            return

        creds = self._get_credentials()
        if self.on_continue:
            self.on_continue(creds)