"""Live execution panel with terminal output and step tracker."""

import customtkinter as ctk
from typing import Callable, Optional
from queue import Queue, Empty
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT,
    COLOR_SUCCESS, COLOR_WARNING, COLOR_ERROR,
    FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL, FONT_MONO,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG,
)
from ..components.step_indicator import StepIndicator
from ..components.terminal_output import TerminalOutput
from core.result import StepStatus, SessionStatus


class ExecutionView(ctk.CTkFrame):
    """Live execution panel with terminal and step tracker."""

    def __init__(self, master, on_cancel: Callable = None,
                 on_complete: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.on_cancel = on_cancel
        self.on_complete = on_complete
        self.output_queue: Queue = Queue()
        self._polling = False

        self._build_ui()

    def _build_ui(self) -> None:
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=PADDING_LG, pady=(PADDING_LG, PADDING_MD))

        header = ctk.CTkLabel(
            header_frame,
            text="Deployment in Progress",
            font=FONT_HEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        header.pack(side="left")

        # Status label
        self.status_label = ctk.CTkLabel(
            header_frame,
            text="Running...",
            font=FONT_SUBHEADING,
            text_color=COLOR_WARNING,
        )
        self.status_label.pack(side="right")

        # Main content area
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(padx=PADDING_LG, fill="both", expand=True)

        # Left: Step indicator
        self.step_indicator = StepIndicator(content_frame, width=250)
        self.step_indicator.pack(side="left", fill="y", padx=(0, PADDING_MD))

        # Right: Terminal output
        terminal_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        terminal_frame.pack(side="right", fill="both", expand=True)

        self.terminal = TerminalOutput(terminal_frame)
        self.terminal.pack(fill="both", expand=True)

        # Troubleshoot banner (hidden by default)
        self.troubleshoot_banner = ctk.CTkFrame(
            terminal_frame,
            fg_color=COLOR_BG_SECONDARY,
            corner_radius=BORDER_RADIUS_LG,
            height=0,
        )

        # Bottom status bar
        self._build_status_bar()

        # Cancel button
        self.cancel_btn = ctk.CTkButton(
            self,
            text="Cancel",
            font=FONT_BODY,
            width=100,
            fg_color=COLOR_ERROR,
            command=self._on_cancel,
        )

    def _build_status_bar(self) -> None:
        """Build the bottom status bar."""
        status_bar = ctk.CTkFrame(
            self,
            fg_color=COLOR_BG_SECONDARY,
            height=40,
            corner_radius=0,
        )
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)

        # Current step name
        self.current_step_label = ctk.CTkLabel(
            status_bar,
            text="Step: Waiting...",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.current_step_label.pack(side="left", padx=PADDING_MD)

        # Elapsed time
        self.elapsed_label = ctk.CTkLabel(
            status_bar,
            text="Elapsed: 0s",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.elapsed_label.pack(side="left", padx=PADDING_MD)

        # Progress
        self.progress_bar = ctk.CTkProgressBar(
            status_bar,
            width=200,
        )
        self.progress_bar.set(0)
        self.progress_bar.pack(side="right", padx=PADDING_MD)

        self.progress_label = ctk.CTkLabel(
            status_bar,
            text="0%",
            font=FONT_SMALL,
            text_color=COLOR_TEXT_SECONDARY,
        )
        self.progress_label.pack(side="right")

    def set_steps(self, steps: list) -> None:
        """Set the deployment steps in the indicator."""
        self.step_indicator.set_steps(steps)

    def update_step(self, index: int, step) -> None:
        """Update step status in the indicator."""
        self.step_indicator.update_step(index, step)
        self.current_step_label.configure(text=f"Step: {step.name}")

    def update_progress(self, progress: float) -> None:
        """Update progress bar."""
        self.progress_bar.set(progress / 100)
        self.progress_label.configure(text=f"{int(progress)}%")

    def update_elapsed(self, seconds: float) -> None:
        """Update elapsed time display."""
        self.elapsed_label.configure(text=f"Elapsed: {int(seconds)}s")

    def set_status(self, status: SessionStatus) -> None:
        """Update the overall status display."""
        status_map = {
            SessionStatus.RUNNING: ("Running...", COLOR_WARNING),
            SessionStatus.COMPLETED: ("Completed!", COLOR_SUCCESS),
            SessionStatus.FAILED: ("Failed", COLOR_ERROR),
            SessionStatus.CANCELLED: ("Cancelled", COLOR_WARNING),
        }

        text, color = status_map.get(status, ("Unknown", COLOR_TEXT_SECONDARY))
        self.status_label.configure(text=text, text_color=color)

        if status in (SessionStatus.COMPLETED, SessionStatus.FAILED, SessionStatus.CANCELLED):
            self.cancel_btn.pack_forget()
            if self.on_complete:
                self.on_complete(status)

    def show_troubleshoot_banner(self, message: str) -> None:
        """Show troubleshoot notification banner."""
        self.troubleshoot_banner.pack(fill="x", pady=(PADDING_MD, 0))

        for widget in self.troubleshoot_banner.winfo_children():
            widget.destroy()

        icon = ctk.CTkLabel(
            self.troubleshoot_banner,
            text="⚠",
            font=FONT_HEADING,
            text_color=COLOR_WARNING,
        )
        icon.pack(side="left", padx=PADDING_MD, pady=PADDING_MD)

        msg = ctk.CTkLabel(
            self.troubleshoot_banner,
            text=message,
            font=FONT_SMALL,
            text_color=COLOR_TEXT_PRIMARY,
            wraplength=400,
        )
        msg.pack(side="left", padx=PADDING_MD, pady=PADDING_MD)

    def hide_troubleshoot_banner(self) -> None:
        """Hide the troubleshoot banner."""
        self.troubleshoot_banner.pack_forget()

    def show_cancel_button(self) -> None:
        """Show the cancel button."""
        self.cancel_btn.pack(padx=PADDING_LG, pady=(0, PADDING_MD), side="bottom", anchor="e")

    def _on_cancel(self) -> None:
        """Handle cancel button click."""
        self.terminal.append_warning("Cancelling deployment...")
        if self.on_cancel:
            self.on_cancel()

    def append_output(self, text: str, tag: str = "default") -> None:
        """Append text to terminal output."""
        self.terminal.append(text, tag)

    def clear_terminal(self) -> None:
        """Clear the terminal output."""
        self.terminal.clear()