"""Root window with navigation controller for views."""

import customtkinter as ctk
from typing import Optional
from queue import Queue, Empty
from ..theme import (
    COLOR_BG_PRIMARY, COLOR_BG_SECONDARY, COLOR_TEXT_PRIMARY,
    COLOR_ACCENT, FONT_HEADING, FONT_BODY, FONT_SMALL,
    PADDING_MD, PADDING_LG, PADDING_XL,
)
from ..views.home_view import HomeView
from ..views.credentials_view import CredentialsView
from ..views.app_config_view import AppConfigView
from ..views.pre_deploy_review_view import PreDeployReviewView
from ..views.execution_view import ExecutionView
from ..views.completion_view import CompletionView
from ..windows.archive_window import ArchiveWindow
from ..windows.log_viewer_window import LogViewerWindow
from core.session import DeploymentSession, Credentials, AppConfig, SessionStatus
from core.workflow_manager import WorkflowManager
from config.config_manager import ConfigManager
from logger.execution_logger import ExecutionLogger


class MainWindow(ctk.CTkFrame):
    """Root window managing view navigation and deployment lifecycle."""

    def __init__(self, master, config_manager: ConfigManager, **kwargs):
        super().__init__(master, fg_color=COLOR_BG_PRIMARY, **kwargs)

        self.config_manager = config_manager
        self.execution_logger = ExecutionLogger()
        self.workflow_manager = WorkflowManager()

        # Session state
        self.session = DeploymentSession()
        self._current_view: Optional[ctk.CTkFrame] = None
        self._output_poll_id = None

        # Show home
        self.show_home()

    def _clear_view(self) -> None:
        """Remove the current view."""
        if self._current_view:
            self._current_view.destroy()
            self._current_view = None

    def show_home(self) -> None:
        """Show the home/scenario selection view."""
        self._clear_view()
        self.session = DeploymentSession()

        view = HomeView(
            self,
            on_scenario_select=self._on_scenario_selected,
            on_open_archive=self._open_archive_window,
            on_view_logs=self._open_log_viewer,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

    def _on_scenario_selected(self, scenario_id: str) -> None:
        """Handle scenario selection from home view."""
        self.session.scenario_id = scenario_id
        self.show_credentials()

    def show_credentials(self) -> None:
        """Show the SSH credentials form."""
        self._clear_view()
        last_creds = self.config_manager.get_last_credentials()

        view = CredentialsView(
            self,
            on_back=self.show_home,
            on_continue=self._on_credentials_submitted,
            last_credentials=last_creds,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

    def _on_credentials_submitted(self, credentials: Credentials) -> None:
        """Handle credentials form submission."""
        self.session.credentials = credentials
        self.show_app_config()

    def show_app_config(self) -> None:
        """Show the application configuration form."""
        self._clear_view()
        last_profiles = self.config_manager.get_app_profiles()

        view = AppConfigView(
            self,
            scenario_id=self.session.scenario_id,
            on_back=self.show_credentials,
            on_continue=self._on_app_config_submitted,
            last_profiles=last_profiles,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

    def _on_app_config_submitted(self, app_config: AppConfig) -> None:
        """Handle app config form submission."""
        self.session.app_config = app_config
        self.show_review()

    def show_review(self) -> None:
        """Show the pre-deployment review."""
        self._clear_view()

        # Prepare session with steps
        self.workflow_manager.prepare_session(self.session)

        view = PreDeployReviewView(
            self,
            session=self.session,
            on_back=self.show_app_config,
            on_begin=self._begin_deployment,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

    def _begin_deployment(self) -> None:
        """Start the deployment execution."""
        self._clear_view()

        view = ExecutionView(
            self,
            on_cancel=self._cancel_deployment,
            on_complete=self._on_deployment_complete,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

        # Setup execution view
        view.set_steps(self.session.steps)
        view.clear_terminal()
        view.show_cancel_button()

        # Start the pipeline
        self.workflow_manager.start_execution(
            session=self.session,
            output_callback=self._on_pipeline_output,
            step_callback=self._on_step_update,
            status_callback=self._on_status_change,
            troubleshoot_callback=self._on_troubleshoot,
        )

        # Start polling for output
        self._start_output_polling()

    def _on_pipeline_output(self, tag: str, text: str) -> None:
        """Handle output from pipeline controller."""
        if self._current_view and hasattr(self._current_view, 'output_queue'):
            self._current_view.output_queue.put((tag, text))

    def _on_step_update(self, index: int, step) -> None:
        """Handle step status update from pipeline."""
        if self._current_view and hasattr(self._current_view, 'update_step'):
            self._current_view.update_step(index, step)

    def _on_status_change(self, status: SessionStatus) -> None:
        """Handle session status change."""
        if self._current_view and hasattr(self._current_view, 'set_status'):
            self._current_view.set_status(status)

    def _on_troubleshoot(self, step, action_desc: str) -> None:
        """Handle troubleshoot action."""
        if self._current_view and hasattr(self._current_view, 'show_troubleshoot_banner'):
            self._current_view.show_troubleshoot_banner(action_desc)

    def _start_output_polling(self) -> None:
        """Start polling the output queue on the main thread."""
        if self._output_poll_id:
            self._current_view.after_cancel(self._output_poll_id)

        def poll():
            try:
                view = self._current_view
                if not view or not hasattr(view, 'output_queue'):
                    return

                queue = view.output_queue
                while True:
                    tag, text = queue.get_nowait()
                    if hasattr(view, 'append_output'):
                        view.append_output(text, tag)
                    if hasattr(view, 'update_elapsed'):
                        view.update_elapsed(self.session.elapsed_seconds)
                    if hasattr(view, 'update_progress'):
                        view.update_progress(self.session.progress)
            except Empty:
                pass
            finally:
                if self._current_view and hasattr(self._current_view, 'output_queue'):
                    self._output_poll_id = self._current_view.after(100, poll)

        poll()

    def _cancel_deployment(self) -> None:
        """Cancel the running deployment."""
        self.workflow_manager.cancel_execution()

    def _on_deployment_complete(self, status: SessionStatus) -> None:
        """Handle deployment completion."""
        # Stop polling
        if self._output_poll_id:
            self._current_view.after_cancel(self._output_poll_id)
            self._output_poll_id = None

        # Save credentials
        creds = self.session.credentials
        self.config_manager.save_last_credentials(
            host=creds.host,
            port=creds.port,
            username=creds.username,
            ppk_path=creds.ppk_path,
        )

        # Save app profile
        app = self.session.app_config
        self.config_manager.save_app_profile({
            "folder_name": app.folder_name,
            "pm2_name": app.pm2_name,
            "server_ip": app.server_ip,
            "wsgi_module": app.wsgi_module,
            "gunicorn_workers": app.gunicorn_workers,
            "scenario": self.session.scenario_id,
        })

        # Write execution log
        try:
            log_path = self.execution_logger.write_log(self.session)
        except Exception:
            log_path = None

        # Show completion view
        self._clear_view()
        view = CompletionView(
            self,
            session=self.session,
            on_view_log=lambda: self._view_log_file(log_path),
            on_deploy_another=self.show_home,
            on_close=self._close_application,
        )
        view.pack(fill="both", expand=True)
        self._current_view = view

    def _view_log_file(self, log_path: str) -> None:
        """Open the log viewer for a specific log file."""
        if log_path:
            LogViewerWindow(self, log_path=log_path)

    def _open_archive_window(self) -> None:
        """Open the standalone archive utility window."""
        ArchiveWindow(self)

    def _open_log_viewer(self) -> None:
        """Open the log viewer window."""
        LogViewerWindow(self)

    def _close_application(self) -> None:
        """Close the application."""
        self.master.destroy()