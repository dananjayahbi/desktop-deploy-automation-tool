"""Success/failure summary after execution."""

import customtkinter as ctk
from typing import Callable, Optional
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_BG_TERTIARY,
    COLOR_TEXT_PRIMARY, COLOR_TEXT_SECONDARY, COLOR_ACCENT,
    COLOR_SUCCESS, COLOR_ERROR, COLOR_WARNING,
    FONT_HEADING, FONT_SUBHEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, PADDING_XL, BORDER_RADIUS_LG,
)
from ..components.status_badge import StatusBadge
from core.result import StepStatus, SessionStatus
from core.session import DeploymentSession


class CompletionView(ctk.CTkFrame):
    """Final outcome summary after deployment execution."""

    def __init__(self, master, session: DeploymentSession = None,
                 on_view_log: Callable = None,
                 on_deploy_another: Callable = None,
                 on_close: Callable = None, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.session = session
        self.on_view_log = on_view_log
        self.on_deploy_another = on_deploy_another
        self.on_close = on_close

        self._build_ui()

    def _build_ui(self) -> None:
        if not self.session:
            return

        is_success = self.session.status == SessionStatus.COMPLETED
        is_cancelled = self.session.status == SessionStatus.CANCELLED

        # Status icon
        icon_text = "✓" if is_success else ("⊘" if is_cancelled else "✗")
        icon_color = COLOR_SUCCESS if is_success else (COLOR_WARNING if is_cancelled else COLOR_ERROR)

        icon_label = ctk.CTkLabel(
            self,
            text=icon_text,
            font=(FONT_HEADING[0], 64),
            text_color=icon_color,
        )
        icon_label.pack(pady=(PADDING_XL, PADDING_MD))

        # Status text
        status_text = "Deployment Completed Successfully!" if is_success else (
            "Deployment Cancelled" if is_cancelled else "Deployment Failed"
        )
        status_label = ctk.CTkLabel(
            self,
            text=status_text,
            font=FONT_HEADING,
            text_color=icon_color,
        )
        status_label.pack(pady=(0, PADDING_MD))

        # Summary
        duration = self.session.elapsed_seconds
        summary_text = (
            f"Total duration: {duration:.1f}s | "
            f"Steps: {len(self.session.steps)} total"
        )
        summary = ctk.CTkLabel(
            self,
            text=summary_text,
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_SECONDARY,
        )
        summary.pack(pady=(0, PADDING_LG))

        # Steps summary
        steps_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            height=250,
        )
        steps_frame.pack(padx=PADDING_XL, fill="x", expand=True)

        steps_header = ctk.CTkLabel(
            steps_frame,
            text="Step Results",
            font=FONT_SUBHEADING,
            text_color=COLOR_TEXT_PRIMARY,
        )
        steps_header.pack(pady=(0, PADDING_MD), anchor="w")

        for i, step in enumerate(self.session.steps):
            row = ctk.CTkFrame(steps_frame, fg_color=COLOR_BG_SECONDARY,
                               corner_radius=BORDER_RADIUS_LG)
            row.pack(fill="x", pady=2)

            # Step number
            num_label = ctk.CTkLabel(
                row,
                text=f"{i + 1}.",
                font=FONT_BODY,
                text_color=COLOR_TEXT_SECONDARY,
                width=30,
            )
            num_label.pack(side="left", padx=(PADDING_MD, 0))

            # Step name
            name_label = ctk.CTkLabel(
                row,
                text=step.name,
                font=FONT_BODY,
                text_color=COLOR_TEXT_PRIMARY,
                anchor="w",
            )
            name_label.pack(side="left", fill="x", expand=True, padx=PADDING_MD)

            # Status badge
            status_map = {
                StepStatus.SUCCESS: "success",
                StepStatus.FAILED: "failed",
                StepStatus.PERMANENTLY_FAILED: "failed",
                StepStatus.SKIPPED: "pending",
                StepStatus.RUNNING: "running",
                StepStatus.PENDING: "pending",
                StepStatus.RETRYING: "running",
            }
            badge_status = status_map.get(step.status, "pending")
            badge = StatusBadge(
                row,
                text=step.status.value.upper(),
                status=badge_status,
            )
            badge.pack(side="right", padx=(0, PADDING_MD), pady=PADDING_SM)

        # Action buttons
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=PADDING_LG)

        view_log_btn = ctk.CTkButton(
            btn_frame,
            text="View Full Log",
            font=FONT_BODY,
            width=140,
            command=lambda: self.on_view_log() if self.on_view_log else None,
        )
        view_log_btn.pack(side="left", padx=(0, PADDING_MD))

        deploy_btn = ctk.CTkButton(
            btn_frame,
            text="Deploy Another App",
            font=FONT_BODY,
            width=180,
            command=lambda: self.on_deploy_another() if self.on_deploy_another else None,
        )
        deploy_btn.pack(side="left", padx=(0, PADDING_MD))

        close_btn = ctk.CTkButton(
            btn_frame,
            text="Close",
            font=FONT_BODY,
            width=100,
            fg_color=COLOR_BG_SECONDARY,
            command=lambda: self.on_close() if self.on_close else None,
        )
        close_btn.pack(side="left")