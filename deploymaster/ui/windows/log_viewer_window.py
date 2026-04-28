"""View past execution logs window."""

import os
import customtkinter as ctk
from typing import Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_TEXT_MUTED, COLOR_ACCENT,
    FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL, FONT_MONO,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG, BORDER_RADIUS_SM,
)
from logger.execution_logger import ExecutionLogger


class LogViewerWindow(ctk.CTkToplevel):
    """Window for viewing past execution logs."""

    def __init__(self, master, log_path: Optional[str] = None):
        super().__init__(master)

        self.execution_logger = ExecutionLogger()
        self._current_log_path = log_path

        # Window setup
        self.title("Execution Logs")
        self.geometry("800x600")
        self.configure(fg_color=COLOR_BG_PRIMARY)

        self.transient(master)
        self.grab_set()

        self._build_ui()

        if log_path:
            self._load_log_file(log_path)

    def _build_ui(self) -> None:
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD))

        header = ctk.CTkLabel(
            header_frame,
            text="Execution Logs",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(side="left")

        # Refresh button
        refresh_btn = ctk.CTkButton(
            header_frame,
            text="Refresh",
            font=FONT_SMALL,
            width=80,
            height=28,
            command=self._refresh_log_list,
        )
        refresh_btn.pack(side="right")

        # Main content
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(padx=PADDING_LG, fill="both", expand=True)

        # Left: Log file list
        list_frame = ctk.CTkFrame(
            content_frame,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
            width=250,
        )
        list_frame.pack(side="left", fill="y", padx=(0, PADDING_MD))
        list_frame.pack_propagate(False)

        list_label = ctk.CTkLabel(
            list_frame,
            text="Available Logs",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        list_label.pack(padx=PADDING_MD, pady=PADDING_MD, anchor="w")

        self.log_listbox = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent",
        )
        self.log_listbox.pack(fill="both", expand=True, padx=PADDING_MD, pady=(0, PADDING_MD))

        # Right: Log content
        content_area = ctk.CTkFrame(
            content_frame,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
        )
        content_area.pack(side="right", fill="both", expand=True)

        self.log_title = ctk.CTkLabel(
            content_area,
            text="Select a log file to view",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.log_title.pack(padx=PADDING_MD, pady=PADDING_MD, anchor="w")

        self.log_content = ctk.CTkTextbox(
            content_area,
            font=FONT_MONO,
            fg_color=COLOR_BG_TERTIARY,
            text_color=COLOR_TEXT_PRIMARY,
            corner_radius=BORDER_RADIUS_SM,
            wrap="word",
        )
        self.log_content.pack(fill="both", expand=True, padx=PADDING_MD, pady=(0, PADDING_MD))
        self.log_content.configure(state="disabled")

        # Load log list
        self._refresh_log_list()

    def _refresh_log_list(self) -> None:
        """Refresh the list of available log files."""
        for widget in self.log_listbox.winfo_children():
            widget.destroy()

        log_files = self.execution_logger.get_log_files()

        if not log_files:
            no_logs = ctk.CTkLabel(
                self.log_listbox,
                text="No log files found",
                font=FONT_SMALL,
                text_color=COLOR_TEXT_MUTED,
            )
            no_logs.pack(pady=PADDING_MD)
            return

        for log_path in log_files:
            filename = os.path.basename(log_path)
            # Parse timestamp from filename
            parts = filename.split("_")
            display_name = filename

            btn = ctk.CTkButton(
                self.log_listbox,
                text=display_name,
                font=FONT_SMALL,
                fg_color="transparent",
                hover_color=COLOR_BG_TERTIARY,
                anchor="w",
                command=lambda p=log_path: self._load_log_file(p),
            )
            btn.pack(fill="x", pady=1)

    def _load_log_file(self, log_path: str) -> None:
        """Load and display a log file."""
        self._current_log_path = log_path
        filename = os.path.basename(log_path)
        self.log_title.configure(text=filename)

        content = self.execution_logger.read_log(log_path)

        self.log_content.configure(state="normal")
        self.log_content.delete("1.0", "end")
        self.log_content.insert("1.0", content)
        self.log_content.configure(state="disabled")
        self.log_content.see("1.0")