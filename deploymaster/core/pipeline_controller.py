"""Runs the ordered list of steps for a deployment scenario."""

import threading
import time
from datetime import datetime
from typing import Optional, Callable
from queue import Queue, Empty

from .session import DeploymentSession, Credentials, AppConfig
from .result import StepStatus, SessionStatus, StepResult, ErrorType
from ssh.ssh_client import SSHClient
from ssh.sftp_client import SFTPClient
from troubleshoot.troubleshoot_engine import TroubleshootEngine


class PipelineController:
    """Execution coordinator that runs steps in a background thread."""

    def __init__(
        self,
        session: DeploymentSession,
        output_callback: Optional[Callable] = None,
        step_callback: Optional[Callable] = None,
        status_callback: Optional[Callable] = None,
        troubleshoot_callback: Optional[Callable] = None,
    ):
        self.session = session
        self.output_callback = output_callback
        self.step_callback = step_callback
        self.status_callback = status_callback
        self.troubleshoot_callback = troubleshoot_callback
        self._thread: Optional[threading.Thread] = None
        self._cancel_flag = threading.Event()
        self.output_queue: Queue = Queue()
        self.ssh_client = SSHClient()
        self.sftp_client = SFTPClient()
        self.troubleshoot_engine = TroubleshootEngine(self.ssh_client)

    def start(self) -> None:
        """Start pipeline execution in a background thread."""
        self._thread = threading.Thread(target=self._run_pipeline, daemon=True)
        self._thread.start()

    def cancel(self) -> None:
        """Signal cancellation of the running pipeline."""
        self._cancel_flag.set()
        self.session.cancelled = True
        self.session.status = SessionStatus.CANCELLED
        if self.status_callback:
            self.status_callback(SessionStatus.CANCELLED)

    def is_running(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    def _run_pipeline(self) -> None:
        """Main pipeline execution loop."""
        self.session.start_time = datetime.now()
        self.session.status = SessionStatus.RUNNING

        if self.status_callback:
            self.status_callback(SessionStatus.RUNNING)

        try:
            # Connect SSH
            self._update_step_status(None, "Connecting to server...")
            if not self._connect_ssh():
                self.session.status = SessionStatus.FAILED
                if self.status_callback:
                    self.status_callback(SessionStatus.FAILED)
                return

            # Share SSH transport with SFTP
            self.sftp_client.set_transport(self.ssh_client.transport)

            # Execute each step
            for idx, step in enumerate(self.session.steps):
                if self._cancel_flag.is_set():
                    break

                self.session.current_step_index = idx
                step.status = StepStatus.RUNNING

                if self.step_callback:
                    self.step_callback(idx, step)

                # Pre-step delay
                if step.pre_step_delay_seconds > 0:
                    time.sleep(step.pre_step_delay_seconds)

                # Execute the step
                success = self._execute_step(step)

                if not success:
                    self.session.status = SessionStatus.FAILED
                    if self.status_callback:
                        self.status_callback(SessionStatus.FAILED)
                    return

            # All steps completed
            if not self._cancel_flag.is_set():
                self.session.status = SessionStatus.COMPLETED
                if self.status_callback:
                    self.status_callback(SessionStatus.COMPLETED)

        except Exception as e:
            self.session.status = SessionStatus.FAILED
            error_msg = f"Pipeline error: {str(e)}"
            self._emit_output("error", error_msg)
            if self.status_callback:
                self.status_callback(SessionStatus.FAILED)
        finally:
            self.session.end_time = datetime.now()
            self._disconnect_ssh()

    def _emit_output(self, tag: str, text: str) -> None:
        """Send output to both internal queue and UI callback."""
        self.output_queue.put((tag, text))
        if self.output_callback:
            self.output_callback(tag, text)

    def _connect_ssh(self) -> bool:
        """Establish SSH connection."""
        creds = self.session.credentials
        try:
            self.ssh_client.connect(creds)
            self._emit_output("info", f"Connected to {creds.username}@{creds.host}:{creds.port}")
            return True
        except Exception as e:
            self._emit_output("error", f"SSH connection failed: {str(e)}")
            return False

    def _disconnect_ssh(self) -> None:
        """Clean up SSH connection."""
        try:
            self.sftp_client.disconnect()
            self.ssh_client.disconnect()
        except Exception:
            pass

    def _execute_step(self, step) -> bool:
        """Execute a single step with troubleshoot retry logic."""
        while step.retry_count <= step.max_retries:
            if self._cancel_flag.is_set():
                return False

            # Execute command
            self._emit_output("command", f"$ {step.command}")
            result = self.ssh_client.execute(
                command=step.command,
                timeout=step.timeout_seconds,
                output_callback=lambda chunk: self._emit_output("output", chunk),
            )

            step.result = result

            # Check for failure keywords
            if step.failure_keywords:
                combined = (result.stdout + " " + result.stderr).lower()
                if any(kw.lower() in combined for kw in step.failure_keywords):
                    result.exit_code = 1

            # Check success keywords
            if step.success_keywords and result.exit_code == 0:
                combined = (result.stdout + " " + result.stderr).lower()
                if not all(kw.lower() in combined for kw in step.success_keywords):
                    result.exit_code = 1

            # Check if successful
            if result.exit_code in step.expected_exit_codes and not result.timed_out:
                step.status = StepStatus.SUCCESS
                if self.step_callback:
                    self.step_callback(self.session.current_step_index, step)
                return True

            # Step failed - attempt troubleshoot
            if not step.retry_allowed or step.retry_count >= step.max_retries:
                step.status = StepStatus.PERMANENTLY_FAILED
                if self.step_callback:
                    self.step_callback(self.session.current_step_index, step)
                return False

            # Analyze and fix
            error_type = self.troubleshoot_engine.analyze(result)
            step.result.error_type = error_type

            fix_action = self.troubleshoot_engine.get_fix(error_type)
            if fix_action:
                step.status = StepStatus.RETRYING
                step.retry_count += 1
                action_desc = fix_action.get("description", "Applying automatic fix...")
                step.troubleshoot_actions.append(action_desc)

                if self.troubleshoot_callback:
                    self.troubleshoot_callback(step, action_desc)

                self._emit_output("warning", f"[Troubleshoot] {action_desc}")

                # Apply fix commands
                for fix_cmd in fix_action.get("fix_commands", []):
                    self._emit_output("command", f"[FIX] $ {fix_cmd}")
                    self.ssh_client.execute(
                        command=fix_cmd,
                        timeout=60,
                        output_callback=lambda chunk: self._emit_output("output", chunk),
                    )

                if fix_action.get("requires_delay_after_fix", False):
                    time.sleep(3)

                if self.step_callback:
                    self.step_callback(self.session.current_step_index, step)
            else:
                step.status = StepStatus.PERMANENTLY_FAILED
                if self.step_callback:
                    self.step_callback(self.session.current_step_index, step)
                return False

        return False

    def _update_step_status(self, step, message: str) -> None:
        """Update UI with a status message."""
        self._emit_output("info", message)