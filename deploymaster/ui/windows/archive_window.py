"""Standalone archive/zip utility window."""

import os
import customtkinter as ctk
from tkinter import filedialog
from typing import Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT,
    COLOR_SUCCESS, COLOR_ERROR, FONT_HEADING, FONT_SUBHEADING,
    FONT_BODY, FONT_SMALL, PADDING_MD, PADDING_LG, PADDING_XL,
    BORDER_RADIUS_LG, BORDER_RADIUS_SM,
)
from ..components.file_picker import FilePicker
from ..components.labeled_entry import LabeledEntry
from archive.archiver import Archiver, ArchiverError
from archive.exclusion_profiles import get_profile, get_profile_names


class ArchiveWindow(ctk.CTkToplevel):
    """Standalone archive creation utility window."""

    def __init__(self, master):
        super().__init__(master)

        self.archiver = Archiver()
        self._profile_name = ctk.StringVar(value="nextjs")

        # Window setup
        self.title("Archive Tool")
        self.geometry("600x550")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_PRIMARY)

        self.transient(master)
        self.grab_set()

        self._build_ui()

    def _build_ui(self) -> None:
        # Header
        header = ctk.CTkLabel(
            self,
            text="Archive Creation Utility",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(pady=(PADDING_LG, PADDING_MD))

        subtitle = ctk.CTkLabel(
            self,
            text="Create a .tar.gz archive from a local directory",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        subtitle.pack(pady=(0, PADDING_LG))

        # Form
        form_frame = ctk.CTkFrame(
            self,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
        )
        form_frame.pack(padx=PADDING_LG, fill="x")

        # Source directory
        self.source_picker = FilePicker(
            form_frame,
            label_text="Source Directory",
            required=True,
            directory_mode=True,
            width=400,
        )
        self.source_picker.pack(padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD), fill="x")

        # Output path
        self.output_picker = FilePicker(
            form_frame,
            label_text="Output Archive Path (.tar.gz)",
            required=True,
            file_types=[("Tar GZip", "*.tar.gz")],
            width=400,
        )
        self.output_picker.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        # Exclusion profile selector
        profile_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        profile_frame.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        profile_label = ctk.CTkLabel(
            profile_frame,
            text="Exclusion Profile",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        profile_label.pack(anchor="w", pady=(0, 2))

        profile_menu = ctk.CTkOptionMenu(
            profile_frame,
            values=["nextjs", "django"],
            variable=self._profile_name,
            font=FONT_BODY,
            width=200,
        )
        profile_menu.pack(side="left")

        # Custom exclusions
        self.custom_exclusions_text = ctk.CTkTextbox(
            form_frame,
            height=60,
            font=FONT_SMALL,
        )
        self.custom_exclusions_text.pack(
            padx=PADDING_LG, pady=(0, PADDING_MD), fill="x"
        )
        self.custom_exclusions_text.insert("1.0", "Additional exclusion patterns (one per line)")

        # Estimated size
        self.size_label = ctk.CTkLabel(
            form_frame,
            text="Estimated size: Not calculated",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.size_label.pack(padx=PADDING_LG, pady=(0, PADDING_MD), anchor="w")

        # Progress
        self.progress_bar = ctk.CTkProgressBar(
            form_frame,
            width=400,
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(padx=PADDING_LG, pady=(0, PADDING_MD), fill="x")

        self.progress_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.progress_label.pack(padx=PADDING_LG, pady=(0, PADDING_LG), anchor="w")

        # Action buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=PADDING_LG)

        self.create_btn = ctk.CTkButton(
            btn_frame,
            text="Create Archive",
            font=FONT_BODY,
            width=150,
            command=self._create_archive,
        )
        self.create_btn.pack(side="left", padx=(0, PADDING_MD))

        self.estimate_btn = ctk.CTkButton(
            btn_frame,
            text="Estimate Size",
            font=FONT_BODY,
            width=120,
            fg_color=COLOR_BG_SECONDARY,
            command=self._estimate_size,
        )
        self.estimate_btn.pack(side="left")

        # Result label
        self.result_label = ctk.CTkLabel(
            self,
            text="",
            font=FONT_BODY,
            text_color=COLOR_TEXT_PRIMARY,
        )
        self.result_label.pack()

    def _estimate_size(self) -> None:
        """Calculate and display estimated archive size."""
        source = self.source_picker.get()
        if not source or not os.path.isdir(source):
            self.size_label.configure(text="Invalid source directory")
            return

        profile = get_profile(self._profile_name.get())
        custom = self._get_custom_exclusions()

        try:
            total_bytes = self.archiver.estimate_size(source, profile, custom)
            if total_bytes > 1024 * 1024:
                size_str = f"{total_bytes / (1024 * 1024):.1f} MB"
            elif total_bytes > 1024:
                size_str = f"{total_bytes / 1024:.1f} KB"
            else:
                size_str = f"{total_bytes} bytes"
            self.size_label.configure(text=f"Estimated size: {size_str}")
        except Exception as e:
            self.size_label.configure(text=f"Error: {str(e)}")

    def _get_custom_exclusions(self) -> list:
        """Get custom exclusion patterns from text box."""
        text = self.custom_exclusions_text.get("1.0", "end").strip()
        if not text or text == "Additional exclusion patterns (one per line)":
            return []
        return [line.strip() for line in text.splitlines() if line.strip()]

    def _create_archive(self) -> None:
        """Create the archive."""
        source = self.source_picker.get()
        output = self.output_picker.get()

        if not source or not os.path.isdir(source):
            self.result_label.configure(text="Invalid source directory", text_color=COLOR_ERROR)
            return

        if not output:
            self.result_label.configure(text="Please specify output path", text_color=COLOR_ERROR)
            return

        # Auto-add .tar.gz extension
        if not output.endswith(".tar.gz"):
            output += ".tar.gz"

        profile = get_profile(self._profile_name.get())
        custom = self._get_custom_exclusions()

        self.create_btn.configure(state="disabled", text="Creating...")
        self.result_label.configure(text="")

        def progress_callback(current, total):
            self.progress_bar.set(current / total)
            self.progress_label.configure(text=f"Processing {current}/{total} files...")

        def completion_callback(result_path, error):
            self.create_btn.configure(state="normal", text="Create Archive")
            self.progress_bar.set(0)
            self.progress_label.configure(text="")

            if error:
                self.result_label.configure(
                    text=f"Error: {error}",
                    text_color=COLOR_ERROR,
                )
            else:
                size = os.path.getsize(result_path)
                if size > 1024 * 1024:
                    size_str = f"{size / (1024 * 1024):.1f} MB"
                else:
                    size_str = f"{size / 1024:.1f} KB"
                self.result_label.configure(
                    text=f"✓ Archive created: {result_path} ({size_str})",
                    text_color=COLOR_SUCCESS,
                )

        self.archiver.create_archive_async(
            source_dir=source,
            output_path=output,
            exclusion_profile=profile,
            custom_exclusions=custom,
            progress_callback=progress_callback,
            completion_callback=completion_callback,
        )